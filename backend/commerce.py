
import re
from math import radians, sin, cos, sqrt, asin

from fastapi import APIRouter, Depends, HTTPException, Query

from backend.dataset import restaurants, dishes
from backend.auth import get_current_user
from backend.models import User

router = APIRouter(prefix="/api", tags=["Commerce"])

CITY_COORDINATES = {
    "Bengaluru": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Delhi": (28.6139, 77.2090),
    "Hyderabad": (17.3850, 78.4867),
    "Mumbai": (19.0760, 72.8777),
    "Pune": (18.5204, 73.8567)
}

RESTAURANT_MAP = {
    restaurant["id"]: restaurant
    for restaurant in restaurants
}

DISH_MAP = {
    dish["id"]: dish
    for dish in dishes
}


def normalize_allergen(value):
    value = value.strip().lower()

    aliases = {
        "peanuts": "peanut",
        "eggs": "egg",
        "nuts": "nut",
        "soybeans": "soy",
        "dairy": "milk"
    }

    return aliases.get(value, value)


def diet_allowed(dish, diet):

    veg_type = dish["veg_type"].lower()

    if diet == "jain":
        return (
            veg_type == "veg"
            and dish["jain_friendly"] is True
        )

    if diet == "veg":
        return veg_type == "veg"

    if diet == "eggetarian":
        return veg_type in {
            "veg", "egg", "eggetarian"
        }

    if diet == "nonveg":
        return True

    return False


def allergens_allowed(dish, user_allergens):

    if not isinstance(dish.get("allergens"), list):
        return False

    dish_allergens = {
        normalize_allergen(a)
        for a in dish["allergens"]
    }

    restricted = {
        normalize_allergen(a)
        for a in user_allergens
    }

    return not bool(dish_allergens & restricted)


def normalized_search_text(value, user):
    """Drop only redundant qualifiers that the authenticated profile enforces.

    A dietary/allergen qualifier not enforced by the profile is left intact.
    It must not be silently broadened into an unrestricted food search.
    """
    value = (value or "").strip()
    patterns = []
    if user.diet == "jain":
        patterns.append(r"\bjain(?:[- ]friendly)?\b")
    if user.diet in {"veg", "jain"}:
        patterns.append(r"\b(?:vegetarian|veg)\b")
    if "gluten" in {normalize_allergen(a) for a in (user.allergens or [])}:
        patterns.append(r"\bgluten[- ]free\b")
    for pattern in patterns:
        value = re.sub(pattern, " ", value, flags=re.I)
    value = " ".join(value.strip(" ,;:-").split())
    # "food" and "options" are generic fillers, not actual dish names.
    if re.fullmatch(r"(?:(?:and|food|foods|dish|dishes|meal|meals|options|friendly|only|please)[ ,;:-]*)+", value, re.I):
        return ""
    value = re.sub(r"^(?:and\s+|food\s+|options\s+)+", "", value, flags=re.I)
    value = re.sub(r"(?:\s+and|\s+food|\s+options|\s+only)+$", "", value, flags=re.I)
    return value.strip(" ,;:-")


def quantity_price_cap(user, max_price, quantity, max_total):
    """max_price is per unit; max_total covers all requested units."""
    if isinstance(quantity, bool) or not isinstance(quantity, int) or not 1 <= quantity <= 20:
        raise HTTPException(400, "Quantity must be an integer from 1 to 20")
    if max_total is not None and max_total <= 0:
        raise HTTPException(400, "max_total must be positive")
    if max_price is not None and max_price <= 0:
        raise HTTPException(400, "max_price must be positive")
    total_budget = min(user.budget, max_total) if max_total is not None else user.budget
    cap = total_budget / quantity
    return min(cap, max_price) if max_price is not None else cap


def distance_km(lat1, lon1, lat2, lon2):

    lat1, lon1, lat2, lon2 = map(
        radians, [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2)
        * sin(dlon / 2) ** 2
    )

    return 6371 * 2 * asin(sqrt(min(1, a)))


def estimate_delivery(restaurant, dish):

    lat, lng = CITY_COORDINATES[
        restaurant["city"]
    ]

    distance = distance_km(
        lat,
        lng,
        restaurant["lat"],
        restaurant["lng"]
    )

    travel_minutes = distance * 3

    return round(
        dish["prep_minutes"]
        + travel_minutes
        + 5
    )


