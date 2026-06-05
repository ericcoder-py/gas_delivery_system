from datetime import datetime, time, timezone
from decimal import Decimal

from flask_login import UserMixin
from sqlalchemy import Numeric
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db, login_manager


ORDER_STATUSES = [
    "Order Received",
    "Order Confirmed",
    "Preparing Order",
    "Rider Assigned",
    "On the Way",
    "Arrived",
    "Delivered",
]

PRODUCT_CATEGORIES = [
    "Gas Refill",
    "New Cylinder",
    "Empty Cylinder Purchase",
    "Gas Burner",
    "Gas Griller",
]

CYLINDER_SIZES = ["3kg", "6kg", "13kg", "35kg", "50kg"]
GAS_BRANDS = ["Total", "K-Gas", "Hashi", "Afrigas", "ProGas", "Other"]


class TimestampMixin:
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class User(UserMixin, TimestampMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True, index=True)
    phone = db.Column(db.String(40), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="customer", nullable=False, index=True)
    delivery_address = db.Column(db.Text)
    county = db.Column(db.String(100))
    town = db.Column(db.String(100))
    street = db.Column(db.String(160))
    landmark = db.Column(db.String(160))

    orders = db.relationship("Order", back_populates="user", lazy="dynamic")
    notifications = db.relationship("Notification", back_populates="user", lazy="dynamic")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == "admin"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class Product(TimestampMixin, db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(80), nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(Numeric(12, 2), nullable=False, default=0)
    stock = db.Column(db.Integer, nullable=False, default=0)
    image = db.Column(db.String(500))
    brand = db.Column(db.String(80), index=True)
    cylinder_size = db.Column(db.String(20), index=True)
    cylinder_type = db.Column(db.String(40), index=True)

    order_items = db.relationship("OrderItem", back_populates="product")

    @property
    def price_decimal(self):
        return Decimal(self.price or 0)

    @property
    def is_low_stock(self):
        return self.stock <= 5


class Order(TimestampMixin, db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(30), nullable=False, unique=True, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(40), nullable=False)
    email = db.Column(db.String(255), nullable=False)
    delivery_address = db.Column(db.Text, nullable=False)
    county = db.Column(db.String(100), nullable=False)
    town = db.Column(db.String(100), nullable=False)
    street = db.Column(db.String(160))
    landmark = db.Column(db.String(160))
    latitude = db.Column(Numeric(10, 7))
    longitude = db.Column(Numeric(10, 7))
    distance = db.Column(Numeric(8, 2), nullable=False, default=0)
    delivery_fee = db.Column(Numeric(12, 2), nullable=False, default=0)
    product_subtotal = db.Column(Numeric(12, 2), nullable=False, default=0)
    total_price = db.Column(Numeric(12, 2), nullable=False, default=0)
    status = db.Column(db.String(40), nullable=False, default="Order Received", index=True)
    rider_name = db.Column(db.String(120))
    rider_phone = db.Column(db.String(40))
    notes = db.Column(db.Text)

    user = db.relationship("User", back_populates="orders")
    items = db.relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="joined",
    )

    @property
    def status_index(self):
        try:
            return ORDER_STATUSES.index(self.status)
        except ValueError:
            return 0

    @property
    def progress_percent(self):
        if len(ORDER_STATUSES) <= 1:
            return 0
        return int((self.status_index / (len(ORDER_STATUSES) - 1)) * 100)

    @property
    def is_completed(self):
        return self.status == "Delivered"


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False, index=True)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    price = db.Column(Numeric(12, 2), nullable=False)

    order = db.relationship("Order", back_populates="items")
    product = db.relationship("Product", back_populates="order_items")

    @property
    def line_total(self):
        return Decimal(self.price or 0) * self.quantity


class Notification(TimestampMixin, db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="unread", index=True)

    user = db.relationship("User", back_populates="notifications")


class BusinessSchedule(TimestampMixin, db.Model):
    __tablename__ = "business_schedule"

    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.String(20), nullable=False, unique=True)
    opening_time = db.Column(db.Time, nullable=False)
    closing_time = db.Column(db.Time, nullable=False)

    @property
    def hours_label(self):
        return f"{self.opening_time.strftime('%I:%M %p')} - {self.closing_time.strftime('%I:%M %p')}"


DEFAULT_SCHEDULE = [
    ("Monday", time(8, 0), time(20, 0)),
    ("Tuesday", time(8, 0), time(20, 0)),
    ("Wednesday", time(8, 0), time(20, 0)),
    ("Thursday", time(8, 0), time(20, 0)),
    ("Friday", time(8, 0), time(20, 0)),
    ("Saturday", time(8, 0), time(18, 0)),
    ("Sunday", time(9, 0), time(16, 0)),
]
