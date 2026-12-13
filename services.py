from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import threading
from typing import Any, Dict, List, Optional

from models import (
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

DEFAULT_STORE_PATH = Path(__file__).resolve().parent / "data" / "travel_store.json"

CITY_COORDINATES: Dict[str, tuple[float, float]] = {
    "colombo": (6.9271, 79.8612),
    "kandy": (7.2906, 80.6337),
    "galle": (6.0535, 80.2210),
    "jaffna": (9.6615, 80.0255),
    "nuwara eliya": (6.9497, 80.7891),
    "ella": (6.8667, 81.0466),
    "sigiriya": (7.9570, 80.7603),
    "matara": (5.9549, 80.5550),
    "negombo": (7.2008, 79.8737),
    "badulla": (6.9934, 81.0550),
    "trincomalee": (8.5874, 81.2152),
    "anuradhapura": (8.3114, 80.4037),
    "polonnaruwa": (7.9403, 81.0188),
    "mirissa": (5.9483, 80.4716),
    "arugam bay": (6.8406, 81.8364),
    "dambulla": (7.8742, 80.6511),
}

DEFAULT_SEED_DATA: Dict[str, Any] = {
    "next_destination_id": 14,
    "destinations": [
        {
            "id": 0,
            "name": "Temple of Tooth",
            "city": "Kandy",
            "province": "Central",
            "category": "Temple",
            "description": "Sacred Buddhist temple housing the relic of the tooth of the Buddha beside Kandy Lake.",
            "entry_fee": 2000.0,
            "rating": 5,
            "is_unesco": True,
            "tags": ["sacred", "culture", "unesco", "history"],
            "latitude": 7.2936,
            "longitude": 80.6413,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 1,
            "name": "Peradeniya Botanical Garden",
            "city": "Kandy",
            "province": "Central",
            "category": "Nature",
            "description": "Renowned 147-acre royal botanical gardens famous for orchids, giant bamboo, and palm avenues.",
            "entry_fee": 1000.0,
            "rating": 5,
            "is_unesco": False,
            "tags": ["garden", "nature", "orchids", "relaxing"],
            "latitude": 7.2683,
            "longitude": 80.5965,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 2,
            "name": "Galle Face Green",
            "city": "Colombo",
            "province": "Western",
            "category": "Beach",
            "description": "Iconic oceanfront urban promenade ideal for sunset walks, street food, and sea breeze.",
            "entry_fee": 0.0,
            "rating": 4,
            "is_unesco": False,
            "tags": ["sunset", "street-food", "ocean", "free"],
            "latitude": 6.9275,
            "longitude": 79.8448,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 3,
            "name": "Colombo National Museum",
            "city": "Colombo",
            "province": "Western",
            "category": "Heritage",
            "description": "Sri Lanka's largest museum showcasing royal regalia, ancient artifacts, and Kandyan heritage.",
            "entry_fee": 500.0,
            "rating": 4,
            "is_unesco": False,
            "tags": ["museum", "history", "colonial", "culture"],
            "latitude": 6.9101,
            "longitude": 79.8609,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 4,
            "name": "Galle Fort",
            "city": "Galle",
            "province": "Southern",
            "category": "Heritage",
            "description": "16th-century Portuguese and Dutch fortified coastal town with lighthouse, ramparts, and cafes.",
            "entry_fee": 0.0,
            "rating": 5,
            "is_unesco": True,
            "tags": ["unesco", "fort", "coastal", "architecture", "free"],
            "latitude": 6.0269,
            "longitude": 80.217,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 5,
            "name": "Jungle Beach",
            "city": "Galle",
            "province": "Southern",
            "category": "Beach",
            "description": "Sheltered turquoise bay tucked behind Rumassala hill, great for swimming and snorkeling.",
            "entry_fee": 0.0,
            "rating": 5,
            "is_unesco": False,
            "tags": ["beach", "snorkeling", "calm-water", "free"],
            "latitude": 6.0176,
            "longitude": 80.2412,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 6,
            "name": "Gregory Lake",
            "city": "Nuwara Eliya",
            "province": "Central",
            "category": "Hill Country",
            "description": "Scenic highland lake surrounded by misty tea hills, boating docks, and lakeside trails.",
            "entry_fee": 500.0,
            "rating": 4,
            "is_unesco": False,
            "tags": ["lake", "misty", "boating", "cool-climate"],
            "latitude": 6.957,
            "longitude": 80.7795,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 7,
            "name": "Hakgala Botanical Garden",
            "city": "Nuwara Eliya",
            "province": "Central",
            "category": "Nature",
            "description": "High-altitude botanical garden famed for roses, ferns, cloud-forest flora, and mountain views.",
            "entry_fee": 1000.0,
            "rating": 4,
            "is_unesco": False,
            "tags": ["botanical", "highlands", "roses", "flora"],
            "latitude": 6.9242,
            "longitude": 80.8224,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 8,
            "name": "Nine Arch Bridge",
            "city": "Ella",
            "province": "Uva",
            "category": "Hill Country",
            "description": "Iconic colonial-era stone viaduct surrounded by emerald tea estates and jungle hills.",
            "entry_fee": 0.0,
            "rating": 5,
            "is_unesco": False,
            "tags": ["railway", "photography", "tea-country", "free"],
            "latitude": 6.8768,
            "longitude": 81.0608,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 9,
            "name": "Little Adam's Peak",
            "city": "Ella",
            "province": "Uva",
            "category": "Adventure",
            "description": "Accessible ridge hike offering sweeping panoramic views across Ella Gap and tea plantations.",
            "entry_fee": 0.0,
            "rating": 5,
            "is_unesco": False,
            "tags": ["hiking", "sunrise", "mountains", "free"],
            "latitude": 6.8576,
            "longitude": 81.0652,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 10,
            "name": "Sigiriya Rock Fortress",
            "city": "Sigiriya",
            "province": "North-Central",
            "category": "Heritage",
            "description": "5th-century sky citadel and royal palace perched atop a dramatic 200m volcanic rock.",
            "entry_fee": 6000.0,
            "rating": 5,
            "is_unesco": True,
            "tags": ["unesco", "fortress", "frescoes", "iconic"],
            "latitude": 7.957,
            "longitude": 80.7603,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 11,
            "name": "Pidurangala Rock",
            "city": "Sigiriya",
            "province": "North-Central",
            "category": "Adventure",
            "description": "Ancient monastery rock climb offering the best sunrise viewpoint facing Sigiriya Lion Rock.",
            "entry_fee": 1000.0,
            "rating": 5,
            "is_unesco": False,
            "tags": ["hiking", "sunrise", "viewpoint", "budget"],
            "latitude": 7.9669,
            "longitude": 80.7619,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 12,
            "name": "Jaffna Fort",
            "city": "Jaffna",
            "province": "Northern",
            "category": "Heritage",
            "description": "Star-shaped coastal fortress built by the Portuguese and expanded by the Dutch overlooking the lagoon.",
            "entry_fee": 500.0,
            "rating": 4,
            "is_unesco": False,
            "tags": ["fort", "lagoon", "northern-heritage", "sunset"],
            "latitude": 9.6621,
            "longitude": 80.0085,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
        {
            "id": 13,
            "name": "Nallur Kandaswamy Temple",
            "city": "Jaffna",
            "province": "Northern",
            "category": "Temple",
            "description": "Historic Dravidian-style Hindu kovil famous for its golden gopuram and vibrant traditions.",
            "entry_fee": 0.0,
            "rating": 5,
            "is_unesco": False,
            "tags": ["temple", "culture", "architecture", "free"],
            "latitude": 9.6746,
            "longitude": 80.0294,
            "created_at": "2026-12-03T10:18:51",
            "updated_at": "2026-12-03T10:18:51",
        },
    ],
    "travelers": {
        "1": {
            "user_id": "1",
            "name": "Amal",
            "home_city": "Colombo",
            "weekend_budget_LKR": 5000.0,
            "preferred_category": "Beach",
            "bio": "Weekend explorer from Colombo looking for scenic rail trips and coastal escapes.",
        },
        "2": {
            "user_id": "2",
            "name": "Nimal",
            "home_city": "Kandy",
            "weekend_budget_LKR": 7500.0,
            "preferred_category": "Hill Country",
            "bio": "Hill-country traveler based in Kandy who enjoys botanical walks and heritage.",
        },
        "3": {
            "user_id": "3",
            "name": "Kasun",
            "home_city": "Galle",
            "weekend_budget_LKR": 6000.0,
            "preferred_category": "Heritage",
            "bio": "Southern coast creative passionate about UNESCO sites and fort towns.",
        },
        "4": {
            "user_id": "4",
            "name": "Tharindu",
            "home_city": "Negombo",
            "weekend_budget_LKR": 10000.0,
            "preferred_category": "Adventure",
            "bio": "Adventure seeker with a flexible weekend budget for highlands and ancient citadels.",
        },
        "5": {
            "user_id": "5",
            "name": "Sahan",
            "home_city": "Jaffna",
            "weekend_budget_LKR": 4500.0,
            "preferred_category": "Temple",
            "bio": "Budget-conscious traveler from Jaffna seeking practical cultural getaways.",
        },
    },
    "weather": {
        "Kandy": {
            "city": "Kandy",
            "summary": "Warm and cloudy, 25C, light rain likely",
            "temp_c": 25,
            "rain_likely": True,
            "condition": "Cloudy / Light Rain",
        },
        "Colombo": {
            "city": "Colombo",
            "summary": "Hot and humid, 30C, partly cloudy",
            "temp_c": 30,
            "rain_likely": False,
            "condition": "Partly Cloudy",
        },
        "Galle": {
            "city": "Galle",
            "summary": "Warm and sunny, 29C, sea breeze",
            "temp_c": 29,
            "rain_likely": False,
            "condition": "Sunny / Sea Breeze",
        },
        "Jaffna": {
            "city": "Jaffna",
            "summary": "Hot and dry, 32C, clear skies",
            "temp_c": 32,
            "rain_likely": False,
            "condition": "Clear & Sunny",
        },
        "Nuwara Eliya": {
            "city": "Nuwara Eliya",
            "summary": "Cool and misty, 18C, rain likely",
            "temp_c": 18,
            "rain_likely": True,
            "condition": "Misty / Rain Likely",
        },
        "Ella": {
            "city": "Ella",
            "summary": "Pleasant and breezy, 22C, afternoon mist",
            "temp_c": 22,
            "rain_likely": False,
            "condition": "Breezy Highlands",
        },
        "Sigiriya": {
            "city": "Sigiriya",
            "summary": "Warm and sunny, 31C, dry breeze",
            "temp_c": 31,
            "rain_likely": False,
            "condition": "Warm & Sunny",
        },
    },
    "trains": [
        {
            "origin": "Colombo",
            "destination": "Kandy",
            "train": "Udarata Manike",
            "duration": "approx 2h 45m",
            "fare_LKR": 300.0,
        },
        {
            "origin": "Colombo",
            "destination": "Galle",
            "train": "Ruhunu Kumari",
            "duration": "approx 2h 15m",
            "fare_LKR": 250.0,
        },
        {
            "origin": "Colombo",
            "destination": "Jaffna",
            "train": "Yal Devi",
            "duration": "approx 6h 30m",
            "fare_LKR": 500.0,
        },
        {
            "origin": "Colombo",
            "destination": "Badulla",
            "train": "Podi Menike",
            "duration": "approx 8h 30m",
            "fare_LKR": 450.0,
        },
        {
            "origin": "Colombo",
            "destination": "Matara",
            "train": "Galu Kumari",
            "duration": "approx 2h 30m",
            "fare_LKR": 300.0,
        },
        {
            "origin": "Kandy",
            "destination": "Ella",
            "train": "Ella Odyssey",
            "duration": "approx 6h 00m",
            "fare_LKR": 400.0,
        },
        {
            "origin": "Galle",
            "destination": "Colombo",
            "train": "Ruhunu Kumari",
            "duration": "approx 2h 15m",
            "fare_LKR": 250.0,
        },
        {
            "origin": "Kandy",
            "destination": "Colombo",
            "train": "Udarata Manike",
            "duration": "approx 2h 45m",
            "fare_LKR": 300.0,
        },
        {
            "origin": "Jaffna",
            "destination": "Colombo",
            "train": "Yal Devi",
            "duration": "approx 6h 30m",
            "fare_LKR": 500.0,
        },
    ],
}

_STORE_LOCKS: Dict[str, threading.RLock] = {}
_LOCKS_GUARD = threading.Lock()


def _get_lock(store_path: Path) -> threading.RLock:
    key = str(store_path.resolve())
    with _LOCKS_GUARD:
        if key not in _STORE_LOCKS:
            _STORE_LOCKS[key] = threading.RLock()
        return _STORE_LOCKS[key]


class _BaseJsonStoreService:
    def __init__(self, store_path: Path | str = DEFAULT_STORE_PATH):
        self.store_path = Path(store_path)
        self._lock = _get_lock(self.store_path)
        self._ensure_initialized()

    def _ensure_initialized(self) -> None:
        with self._lock:
            if not self.store_path.exists():
                self.store_path.parent.mkdir(parents=True, exist_ok=True)
                self._write_raw(deepcopy(DEFAULT_SEED_DATA))

    def _read_raw(self) -> Dict[str, Any]:
        with self._lock:
            self._ensure_initialized()
            with self.store_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            return data

    def _write_raw(self, data: Dict[str, Any]) -> None:
        with self._lock:
            self.store_path.parent.mkdir(parents=True, exist_ok=True)
            with self.store_path.open("w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)


class DestinationService(_BaseJsonStoreService):
    def create_destination(self, create_data: DestinationCreate) -> DestinationResponse:
        with self._lock:
            store = self._read_raw()
            destinations: List[Dict[str, Any]] = store.get("destinations", [])

            target_name = create_data.name.strip().lower()
            for dest in destinations:
                if dest["name"].strip().lower() == target_name:
                    raise ValueError(f"{create_data.name} already exists")

            dest_id = int(store.get("next_destination_id", len(destinations)))
            now = datetime.now().isoformat(timespec="seconds")

            lat = create_data.latitude
            lon = create_data.longitude
            if lat is None or lon is None:
                fallback_coords = CITY_COORDINATES.get(create_data.city.strip().lower())
                if fallback_coords:
                    lat = lat if lat is not None else fallback_coords[0]
                    lon = lon if lon is not None else fallback_coords[1]

            new_destination = {
                "id": dest_id,
                "name": create_data.name.strip(),
                "city": create_data.city.strip(),
                "province": create_data.province.value,
                "category": create_data.category.value,
                "description": create_data.description,
                "entry_fee": float(create_data.entry_fee),
                "rating": int(create_data.rating),
                "is_unesco": bool(create_data.is_unesco),
                "tags": list(create_data.tags),
                "latitude": lat,
                "longitude": lon,
                "created_at": now,
                "updated_at": now,
            }

            destinations.append(new_destination)
            store["destinations"] = destinations
            store["next_destination_id"] = dest_id + 1
            self._write_raw(store)
            return DestinationResponse(**new_destination)

    # Backwards-compatible alias for earlier draft
    def add_destination(self, create_data: DestinationCreate) -> DestinationResponse:
        return self.create_destination(create_data)

    def get_destination(self, dest_id: int) -> Optional[DestinationResponse]:
        store = self._read_raw()
        for dest in store.get("destinations", []):
            if dest["id"] == dest_id:
                return DestinationResponse(**dest)
        return None

    def get_all_destinations(
        self,
        city: Optional[str] = None,
        province: Optional[Province] = None,
        category: Optional[Category] = None,
        max_entry_fee: Optional[float] = None,
        is_unesco: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> List[DestinationResponse]:
        store = self._read_raw()
        items = [DestinationResponse(**d) for d in store.get("destinations", [])]

        if city:
            c_lower = city.strip().lower()
            items = [d for d in items if d.city.strip().lower() == c_lower]
        if province:
            p_val = province.value if isinstance(province, Province) else str(province)
            items = [d for d in items if d.province.value.lower() == p_val.lower()]
        if category:
            cat_val = category.value if isinstance(category, Category) else str(category)
            items = [d for d in items if d.category.value.lower() == cat_val.lower()]
        if max_entry_fee is not None:
            items = [d for d in items if d.entry_fee <= max_entry_fee]
        if is_unesco is not None:
            items = [d for d in items if d.is_unesco == is_unesco]
        if search:
            q = search.strip().lower()
            items = [
                d
                for d in items
                if q in d.name.lower()
                or q in d.city.lower()
                or q in d.description.lower()
                or any(q in t.lower() for t in d.tags)
            ]

        return items

    def get_destinations_by_city(self, city: str) -> List[DestinationResponse]:
        return self.get_all_destinations(city=city)

    def update_destination(
        self, dest_id: int, update_data: DestinationUpdate
    ) -> Optional[DestinationResponse]:
        with self._lock:
            store = self._read_raw()
            destinations: List[Dict[str, Any]] = store.get("destinations", [])
            idx = next((i for i, d in enumerate(destinations) if d["id"] == dest_id), None)
            if idx is None:
                return None

            payload = update_data.model_dump(exclude_unset=True)
            if "name" in payload and payload["name"] is not None:
                candidate = payload["name"].strip().lower()
                for d in destinations:
                    if d["id"] != dest_id and d["name"].strip().lower() == candidate:
                        raise ValueError(f"{payload['name']} already exists")
                payload["name"] = payload["name"].strip()

            if "city" in payload and payload["city"] is not None:
                payload["city"] = payload["city"].strip()
            if "province" in payload and isinstance(payload["province"], Province):
                payload["province"] = payload["province"].value
            if "category" in payload and isinstance(payload["category"], Category):
                payload["category"] = payload["category"].value

            updated = {**destinations[idx], **payload}
            updated["updated_at"] = datetime.now().isoformat(timespec="seconds")
            destinations[idx] = updated
            store["destinations"] = destinations
            self._write_raw(store)
            return DestinationResponse(**updated)

    def delete_destination(self, dest_id: int) -> bool:
        with self._lock:
            store = self._read_raw()
            destinations: List[Dict[str, Any]] = store.get("destinations", [])
            new_destinations = [d for d in destinations if d["id"] != dest_id]
            if len(new_destinations) == len(destinations):
                return False
            store["destinations"] = new_destinations
            self._write_raw(store)
            return True


class TravelDataService(_BaseJsonStoreService):
    def get_all_travelers(self) -> List[TravelerProfile]:
        store = self._read_raw()
        travelers = store.get("travelers", {})
        return [
            TravelerProfile(**self._normalize_traveler(v))
            for _, v in sorted(
                travelers.items(),
                key=lambda kv: int(kv[0]) if str(kv[0]).isdigit() else 999999,
            )
        ]

    def get_traveler(self, user_id: str) -> Optional[TravelerProfile]:
        store = self._read_raw()
        raw = store.get("travelers", {}).get(str(user_id))
        if not raw:
            return None
        return TravelerProfile(**self._normalize_traveler(raw))

    def create_traveler(self, data: TravelerCreate) -> TravelerProfile:
        with self._lock:
            store = self._read_raw()
            travelers: Dict[str, Dict[str, Any]] = store.get("travelers", {})
            numeric_ids = [int(k) for k in travelers.keys() if str(k).isdigit()]
            next_id = str(max(numeric_ids, default=0) + 1)

            profile = {
                "user_id": next_id,
                "name": data.name.strip(),
                "home_city": data.home_city.strip(),
                "weekend_budget_LKR": float(data.weekend_budget_LKR),
                "preferred_category": data.preferred_category.value
                if data.preferred_category
                else None,
                "bio": data.bio,
            }
            travelers[next_id] = profile
            store["travelers"] = travelers
            self._write_raw(store)
            return TravelerProfile(**profile)

    def update_traveler(
        self, user_id: str, data: TravelerUpdate
    ) -> Optional[TravelerProfile]:
        with self._lock:
            store = self._read_raw()
            travelers: Dict[str, Dict[str, Any]] = store.get("travelers", {})
            key = str(user_id)
            if key not in travelers:
                return None
            payload = data.model_dump(exclude_unset=True)
            if "preferred_category" in payload and isinstance(
                payload["preferred_category"], Category
            ):
                payload["preferred_category"] = payload["preferred_category"].value
            updated = {**self._normalize_traveler(travelers[key]), **payload}
            travelers[key] = updated
            store["travelers"] = travelers
            self._write_raw(store)
            return TravelerProfile(**updated)

    def delete_traveler(self, user_id: str) -> bool:
        with self._lock:
            store = self._read_raw()
            travelers: Dict[str, Dict[str, Any]] = store.get("travelers", {})
            key = str(user_id)
            if key not in travelers:
                return False
            del travelers[key]
            store["travelers"] = travelers
            self._write_raw(store)
            return True

    def get_all_weather(self) -> List[WeatherInfo]:
        store = self._read_raw()
        return [WeatherInfo(**w) for w in store.get("weather", {}).values()]

    def get_weather(self, city: str) -> Optional[WeatherInfo]:
        store = self._read_raw()
        target = city.strip().lower()
        for key, w in store.get("weather", {}).items():
            if key.strip().lower() == target or w.get("city", "").strip().lower() == target:
                return WeatherInfo(**w)
        return None

    def get_all_trains(self) -> List[TrainRoute]:
        store = self._read_raw()
        return [TrainRoute(**t) for t in store.get("trains", [])]

    def search_train(self, origin: str, destination: str) -> TrainSearchResponse:
        o_norm = origin.strip()
        d_norm = destination.strip()
        for route in self.get_all_trains():
            if (
                route.origin.strip().lower() == o_norm.lower()
                and route.destination.strip().lower() == d_norm.lower()
            ):
                return TrainSearchResponse(
                    available=True,
                    origin=route.origin,
                    destination=route.destination,
                    route=route,
                    return_fare_LKR=round(route.fare_LKR * 2, 2),
                    message=(
                        f"{route.train} runs from {route.origin} to {route.destination} "
                        f"({route.duration}), one-way LKR {route.fare_LKR:.0f}, "
                        f"return LKR {route.fare_LKR * 2:.0f}."
                    ),
                )
        return TrainSearchResponse(
            available=False,
            origin=o_norm,
            destination=d_norm,
            route=None,
            return_fare_LKR=None,
            message=f"No train data from {o_norm} to {d_norm}, suggest a bus instead.",
        )

    @staticmethod
    def _normalize_traveler(raw: Dict[str, Any]) -> Dict[str, Any]:
        normalized = dict(raw)
        if "Weekend_budget_LKR" in normalized and "weekend_budget_LKR" not in normalized:
            normalized["weekend_budget_LKR"] = normalized.pop("Weekend_budget_LKR")
        return normalized
