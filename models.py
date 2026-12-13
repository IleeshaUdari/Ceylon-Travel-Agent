from enum import Enum
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class Province(str, Enum):
    WESTERN = "Western"
    CENTRAL = "Central"
    SOUTHERN = "Southern"
    NORTHERN = "Northern"
    EASTERN = "Eastern"
    NORTH_WESTERN = "North-Western"
    NORTH_CENTRAL = "North-Central"
    NORTH_EASTERN = "North-Eastern"
    UVA = "Uva"
    SABARAGAMUWA = "Sabaragamuwa"


class Category(str, Enum):
    BEACH = "Beach"
    HERITAGE = "Heritage"
    WILD_LIFE = "Wildlife"
    HILL_COUNTRY = "Hill Country"
    TEMPLE = "Temple"
    ADVENTURE = "Adventure"
    NATURE = "Nature"


class DestinationCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    city: str = Field(..., min_length=2, max_length=50)
    province: Province
    category: Category
    description: str = Field("", max_length=500)
    entry_fee: float = Field(0.0, ge=0)
    rating: int = Field(0, ge=0, le=5)
    is_unesco: bool = False
    tags: List[str] = Field(default_factory=list, examples=[["ancient", "travel"]])
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)


class DestinationUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=100)
    city: Optional[str] = Field(default=None, min_length=2, max_length=50)
    province: Optional[Province] = None
    category: Optional[Category] = None
    description: Optional[str] = Field(default=None, max_length=500)
    entry_fee: Optional[float] = Field(default=None, ge=0)
    rating: Optional[int] = Field(default=None, ge=0, le=5)
    is_unesco: Optional[bool] = None
    tags: Optional[List[str]] = None
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)


class DestinationResponse(BaseModel):
    id: int
    name: str
    city: str
    province: Province
    category: Category
    description: str
    entry_fee: float
    rating: int
    is_unesco: bool
    tags: List[str]
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    created_at: str
    updated_at: str


class TravelerCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=80)
    home_city: str = Field(..., min_length=2, max_length=50)
    weekend_budget_LKR: float = Field(..., gt=0)
    preferred_category: Optional[Category] = None
    bio: str = Field("", max_length=300)


class TravelerUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=80)
    home_city: Optional[str] = Field(default=None, min_length=2, max_length=50)
    weekend_budget_LKR: Optional[float] = Field(default=None, gt=0)
    preferred_category: Optional[Category] = None
    bio: Optional[str] = Field(default=None, max_length=300)


class TravelerProfile(BaseModel):
    user_id: str
    name: str
    home_city: str
    weekend_budget_LKR: float
    preferred_category: Optional[Category] = None
    bio: str = ""


class WeatherInfo(BaseModel):
    city: str
    summary: str
    temp_c: float
    rain_likely: bool
    condition: str


class TrainRoute(BaseModel):
    origin: str
    destination: str
    train: str
    duration: str
    fare_LKR: float


class TrainSearchResponse(BaseModel):
    available: bool
    origin: str
    destination: str
    route: Optional[TrainRoute] = None
    return_fare_LKR: Optional[float] = None
    message: str


class TripPlan(BaseModel):
    destination: str = Field(description="City the person should visit")
    transport: str = Field(
        description="Chosen transport with fare, including whether the fare is one-way or return"
    )
    weather_summary: str = Field(description="One line summary for the destination")
    estimated_total_cost_LKR: float = Field(
        description="Return transport + food + attractions, in LKR"
    )
    within_budget: bool = Field(
        description="True only if estimated cost is within the user's budget"
    )
    itinerary: List[str] = Field(description="Short day by day activities")
    packing_tips: str = Field(description="Packing tips based on the weather")


class ToolTraceItem(BaseModel):
    step: int
    tool_name: str
    tool_input: Dict[str, Any]
    tool_output: str
    duration_ms: float


class CostBreakdown(BaseModel):
    return_transport_LKR: float
    attractions_LKR: float
    estimated_food_LKR: float
    total_LKR: float
    budget_LKR: float
    remaining_LKR: float


class AgentPlanRequest(BaseModel):
    user_id: str = Field("1", description="Traveler profile ID")
    question: str = Field("Plan a weekend trip for me", min_length=2, max_length=1000)
    thread_id: str = Field("default-thread", min_length=1, max_length=120)
    mode: Literal["auto", "deterministic", "openai"] = "auto"


class AgentPlanResponse(TripPlan):
    user_id: str
    traveler_name: str
    origin_city: str
    budget_LKR: float
    thread_id: str
    question: str
    mode_used: str
    cost_breakdown: CostBreakdown
    attractions_matched: List[DestinationResponse] = Field(default_factory=list)
    tool_trace: List[ToolTraceItem] = Field(default_factory=list)
    created_at: str
