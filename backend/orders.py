
import secrets

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.database import get_db
from backend.models import User, CartItem, Order, OrderPreview
from backend.auth import get_current_user
from backend.schemas import PlaceOrderRequest
from backend.cart import view_cart, validate_dish


router = APIRouter(prefix="/api/orders", tags=["Orders"])


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def validate_cart(user, db):

    cart = view_cart(user, db)

    if not cart["items"]:
        raise HTTPException(400, "Cart is empty")

    for item in cart["items"]:
        validate_dish(user, item["dish_id"])

    if not cart["within_budget"]:
        raise HTTPException(400, "Cart exceeds user budget")

    return cart


def preview_order(user, db):

    cart = validate_cart(user, db)

    confirmation_id = secrets.token_urlsafe(24)

    expires_at = utc_now() + timedelta(minutes=10)

    preview = OrderPreview(
        id=confirmation_id,
        user_id=user.id,
        items=cart["items"],
        total=cart["total"],
        expires_at=expires_at,
        used=False
    )

    db.add(preview)
    db.commit()

    return {
        "confirmation_id": confirmation_id,
        "items": cart["items"],
        "total": cart["total"],
        "address": user.address,
        "estimated_delivery_minutes":
            cart["estimated_delivery_minutes"],
        "expires_at": expires_at.isoformat() + "Z",
        "requires_confirmation": True,
        "requires_extra_confirmation": cart["total"] > 2000,
        "message": "Please confirm before placing the order"
    }


def place_order(
    user,
    db,
    confirmation_id,
    confirmed=False,
    high_value_confirmed=False
):

    if not confirmed:
        raise HTTPException(400, "User confirmation required")

    preview = db.query(OrderPreview).filter(
        OrderPreview.id == confirmation_id,
        OrderPreview.user_id == user.id
    ).first()

    if not preview:
        raise HTTPException(404, "Invalid confirmation ID")

    if preview.used:
        raise HTTPException(400, "Confirmation already used")

    if preview.expires_at <= utc_now():
        raise HTTPException(400, "Confirmation expired")

    cart = validate_cart(user, db)

    current_items = sorted(
        cart["items"],
        key=lambda item: item["dish_id"]
    )

    preview_items = sorted(
        preview.items,
        key=lambda item: item["dish_id"]
    )

    if (
        current_items != preview_items
        or cart["total"] != preview.total
    ):
        raise HTTPException(
            400,
            "Cart changed. Preview the order again."
        )

    if cart["total"] > 2000 and not high_value_confirmed:
        raise HTTPException(
            400,
            "Additional confirmation required for orders above 2000"
        )

    order = Order(
        id="TG-" + secrets.token_hex(6).upper(),
        user_id=user.id,
        confirmation_id=confirmation_id,
        items=cart["items"],
        total=cart["total"],
        address=user.address,
        status="PLACED",
        estimated_delivery_minutes=
            cart["estimated_delivery_minutes"],
        created_at=utc_now()
    )

    preview.used = True

    db.add(order)

    db.query(CartItem).filter(
        CartItem.user_id == user.id
    ).delete()

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "Order confirmation already processed"
        )

    db.refresh(order)

    return {
        "order_id": order.id,
        "status": order.status,
        "items": order.items,
        "total": order.total,
        "estimated_delivery_minutes":
            order.estimated_delivery_minutes,
        "message": "Order placed successfully"
    }


def update_order_status(order):

    if order.status in ["CANCELLED", "DELIVERED"]:
        return

    elapsed = (
        utc_now() - order.created_at
    ).total_seconds()

    if elapsed >= 120:
        order.status = "DELIVERED"

    elif elapsed >= 60:
        order.status = "OUT_FOR_DELIVERY"

    elif elapsed >= 30:
        order.status = "PREPARING"

    elif elapsed >= 10:
        order.status = "ACCEPTED"

    else:
        order.status = "PLACED"


def track_order(user, db, order_id):

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()

    if not order:
        raise HTTPException(404, "Order not found")

    update_order_status(order)

    db.commit()

    return {
        "order_id": order.id,
        "status": order.status,
        "items": order.items,
        "total": order.total,
        "address": order.address,
        "estimated_delivery_minutes":
            order.estimated_delivery_minutes,
        "created_at": order.created_at.isoformat() + "Z"
    }


def cancel_order(user, db, order_id):

    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id
    ).first()

    if not order:
        raise HTTPException(404, "Order not found")

    update_order_status(order)

    if order.status == "CANCELLED":
        return {
            "order_id": order.id,
            "status": "CANCELLED",
            "message": "Order already cancelled"
        }

    if order.status not in ["PLACED", "ACCEPTED"]:
        db.commit()
        raise HTTPException(
            400,
            "Order cannot be cancelled at this stage"
        )

    order.status = "CANCELLED"
    order.cancelled_at = utc_now()

    db.commit()

    return {
        "order_id": order.id,
        "status": "CANCELLED",
        "message": "Order cancelled successfully"
    }


@router.post("/preview")
def preview_api(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return preview_order(user, db)


@router.post("/place")
def place_api(
    data: PlaceOrderRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return place_order(
        user,
        db,
        data.confirmation_id,
        data.confirmed,
        data.high_value_confirmed
    )


@router.get("/{order_id}")
def track_api(
    order_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return track_order(user, db, order_id)


@router.post("/{order_id}/cancel")
def cancel_api(
    order_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return cancel_order(user, db, order_id)
