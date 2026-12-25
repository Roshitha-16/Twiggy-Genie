
from typing import Literal
from pydantic import BaseModel, Field


DietType = Literal[
    "veg", "jain", "eggetarian", "nonveg"
]

CityType = Literal[
    "Bengaluru",
    "Chennai",
    "Delhi",
    "Hyderabad",
    "Mumbai",
    "Pune"
]


class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=72)
    address: str = Field(min_length=1, max_length=500)
    city: CityType
    diet: DietType = "veg"
    allergens: list[str] = Field(default_factory=list)
    budget: float = Field(default=500, gt=0)


class UserLogin(BaseModel):
    email: str
    password: str


class EvalTokenRequest(BaseModel):
    diet: DietType
    allergens: list[str] = Field(default_factory=list)
    city: CityType
    budget: float = Field(gt=0)


class TokenResponse(BaseModel):
    token: str


class CartItemRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=20)


class CartUpdateRequest(BaseModel):
    dish_id: str
    quantity: int = Field(ge=0, le=20)

class PlaceOrderRequest(BaseModel):
    confirmation_id: str
    confirmed: bool = False
    high_value_confirmed: bool = False
