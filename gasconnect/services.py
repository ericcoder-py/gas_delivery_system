import math
import secrets
import smtplib
from decimal import Decimal, ROUND_HALF_UP
from email.message import EmailMessage

from flask import current_app

from .extensions import db
from .models import Notification, Order, OrderItem, Product


TOWN_DISTANCE_KM = {
    "nairobi": 5,
    "westlands": 8,
    "parklands": 7,
    "kilimani": 6,
    "lavington": 9,
    "karen": 18,
    "ruaka": 14,
    "kiambu": 18,
    "thika": 45,
    "kitengela": 32,
    "ongata rongai": 21,
    "kiserian": 31,
    "mombasa": 486,
    "kisumu": 344,
    "nakuru": 160,
    "eldoret": 312,
}


def money(value):
    return Decimal(value or 0).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def haversine_km(origin_lat, origin_lng, destination_lat, destination_lng):
    radius_km = 6371.0
    lat1 = math.radians(float(origin_lat))
    lng1 = math.radians(float(origin_lng))
    lat2 = math.radians(float(destination_lat))
    lng2 = math.radians(float(destination_lng))

    delta_lat = lat2 - lat1
    delta_lng = lng2 - lng1
    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lng / 2) ** 2
    )
    return round(radius_km * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def estimate_distance_km(town="", latitude=None, longitude=None):
    if latitude and longitude:
        return Decimal(
            str(
                haversine_km(
                    current_app.config["BUSINESS_LAT"],
                    current_app.config["BUSINESS_LNG"],
                    latitude,
                    longitude,
                )
            )
        )

    normalized_town = (town or "").strip().lower()
    if normalized_town in TOWN_DISTANCE_KM:
        return Decimal(str(TOWN_DISTANCE_KM[normalized_town]))
    return Decimal("12.00")


def calculate_delivery_fee(distance_km):
    distance = Decimal(distance_km or 0)
    base = money(current_app.config["DELIVERY_BASE_FEE"])
    per_km = money(current_app.config["DELIVERY_PER_KM"])
    minimum = money(current_app.config["DELIVERY_MIN_FEE"])
    return max(minimum, money(base + (distance * per_km)))


def calculate_line_price(product, quantity):
    quantity = int(quantity or 1)
    if product.category == "Empty Cylinder Purchase":
        return money(Decimal(product.price) * quantity * Decimal("-1"))
    return money(Decimal(product.price) * quantity)


def calculate_order_totals(product, quantity, distance_km):
    product_subtotal = calculate_line_price(product, quantity)
    delivery_fee = calculate_delivery_fee(distance_km)
    total = money(product_subtotal + delivery_fee)
    return product_subtotal, delivery_fee, total


def generate_order_number():
    while True:
        order_number = f"GC-{secrets.randbelow(900000) + 100000}"
        if not Order.query.filter_by(order_number=order_number).first():
            return order_number


def create_notification(user_id, message):
    notification = Notification(user_id=user_id, message=message)
    db.session.add(notification)
    return notification


def send_email(to_email, subject, body):
    if not current_app.config["SMTP_HOST"]:
        current_app.logger.info("Email skipped: %s | %s", to_email, subject)
        return False

    message = EmailMessage()
    message["From"] = current_app.config["MAIL_FROM"]
    message["To"] = to_email
    message["Subject"] = subject
    message.set_content(body)

    with smtplib.SMTP(
        current_app.config["SMTP_HOST"], current_app.config["SMTP_PORT"]
    ) as smtp:
        if current_app.config["SMTP_USE_TLS"]:
            smtp.starttls()
        if current_app.config["SMTP_USERNAME"]:
            smtp.login(
                current_app.config["SMTP_USERNAME"],
                current_app.config["SMTP_PASSWORD"],
            )
        smtp.send_message(message)
    return True


def record_order_status_change(order, new_status, rider_name=None, rider_phone=None):
    order.status = new_status
    if rider_name is not None:
        order.rider_name = rider_name
    if rider_phone is not None:
        order.rider_phone = rider_phone

    messages = {
        "Order Confirmed": f"Your order {order.order_number} has been confirmed.",
        "Rider Assigned": f"A rider has been assigned to order {order.order_number}.",
        "On the Way": f"Your GasConnect rider is on the way for order {order.order_number}.",
        "Arrived": f"Your rider has arrived for order {order.order_number}.",
        "Delivered": f"Order {order.order_number} has been delivered.",
    }
    message = messages.get(new_status, f"Order {order.order_number} status: {new_status}.")
    create_notification(order.user_id, message)
    send_email(order.email, f"GasConnect order {order.order_number}", message)


def create_order_from_form(user, form):
    product = db.session.get(Product, int(form["product_id"]))
    quantity = int(form.get("quantity", 1))
    latitude = form.get("latitude") or None
    longitude = form.get("longitude") or None
    distance = estimate_distance_km(form.get("town"), latitude, longitude)
    product_subtotal, delivery_fee, total = calculate_order_totals(
        product, quantity, distance
    )

    order = Order(
        order_number=generate_order_number(),
        user_id=user.id,
        full_name=form.get("full_name", user.name),
        phone=form.get("phone", user.phone),
        email=form.get("email", user.email),
        delivery_address=form["delivery_address"],
        county=form["county"],
        town=form["town"],
        street=form.get("street"),
        landmark=form.get("landmark"),
        latitude=latitude,
        longitude=longitude,
        distance=distance,
        delivery_fee=delivery_fee,
        product_subtotal=product_subtotal,
        total_price=total,
        notes=form.get("notes"),
    )
    item_price = money(product.price)
    if product.category == "Empty Cylinder Purchase":
        item_price = item_price * Decimal("-1")
    order.items.append(OrderItem(product_id=product.id, quantity=quantity, price=item_price))

    if product.category != "Empty Cylinder Purchase":
        product.stock = max(0, product.stock - quantity)

    db.session.add(order)
    create_notification(
        user.id,
        f"Order {order.order_number} received. We will confirm it shortly.",
    )
    send_email(
        order.email,
        f"GasConnect order {order.order_number} received",
        f"Your GasConnect order {order.order_number} was received. Total: KES {total}.",
    )
    return order
