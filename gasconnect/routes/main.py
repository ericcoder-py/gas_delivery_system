from flask import (
    Blueprint,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required

from ..extensions import db
from ..models import (
    GAS_BRANDS,
    CYLINDER_SIZES,
    ORDER_STATUSES,
    BusinessSchedule,
    Notification,
    Order,
    Product,
)
from ..services import calculate_delivery_fee, estimate_distance_km


bp = Blueprint("main", __name__)


@bp.app_context_processor
def inject_template_globals():
    unread_count = 0
    if current_user.is_authenticated:
        unread_count = Notification.query.filter_by(
            user_id=current_user.id, status="unread"
        ).count()
    return {
        "business_name": current_app.config["BUSINESS_NAME"],
        "business_email": current_app.config["BUSINESS_EMAIL"],
        "business_phone": current_app.config["BUSINESS_PHONE"],
        "business_address": current_app.config["BUSINESS_ADDRESS"],
        "business_lat": current_app.config["BUSINESS_LAT"],
        "business_lng": current_app.config["BUSINESS_LNG"],
        "google_maps_api_key": current_app.config["GOOGLE_MAPS_API_KEY"],
        "gas_brands": GAS_BRANDS,
        "cylinder_sizes": CYLINDER_SIZES,
        "order_statuses": ORDER_STATUSES,
        "unread_notification_count": unread_count,
    }


@bp.route("/")
def home():
    products = Product.query.order_by(Product.category, Product.name).limit(8).all()
    schedule = BusinessSchedule.query.order_by(BusinessSchedule.id).all()
    testimonials = [
        {
            "name": "Amina W.",
            "text": "GasConnect delivered my refill before dinner prep. The tracking updates were clear.",
        },
        {
            "name": "Brian K.",
            "text": "I ordered a new 13kg cylinder and burner together. Pricing was transparent.",
        },
        {
            "name": "Mercy N.",
            "text": "The rider arrival notification helped me plan around work calls.",
        },
    ]
    return render_template(
        "home.html", products=products, schedule=schedule, testimonials=testimonials
    )


@bp.route("/services")
def services():
    categories = [
        {
            "title": "Gas Refill",
            "icon": "bi-fuel-pump",
            "description": "Refill existing cylinders from trusted gas brands.",
        },
        {
            "title": "New Gas Cylinders",
            "icon": "bi-box-seam",
            "description": "Buy new cylinders in 3kg, 6kg, 13kg, 35kg, and 50kg sizes.",
        },
        {
            "title": "Empty Cylinder Purchase",
            "icon": "bi-arrow-repeat",
            "description": "Sell eligible empty cylinders to GasConnect for a fair buyback value.",
        },
        {
            "title": "Gas Burners",
            "icon": "bi-fire",
            "description": "Shop tabletop burners for homes and small businesses.",
        },
        {
            "title": "Gas Grillers",
            "icon": "bi-grid-3x3-gap",
            "description": "Order family and commercial gas grillers with delivery.",
        },
    ]
    return render_template("services.html", categories=categories)


@bp.route("/schedule")
def schedule():
    schedules = BusinessSchedule.query.order_by(BusinessSchedule.id).all()
    return render_template("schedule.html", schedules=schedules)


@bp.route("/track", methods=["GET", "POST"])
def track():
    if request.method == "POST":
        order_number = request.form.get("order_number", "").strip().upper()
        return redirect(url_for("main.track_order", order_number=order_number))
    return render_template("track.html")


@bp.route("/track/<order_number>")
def track_order(order_number):
    order = Order.query.filter_by(order_number=order_number.upper()).first_or_404()
    return render_template("orders/detail.html", order=order, public_tracking=True)


@bp.route("/api/distance", methods=["POST"])
def api_distance():
    payload = request.get_json(silent=True) or {}
    distance = estimate_distance_km(
        town=payload.get("town"),
        latitude=payload.get("latitude"),
        longitude=payload.get("longitude"),
    )
    delivery_fee = calculate_delivery_fee(distance)
    return jsonify(
        {
            "distance": float(distance),
            "delivery_fee": float(delivery_fee),
        }
    )


@bp.route("/api/products")
def api_products():
    products = Product.query.order_by(Product.category, Product.name).all()
    return jsonify(
        [
            {
                "id": product.id,
                "name": product.name,
                "category": product.category,
                "description": product.description,
                "price": float(product.price),
                "stock": product.stock,
                "brand": product.brand,
                "cylinder_size": product.cylinder_size,
                "cylinder_type": product.cylinder_type,
            }
            for product in products
        ]
    )


@bp.route("/api/notifications")
@login_required
def api_notifications():
    notifications = (
        Notification.query.filter_by(user_id=current_user.id, status="unread")
        .order_by(Notification.created_at.desc())
        .limit(5)
        .all()
    )
    return jsonify(
        [
            {
                "id": notification.id,
                "message": notification.message,
                "created_at": notification.created_at.isoformat(),
            }
            for notification in notifications
        ]
    )


@bp.route("/api/notifications/<int:notification_id>/read", methods=["POST"])
@login_required
def mark_notification_read(notification_id):
    notification = Notification.query.filter_by(
        id=notification_id, user_id=current_user.id
    ).first_or_404()
    notification.status = "read"
    db.session.commit()
    return jsonify({"ok": True})
