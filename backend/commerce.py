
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
    query=""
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

    budget = (
        min(max_price, user.budget)
        if max_price is not None
        else user.budget
    )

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

        results.append({
            **dish,
            "estimated_delivery_minutes": eta
        })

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
    query=""
):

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
            query=query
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
    user: User = Depends(get_current_user)
):

    results = search_restaurants(
        user=user,
        cuisine=cuisine,
        min_rating=min_rating,
        max_price=max_price,
        min_spice=min_spice,
        max_eta=max_eta,
        query=query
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
    user: User = Depends(get_current_user)
):

    menu = get_menu(
        user=user,
        restaurant_id=restaurant_id,
        max_price=max_price,
        min_spice=min_spice,
        max_eta=max_eta,
        query=query
    )

    return {
        "restaurant_id": restaurant_id,
        "count": len(menu),
        "dishes": menu
    }
