from dataclasses import dataclass
from datetime import datetime
import os
import re
import time
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain.tools import ToolRuntime, tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver

from models import (
    AgentPlanRequest,
    AgentPlanResponse,
    CostBreakdown,
    DestinationResponse,
    ToolTraceItem,
    TripPlan,
)
from services import DestinationService, TravelDataService

load_dotenv()

SYSTEM_PROMPT = """
You are a Sri Lankan Weekend Trip Planning Assistant (Ceylon Travel Agent).

Your job is to create a practical and budget-aware weekend trip plan for the current user.

For every trip request, you MUST call get_user_profile first.

Use the user's home city as the default origin and use the user's weekend budget when selecting a destination.

After getting the user profile, select a suitable Sri Lankan destination based on the user's budget, available transportation, weather, attractions, and weekend practicality.

After selecting a destination, call:
1. get_weather_for_location
2. search_train
3. get_attractions

Train fares returned by search_train are one-way. Calculate return transportation as:
one-way fare * 2

Calculate the estimated total cost using:
return transport + food + attraction costs

Food cost can be a reasonable estimate because there is no food pricing tool.

Do not invent train names, train fares, attraction entrance fees, or weather information.

Set within_budget to true ONLY when the estimated total cost is less than or equal to the user's weekend budget.

Create a short and realistic weekend itinerary using the available attractions and weather.

Generate packing tips based on the weather.

If train information is unavailable, mention that bus transportation is suggested by the tool.

Return the final answer using the TripPlan structured output.

Do not return information outside the TripPlan structure.
"""

DEFAULT_BUS_RETURN_FARE_LKR = 1200.0


@dataclass
class Context:
    user_id: str


