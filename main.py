from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware

from agent import CeylonTravelAgentService
from models import (
    AgentPlanRequest,
    AgentPlanResponse,
    Category,
    DestinationCreate,
    DestinationResponse,
    DestinationUpdate,
    Province,
    TrainRoute,
    TrainSearchResponse,
    TravelerCreate,
    TravelerProfile,
    TravelerUpdate,
    WeatherInfo,
)
from services import DestinationService, TravelDataService

app = FastAPI(
    title="Ceylon Travel Assistant API",
    description="End-to-end Sri Lankan weekend travel API synced with the Ceylon Travel AI Agent.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

destination_service = DestinationService()
data_service = TravelDataService()
agent_service = CeylonTravelAgentService(
    destination_service=destination_service,
    data_service=data_service,
)


@app.get("/health", tags=["System"])
def health_check() -> Dict[str, Any]:
    destinations = destination_service.get_all_destinations()
    travelers = data_service.get_all_travelers()
    weather = data_service.get_all_weather()
    trains = data_service.get_all_trains()
    return {
        "status": "healthy",
        "service": "Ceylon Travel Assistant API",
        "destinations_count": len(destinations),
        "travelers_count": len(travelers),
        "weather_cities_count": len(weather),
        "train_routes_count": len(trains),
        "agent": agent_service.get_status(),
    }


# ---------------------------------------------------------------------------
# Destinations CRUD
# ---------------------------------------------------------------------------
@app.post(
    "/destinations",
    response_model=DestinationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Destinations"],
)
def create_destination(destination: DestinationCreate) -> DestinationResponse:
    try:
        return destination_service.create_destination(destination)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))


@app.get(
    "/destinations",
    response_model=List[DestinationResponse],
    tags=["Destinations"],
)
def get_all_destinations(
    city: Optional[str] = Query(default=None),
    province: Optional[Province] = Query(default=None),
    category: Optional[Category] = Query(default=None),
    max_entry_fee: Optional[float] = Query(default=None, ge=0),
    is_unesco: Optional[bool] = Query(default=None),
    search: Optional[str] = Query(default=None),
) -> List[DestinationResponse]:
    return destination_service.get_all_destinations(
        city=city,
        province=province,
        category=category,
        max_entry_fee=max_entry_fee,
        is_unesco=is_unesco,
        search=search,
    )


@app.get(
    "/destinations/{dest_id}",
    response_model=DestinationResponse,
    tags=["Destinations"],
)
def get_destination_by_id(dest_id: int) -> DestinationResponse:
    destination = destination_service.get_destination(dest_id)
    if not destination:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Destination not found"
        )
    return destination


@app.put(
    "/destinations/{dest_id}",
    response_model=DestinationResponse,
    tags=["Destinations"],
)
def update_destination(
    dest_id: int, update_data: DestinationUpdate
) -> DestinationResponse:
    try:
        updated = destination_service.update_destination(dest_id, update_data)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Destination not found"
        )
    return updated


@app.delete("/destinations/{dest_id}", tags=["Destinations"])
def delete_destination(dest_id: int) -> Dict[str, Any]:
    deleted = destination_service.delete_destination(dest_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Destination not found"
        )
    return {"deleted": True, "id": dest_id}


# ---------------------------------------------------------------------------
# Travelers CRUD
# ---------------------------------------------------------------------------
@app.get(
    "/travelers",
    response_model=List[TravelerProfile],
    tags=["Travelers"],
)
def get_all_travelers() -> List[TravelerProfile]:
    return data_service.get_all_travelers()


@app.get(
    "/travelers/{user_id}",
    response_model=TravelerProfile,
    tags=["Travelers"],
)
def get_traveler(user_id: str) -> TravelerProfile:
    traveler = data_service.get_traveler(user_id)
    if not traveler:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Traveler not found"
        )
    return traveler


@app.post(
    "/travelers",
    response_model=TravelerProfile,
    status_code=status.HTTP_201_CREATED,
    tags=["Travelers"],
)
def create_traveler(traveler: TravelerCreate) -> TravelerProfile:
    return data_service.create_traveler(traveler)


@app.put(
    "/travelers/{user_id}",
    response_model=TravelerProfile,
    tags=["Travelers"],
)
def update_traveler(user_id: str, update_data: TravelerUpdate) -> TravelerProfile:
    updated = data_service.update_traveler(user_id, update_data)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Traveler not found"
        )
    return updated


@app.delete("/travelers/{user_id}", tags=["Travelers"])
def delete_traveler(user_id: str) -> Dict[str, Any]:
    deleted = data_service.delete_traveler(user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Traveler not found"
        )
    return {"deleted": True, "user_id": user_id}


# ---------------------------------------------------------------------------
# Weather & Trains
# ---------------------------------------------------------------------------
@app.get("/weather", response_model=List[WeatherInfo], tags=["Weather & Trains"])
def get_all_weather() -> List[WeatherInfo]:
    return data_service.get_all_weather()


@app.get("/weather/{city}", response_model=WeatherInfo, tags=["Weather & Trains"])
def get_weather_by_city(city: str) -> WeatherInfo:
    weather = data_service.get_weather(city)
    if not weather:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No weather data found for {city}",
        )
    return weather


@app.get("/trains", response_model=List[TrainRoute], tags=["Weather & Trains"])
def get_all_trains() -> List[TrainRoute]:
    return data_service.get_all_trains()


@app.get(
    "/trains/search",
    response_model=TrainSearchResponse,
    tags=["Weather & Trains"],
)
def search_trains(
    origin: str = Query(..., min_length=2),
    destination: str = Query(..., min_length=2),
) -> TrainSearchResponse:
    return data_service.search_train(origin=origin, destination=destination)


# ---------------------------------------------------------------------------
# Ceylon Travel AI Agent
# ---------------------------------------------------------------------------
@app.get("/agent/status", tags=["AI Agent"])
def get_agent_status() -> Dict[str, Any]:
    return agent_service.get_status()


@app.post(
    "/agent/plan",
    response_model=AgentPlanResponse,
    tags=["AI Agent"],
)
def plan_weekend_trip(request: AgentPlanRequest) -> AgentPlanResponse:
    try:
        return agent_service.plan_trip(request)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@app.get(
    "/agent/history/{thread_id}",
    response_model=List[AgentPlanResponse],
    tags=["AI Agent"],
)
def get_agent_history(thread_id: str) -> List[AgentPlanResponse]:
    return agent_service.get_history(thread_id)


@app.delete("/agent/history/{thread_id}", tags=["AI Agent"])
def clear_agent_history(thread_id: str) -> Dict[str, Any]:
    cleared = agent_service.clear_history(thread_id)
    return {"cleared": cleared, "thread_id": thread_id}
