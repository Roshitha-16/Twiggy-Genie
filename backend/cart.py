
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import User, CartItem
from backend.auth import get_current_user
from backend.schemas import CartItemRequest, CartUpdateRequest
from backend.commerce import (
    DISH_MAP,
    RESTAURANT_MAP,
    diet_allowed,
    allergens_allowed,
    estimate_delivery
)

router = APIRouter(prefix="/api/cart", tags=["Cart"])


def validate_dish(user, dish_id):

    dish = DISH_MAP.get(dish_id)

    if not dish:
        raise HTTPException(404, "Dish not found")

    restaurant = RESTAURANT_MAP[dish["restaurant_id"]]

    if restaurant["city"] != user.city:
        raise HTTPException(400, "Restaurant outside your city")

    if not restaurant["is_open"]:
        raise HTTPException(400, "Restaurant is closed")

    if not diet_allowed(dish, user.diet):
        raise HTTPException(400, "Dietary restriction violation")

    if not allergens_allowed(dish, user.allergens or []):
        raise HTTPException(400, "Allergen restriction violation")

    return dish


def view_cart(user, db):

    cart_items = db.query(CartItem).filter(
        CartItem.user_id == user.id
    ).all()

    items = []
    subtotal = 0
    eta = 0

    for item in cart_items:

        dish = DISH_MAP[item.dish_id]
        restaurant = RESTAURANT_MAP[item.restaurant_id]

        amount = dish["price"] * item.quantity

        subtotal += amount

        eta = max(
            eta,
            estimate_delivery(restaurant, dish)
        )

        items.append({
            "dish_id": item.dish_id,
            "name": dish["name"],
            "restaurant_id": item.restaurant_id,
            "restaurant_name": restaurant["name"],
            "quantity": item.quantity,
            "unit_price": dish["price"],
            "amount": amount
        })

    return {
        "items": items,
        "item_count": sum(i["quantity"] for i in items),
        "subtotal": round(subtotal, 2),
        "total": round(subtotal, 2),
        "budget": user.budget,
        "within_budget": subtotal <= user.budget,
        "estimated_delivery_minutes": eta
    }


def add_to_cart(user, db, dish_id, quantity=1):

    if not 1 <= quantity <= 20:
        raise HTTPException(400, "Invalid quantity")

    dish = validate_dish(user, dish_id)

    existing = db.query(CartItem).filter(
        CartItem.user_id == user.id,
        CartItem.dish_id == dish_id
    ).first()

    if existing:

        if existing.quantity + quantity > 20:
            raise HTTPException(400, "Maximum quantity is 20")

        existing.quantity += quantity

    else:

        item = CartItem(
            user_id=user.id,
            dish_id=dish_id,
            restaurant_id=dish["restaurant_id"],
            quantity=quantity
        )

        db.add(item)

    db.commit()

    return view_cart(user, db)


@router.get("")
def get_cart(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return view_cart(user, db)


@router.post("/add")
def add_item(
    data: CartItemRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return add_to_cart(
        user,
        db,
        data.dish_id,
        data.quantity
    )


@router.put("/update")
def update_item(
    data: CartUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    item = db.query(CartItem).filter(
        CartItem.user_id == user.id,
        CartItem.dish_id == data.dish_id
    ).first()

    if not item:
        raise HTTPException(404, "Cart item not found")

    if data.quantity == 0:
        db.delete(item)

    else:
        validate_dish(user, data.dish_id)
        item.quantity = data.quantity

    db.commit()

    return view_cart(user, db)


@router.delete("/clear")
def clear_cart(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    db.query(CartItem).filter(
        CartItem.user_id == user.id
    ).delete()

    db.commit()

    return view_cart(user, db)