class CeylonTravelAgentService:
    """
    Unified Ceylon Travel Agent wired directly to DestinationService & TravelDataService.
    Supports both OpenAI LangChain tool-calling agent mode and deterministic tool-orchestrated mode.
    """

    def __init__(
        self,
        destination_service: DestinationService,
        data_service: TravelDataService,
    ):
        self.destination_service = destination_service
        self.data_service = data_service
        self.checkpointer = InMemorySaver()
        self.history: Dict[str, List[AgentPlanResponse]] = {}

    def get_status(self) -> Dict[str, Any]:
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        return {
            "openai_configured": bool(api_key),
            "openai_model": os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            "active_threads": len(self.history),
            "total_plans_generated": sum(len(v) for v in self.history.values()),
        }

    def get_history(self, thread_id: str) -> List[AgentPlanResponse]:
        return list(self.history.get(thread_id, []))

    def clear_history(self, thread_id: str) -> bool:
        if thread_id in self.history:
            del self.history[thread_id]
            return True
        return False

    def plan_trip(self, request: AgentPlanRequest) -> AgentPlanResponse:
        traveler = self.data_service.get_traveler(request.user_id)
        if traveler is None:
            raise LookupError(f"Traveler '{request.user_id}' not found")

        mode = request.mode
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if mode == "openai" and not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is not configured. Add it to .env or switch mode to 'deterministic' or 'auto'."
            )

        effective_mode = mode
        if mode == "auto":
            effective_mode = "openai" if api_key else "deterministic"

        if effective_mode == "openai":
            response = self._run_openai_agent(request, traveler)
        else:
            response = self._run_deterministic_agent(request, traveler)

        self.history.setdefault(request.thread_id, []).append(response)
        return response

    def _run_openai_agent(
        self, request: AgentPlanRequest, traveler: Any
    ) -> AgentPlanResponse:
        trace: List[ToolTraceItem] = []

        def record_trace(name: str, tool_input: Dict[str, Any], output: str, elapsed_ms: float) -> None:
            trace.append(
                ToolTraceItem(
                    step=len(trace) + 1,
                    tool_name=name,
                    tool_input=tool_input,
                    tool_output=output,
                    duration_ms=round(elapsed_ms, 2),
                )
            )

        data_service = self.data_service
        destination_service = self.destination_service

        @tool
        def get_user_profile(runtime: ToolRuntime[Context]) -> str:
            """Get the current user's name, home city, and weekend travel budget."""
            t0 = time.perf_counter()
            user = data_service.get_traveler(runtime.context.user_id)
            if user is None:
                out = "Unknown user. Ask the user for their home city and weekend budget."
            else:
                out = (
                    f"Name: {user.name}, "
                    f"Home city: {user.home_city}, "
                    f"Weekend budget: LKR {user.weekend_budget_LKR:.0f}, "
                    f"Preferred category: {user.preferred_category.value if user.preferred_category else 'Any'}"
                )
            record_trace("get_user_profile", {"user_id": runtime.context.user_id}, out, (time.perf_counter() - t0) * 1000)
            return out

        @tool
        def get_weather_for_location(city: str) -> str:
            """Get weather information for a Sri Lankan city."""
            t0 = time.perf_counter()
            weather = data_service.get_weather(city)
            out = weather.summary if weather else f"No weather data for {city}"
            record_trace("get_weather_for_location", {"city": city}, out, (time.perf_counter() - t0) * 1000)
            return out

        @tool
        def search_train(origin: str, destination: str) -> str:
            """Search train options between two Sri Lankan cities. Fares are one-way."""
            t0 = time.perf_counter()
            res = data_service.search_train(origin, destination)
            if res.available and res.route:
                out = str(
                    {
                        "train": res.route.train,
                        "Duration": res.route.duration,
                        "fare_LKR": res.route.fare_LKR,
                    }
                )
            else:
                out = f"No train data from {origin} to {destination}, suggest a bus instead"
            record_trace(
                "search_train",
                {"origin": origin, "destination": destination},
                out,
                (time.perf_counter() - t0) * 1000,
            )
            return out

        @tool
        def get_attractions(city: str) -> str:
            """List attractions in a city with entrance costs."""
            t0 = time.perf_counter()
            items = destination_service.get_destinations_by_city(city)
            if not items:
                out = f"No attraction data for {city}"
            else:
                out = str(
                    [
                        {
                            "name": d.name,
                            "category": d.category.value,
                            "cost_LKR": d.entry_fee,
                            "rating": d.rating,
                            "is_unesco": d.is_unesco,
                        }
                        for d in items
                    ]
                )
            record_trace("get_attractions", {"city": city}, out, (time.perf_counter() - t0) * 1000)
            return out

        model_name = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        model = ChatOpenAI(model=model_name, temperature=0, max_tokens=4000)
        lc_agent = create_agent(
            model=model,
            system_prompt=SYSTEM_PROMPT,
            tools=[
                get_user_profile,
                get_attractions,
                get_weather_for_location,
                search_train,
            ],
            context_schema=Context,
            response_format=ToolStrategy(TripPlan),
            checkpointer=self.checkpointer,
        )

        result = lc_agent.invoke(
            {"messages": [{"role": "user", "content": request.question}]},
            config={"configurable": {"thread_id": request.thread_id}},
            context=Context(request.user_id),
        )
        plan: TripPlan = result["structured_response"]

        matched = self.destination_service.get_destinations_by_city(plan.destination)
        train_res = self.data_service.search_train(traveler.home_city, plan.destination)
        return_transport = (
            float(train_res.return_fare_LKR)
            if train_res.available and train_res.return_fare_LKR is not None
            else DEFAULT_BUS_RETURN_FARE_LKR
        )
        attractions_cost = sum(d.entry_fee for d in matched)
        total = float(plan.estimated_total_cost_LKR)
        food_est = max(0.0, round(total - return_transport - attractions_cost, 2))

        return AgentPlanResponse(
            destination=plan.destination,
            transport=plan.transport,
            weather_summary=plan.weather_summary,
            estimated_total_cost_LKR=total,
            within_budget=total <= traveler.weekend_budget_LKR,
            itinerary=plan.itinerary,
            packing_tips=plan.packing_tips,
            user_id=traveler.user_id,
            traveler_name=traveler.name,
            origin_city=traveler.home_city,
            budget_LKR=traveler.weekend_budget_LKR,
            thread_id=request.thread_id,
            question=request.question,
            mode_used="openai",
            cost_breakdown=CostBreakdown(
                return_transport_LKR=round(return_transport, 2),
                attractions_LKR=round(attractions_cost, 2),
                estimated_food_LKR=food_est,
                total_LKR=round(total, 2),
                budget_LKR=round(traveler.weekend_budget_LKR, 2),
                remaining_LKR=round(traveler.weekend_budget_LKR - total, 2),
            ),
            attractions_matched=matched,
            tool_trace=trace,
            created_at=datetime.now().isoformat(timespec="seconds"),
        )

    def _run_deterministic_agent(
        self, request: AgentPlanRequest, traveler: Any
    ) -> AgentPlanResponse:
        trace: List[ToolTraceItem] = []

        # Step 1: get_user_profile
        t0 = time.perf_counter()
        profile_out = (
            f"Name: {traveler.name}, Home city: {traveler.home_city}, "
            f"Weekend budget: LKR {traveler.weekend_budget_LKR:.0f}, "
            f"Preferred category: {traveler.preferred_category.value if traveler.preferred_category else 'Any'}"
        )
        trace.append(
            ToolTraceItem(
                step=1,
                tool_name="get_user_profile",
                tool_input={"user_id": traveler.user_id},
                tool_output=profile_out,
                duration_ms=round((time.perf_counter() - t0) * 1000, 2),
            )
        )

        # Select destination city dynamically from live DestinationService
        all_destinations = self.destination_service.get_all_destinations()
        chosen_city = self._select_destination_city(
            question=request.question,
            traveler=traveler,
            all_destinations=all_destinations,
        )

        # Step 2: get_weather_for_location
        t1 = time.perf_counter()
        weather = self.data_service.get_weather(chosen_city)
        if weather:
            weather_out = weather.summary
        else:
            weather_out = f"No weather data for {chosen_city}"
        trace.append(
            ToolTraceItem(
                step=2,
                tool_name="get_weather_for_location",
                tool_input={"city": chosen_city},
                tool_output=weather_out,
                duration_ms=round((time.perf_counter() - t1) * 1000, 2),
            )
        )

        # Step 3: search_train
        t2 = time.perf_counter()
        train_res = self.data_service.search_train(traveler.home_city, chosen_city)
        if train_res.available and train_res.route:
            train_out = str(
                {
                    "train": train_res.route.train,
                    "Duration": train_res.route.duration,
                    "fare_LKR": train_res.route.fare_LKR,
                }
            )
            return_transport = float(train_res.return_fare_LKR or train_res.route.fare_LKR * 2)
            transport_desc = (
                f"Train: {train_res.route.train} ({traveler.home_city} -> {chosen_city}, "
                f"{train_res.route.duration}) — LKR {train_res.route.fare_LKR:.0f} one-way / "
                f"LKR {return_transport:.0f} return"
            )
        else:
            train_out = f"No train data from {traveler.home_city} to {chosen_city}, suggest a bus instead"
            if traveler.home_city.strip().lower() == chosen_city.strip().lower():
                return_transport = 400.0
                transport_desc = f"Local bus / tuk-tuk within {chosen_city} — est. LKR {return_transport:.0f} return"
            else:
                return_transport = DEFAULT_BUS_RETURN_FARE_LKR
                transport_desc = (
                    f"Intercity Express Bus (suggested — no direct train from {traveler.home_city} "
                    f"to {chosen_city}) — est. LKR {return_transport:.0f} return"
                )
        trace.append(
            ToolTraceItem(
                step=3,
                tool_name="search_train",
                tool_input={"origin": traveler.home_city, "destination": chosen_city},
                tool_output=train_out,
                duration_ms=round((time.perf_counter() - t2) * 1000, 2),
            )
        )

        # Step 4: get_attractions
        t3 = time.perf_counter()
        city_attractions = self.destination_service.get_destinations_by_city(chosen_city)
        selected_attractions = self._choose_attractions_for_budget(
            city_attractions=city_attractions,
            budget_lkr=traveler.weekend_budget_LKR,
            return_transport=return_transport,
            question=request.question,
        )
        if city_attractions:
            attr_out = str(
                [{"name": d.name, "cost_LKR": d.entry_fee} for d in city_attractions]
            )
        else:
            attr_out = f"No attraction data for {chosen_city}"
        trace.append(
            ToolTraceItem(
                step=4,
                tool_name="get_attractions",
                tool_input={"city": chosen_city},
                tool_output=attr_out,
                duration_ms=round((time.perf_counter() - t3) * 1000, 2),
            )
        )

        attractions_cost = sum(d.entry_fee for d in selected_attractions)
        estimated_food = self._estimate_food_cost(traveler.weekend_budget_LKR)
        total_cost = round(return_transport + attractions_cost + estimated_food, 2)
        within_budget = total_cost <= traveler.weekend_budget_LKR

        weather_summary = (
            weather.summary
            if weather
            else f"No live weather data for {chosen_city}; pack for typical tropical conditions."
        )

        itinerary = self._build_itinerary(
            origin=traveler.home_city,
            destination=chosen_city,
            transport_desc=transport_desc,
            attractions=selected_attractions if selected_attractions else city_attractions,
            weather_summary=weather_summary,
        )

        packing_tips = self._build_packing_tips(
            weather=weather,
            attractions=selected_attractions if selected_attractions else city_attractions,
        )

        return AgentPlanResponse(
            destination=chosen_city,
            transport=transport_desc,
            weather_summary=weather_summary,
            estimated_total_cost_LKR=total_cost,
            within_budget=within_budget,
            itinerary=itinerary,
            packing_tips=packing_tips,
            user_id=traveler.user_id,
            traveler_name=traveler.name,
            origin_city=traveler.home_city,
            budget_LKR=traveler.weekend_budget_LKR,
            thread_id=request.thread_id,
            question=request.question,
            mode_used="deterministic",
            cost_breakdown=CostBreakdown(
                return_transport_LKR=round(return_transport, 2),
                attractions_LKR=round(attractions_cost, 2),
                estimated_food_LKR=round(estimated_food, 2),
                total_LKR=total_cost,
                budget_LKR=round(traveler.weekend_budget_LKR, 2),
                remaining_LKR=round(traveler.weekend_budget_LKR - total_cost, 2),
            ),
            attractions_matched=selected_attractions if selected_attractions else city_attractions,
            tool_trace=trace,
            created_at=datetime.now().isoformat(timespec="seconds"),
        )

    def _select_destination_city(
        self,
        question: str,
        traveler: Any,
        all_destinations: List[DestinationResponse],
    ) -> str:
        by_city: Dict[str, List[DestinationResponse]] = {}
        for dest in all_destinations:
            by_city.setdefault(dest.city, []).append(dest)

        if not by_city:
            return "Galle"

        q_lower = question.lower()

        # 1. Explicit city mention in the user's question (word-boundary match)
        for city in sorted(by_city.keys(), key=len, reverse=True):
            if re.search(rf"\b{re.escape(city.lower())}\b", q_lower):
                return city

        # 2. Check train-only destination cities (e.g. Badulla/Matara) if explicitly named
        for route in self.data_service.get_all_trains():
            if re.search(rf"\b{re.escape(route.destination.lower())}\b", q_lower):
                return route.destination

        # 3. Multi-criteria scoring across all live cities
        q_tokens = set(re.findall(r"[a-z]+", q_lower))
        food_est = self._estimate_food_cost(traveler.weekend_budget_LKR)

        best_city = None
        best_score = float("-inf")

        for city, dests in by_city.items():
            # Prefer traveling outside home city unless it's the only city
            is_home = city.strip().lower() == traveler.home_city.strip().lower()
            if is_home and len(by_city) > 1:
                continue

            train_res = self.data_service.search_train(traveler.home_city, city)
            return_transport = (
                float(train_res.return_fare_LKR)
                if train_res.available and train_res.return_fare_LKR is not None
                else DEFAULT_BUS_RETURN_FARE_LKR
            )
            chosen = self._choose_attractions_for_budget(
                dests, traveler.weekend_budget_LKR, return_transport, question
            )
            attr_cost = sum(d.entry_fee for d in chosen)
            total_cost = return_transport + attr_cost + food_est

            score = 0.0
            if total_cost <= traveler.weekend_budget_LKR:
                score += 55.0
                # Reward comfortable budget headroom
                score += min(10.0, (traveler.weekend_budget_LKR - total_cost) / 500.0)
            else:
                score -= (total_cost - traveler.weekend_budget_LKR) / 250.0

            if train_res.available:
                score += 18.0

            if traveler.preferred_category:
                pref = traveler.preferred_category.value.lower()
                if any(d.category.value.lower() == pref for d in dests):
                    score += 24.0

            # Question keyword affinity (category, tags, description)
            for d in dests:
                haystack = (
                    f"{d.category.value} {d.description} {' '.join(d.tags)}".lower()
                )
                for tok in q_tokens:
                    if len(tok) >= 4 and tok in haystack:
                        score += 8.0

            avg_rating = sum(d.rating for d in dests) / max(len(dests), 1)
            score += avg_rating * 3.0
            if any(d.is_unesco for d in dests):
                score += 4.0

            weather = self.data_service.get_weather(city)
            if weather and not weather.rain_likely:
                score += 5.0

            if score > best_score:
                best_score = score
                best_city = city

        return best_city or next(iter(by_city.keys()))

    @staticmethod
    def _estimate_food_cost(budget_lkr: float) -> float:
        if budget_lkr <= 5000:
            return 1800.0
        if budget_lkr <= 8000:
            return 2200.0
        return 2600.0

    @staticmethod
    def _choose_attractions_for_budget(
        city_attractions: List[DestinationResponse],
        budget_lkr: float,
        return_transport: float,
        question: str,
    ) -> List[DestinationResponse]:
        if not city_attractions:
            return []

        q_lower = question.lower()
        food_est = CeylonTravelAgentService._estimate_food_cost(budget_lkr)
        available_for_attractions = max(0.0, budget_lkr - return_transport - food_est)

        # Sort by keyword relevance, rating, then lower entry fee
        def rank_key(d: DestinationResponse) -> tuple:
            keyword_hit = int(
                d.name.lower() in q_lower
                or d.category.value.lower() in q_lower
                or any(t.lower() in q_lower for t in d.tags)
            )
            return (-keyword_hit, -d.rating, d.entry_fee)

        ordered = sorted(city_attractions, key=rank_key)
        picked: List[DestinationResponse] = []
        running_fee = 0.0
        for d in ordered:
            if running_fee + d.entry_fee <= available_for_attractions or not picked:
                picked.append(d)
                running_fee += d.entry_fee
                if len(picked) >= 3:
                    break
        return picked

    @staticmethod
    def _build_itinerary(
        origin: str,
        destination: str,
        transport_desc: str,
        attractions: List[DestinationResponse],
        weather_summary: str,
    ) -> List[str]:
        day1_attr = attractions[0].name if len(attractions) >= 1 else f"{destination} town walk"
        day2_attr = (
            attractions[1].name
            if len(attractions) >= 2
            else (attractions[0].name if attractions else f"{destination} local market")
        )
        extra_attr = attractions[2].name if len(attractions) >= 3 else None

        steps = [
            f"Day 1 Morning: Depart {origin} via {transport_desc.split('—')[0].strip()} and check into a budget guesthouse in {destination}.",
            f"Day 1 Afternoon: Explore {day1_attr} ({weather_summary.split(',')[0].lower()} weather) followed by authentic Sri Lankan rice & curry dinner.",
            f"Day 2 Morning: Early visit to {day2_attr}"
            + (f" and {extra_attr}" if extra_attr else "")
            + " to beat midday crowds and capture scenic views.",
            f"Day 2 Afternoon: Pick up local Ceylon tea/snacks at the bazaar and take the return journey back to {origin}.",
        ]
        return steps

    @staticmethod
    def _build_packing_tips(
        weather: Optional[Any], attractions: List[DestinationResponse]
    ) -> str:
        tips: List[str] = []
        if weather:
            if weather.rain_likely:
                tips.append("compact umbrella or light rain poncho, waterproof phone pouch")
            if weather.temp_c <= 21:
                tips.append("warm hoodie or fleece layer for cool misty evenings")
            elif weather.temp_c >= 29:
                tips.append("breathable cotton clothing, sunglasses, SPF 50 sunscreen, and refillable water bottle")
            else:
                tips.append("light comfortable layers and sun hat")
        else:
            tips.append("breathable layers, light rain jacket, and refillable water bottle")

        categories = {d.category.value for d in attractions}
        if "Temple" in categories:
            tips.append("modest attire covering shoulders and knees for temple entry")
        if "Beach" in categories:
            tips.append("swimwear, quick-dry towel, and flip-flops")
        if "Adventure" in categories or "Hill Country" in categories:
            tips.append("sturdy walking/hiking shoes with good grip")

        return "Pack " + "; ".join(tips) + "."


def ask(
    question: str,
    user_id: str = "1",
    thread_id: str = "default",
    mode: str = "auto",
) -> AgentPlanResponse:
    """Standalone convenience wrapper matching the Ceylon Travel Agent script signature."""
    dest_service = DestinationService()
    data_service = TravelDataService()
    agent_service = CeylonTravelAgentService(
        destination_service=dest_service, data_service=data_service
    )
    return agent_service.plan_trip(
        AgentPlanRequest(
            user_id=user_id,
            question=question,
            thread_id=thread_id,
            mode=mode,  # type: ignore[arg-type]
        )
    )
