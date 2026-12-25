
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    JSON,
    DateTime,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.sql import func
from backend.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    address = Column(String(500), default="")
    city = Column(String(100), nullable=False)
    diet = Column(String(20), default="veg")
    allergens = Column(JSON, default=list)
    budget = Column(Float, default=500)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class CartItem(Base):
    __tablename__ = "cart_items"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "dish_id",
            name="unique_user_dish"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    dish_id = Column(String(20), nullable=False)
    restaurant_id = Column(String(20), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

from sqlalchemy import Boolean


class OrderPreview(Base):
    __tablename__ = "order_previews"

    id = Column(String(64), primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    items = Column(JSON, nullable=False)
    total = Column(Float, nullable=False)

    expires_at = Column(DateTime, nullable=False)

    used = Column(Boolean, default=False, nullable=False)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )


class Order(Base):
    __tablename__ = "orders"

    id = Column(String(64), primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    confirmation_id = Column(
        String(64),
        ForeignKey("order_previews.id"),
        unique=True,
        nullable=False
    )

    items = Column(JSON, nullable=False)
    total = Column(Float, nullable=False)
    address = Column(String(500), nullable=False)

    status = Column(
        String(30),
        default="PLACED",
        nullable=False
    )

    estimated_delivery_minutes = Column(Integer)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )

    cancelled_at = Column(DateTime, nullable=True)