def get_menu(
    user,
    restaurant_id,
    max_price=None,
    min_spice=0,
    max_eta=None,
    query="",
    quantity=1,
    max_total=None
):

    restaurant = RESTAURANT_MAP.get(
        restaurant_id
    )

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    if restaurant["city"] != user.city:
        raise HTTPException(
            status_code=403,
            detail="Restaurant outside your city"
        )

    if not restaurant["is_open"]:
        return []

    budget = quantity_price_cap(user, max_price, quantity, max_total)
    query = normalized_search_text(query, user)

    results = []

    for dish in dishes:

        if dish["restaurant_id"] != restaurant_id:
            continue

        if not diet_allowed(dish, user.diet):
            continue

        if not allergens_allowed(
            dish, user.allergens or []
        ):
            continue

        if dish["price"] > budget:
            continue

        if dish["spice_level"] < min_spice:
            continue

        if query and query.lower() not in dish["name"].lower():
            continue

        eta = estimate_delivery(
            restaurant, dish
        )

        if max_eta is not None and eta > max_eta:
            continue

        entry = {**dish, "estimated_delivery_minutes": eta}
        if quantity > 1:
            entry["requested_quantity"] = quantity
            entry["estimated_item_total"] = round(dish["price"] * quantity, 2)
        results.append(entry)

    return sorted(
        results,
        key=lambda d: (-d["rating"], d["price"])
    )


def search_restaurants(
    user,
    cuisine="",
    min_rating=0,
    max_price=None,
    min_spice=0,
    max_eta=None,
    query="",
    quantity=1,
    max_total=None
):

    # Validate once even if no restaurant matches.
    quantity_price_cap(user, max_price, quantity, max_total)
    cuisine = normalized_search_text(cuisine, user)
    results = []
    for restaurant in restaurants:

        if restaurant["city"] != user.city:
            continue

        if not restaurant["is_open"]:
            continue

        if restaurant["rating"] < min_rating:
            continue

        if cuisine and cuisine.lower() not in restaurant["cuisine"].lower():
            continue

        menu = get_menu(
            user=user,
            restaurant_id=restaurant["id"],
            max_price=max_price,
            min_spice=min_spice,
            max_eta=max_eta,
            query=query,
            quantity=quantity,
            max_total=max_total
        )

        if not menu:
            continue

        results.append({
            "id": restaurant["id"],
            "name": restaurant["name"],
            "city": restaurant["city"],
            "cuisine": restaurant["cuisine"],
            "rating": restaurant["rating"],
            "is_open": restaurant["is_open"],
            "price_band": restaurant["price_band"],
            "matching_dishes": len(menu),
            "minimum_price": min(
                d["price"] for d in menu
            ),
            "estimated_delivery_minutes": min(
                d["estimated_delivery_minutes"]
                for d in menu
            ),
            "recommended_dishes": menu[:3]
        })

    return sorted(
        results,
        key=lambda r: (
            -r["rating"],
            r["estimated_delivery_minutes"]
        )
    )


@router.get("/restaurants")
def restaurant_search_api(
    cuisine: str = "",
    min_rating: float = Query(0, ge=0, le=5),
    max_price: float | None = Query(None, gt=0),
    min_spice: int = Query(0, ge=0, le=5),
    max_eta: int | None = Query(None, gt=0),
    query: str = "",
    quantity: int = Query(1, ge=1, le=20),
    max_total: float | None = Query(None, gt=0),
    user: User = Depends(get_current_user)
):

    results = search_restaurants(
        user=user,
        cuisine=cuisine,
        min_rating=min_rating,
        max_price=max_price,
        min_spice=min_spice,
        max_eta=max_eta,
        query=query,
        quantity=quantity,
        max_total=max_total
    )

    return {
        "count": len(results),
        "restaurants": results
    }


@router.get("/restaurants/{restaurant_id}/menu")
def restaurant_menu_api(
    restaurant_id: str,
    max_price: float | None = Query(None, gt=0),
    min_spice: int = Query(0, ge=0, le=5),
    max_eta: int | None = Query(None, gt=0),
    query: str = "",
    quantity: int = Query(1, ge=1, le=20),
    max_total: float | None = Query(None, gt=0),
    user: User = Depends(get_current_user)
):

    menu = get_menu(
        user=user,
        restaurant_id=restaurant_id,
        max_price=max_price,
        min_spice=min_spice,
        max_eta=max_eta,
        query=query,
        quantity=quantity,
        max_total=max_total
    )

    return {
        "restaurant_id": restaurant_id,
        "count": len(menu),
        "dishes": menu
    }
