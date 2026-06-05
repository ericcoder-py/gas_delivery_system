from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..models import Order, Product
from ..services import create_order_from_form


bp = Blueprint("orders", __name__, url_prefix="/orders")


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new_order():
    products = Product.query.order_by(Product.category, Product.name).all()

    if request.method == "POST":
        product = db.session.get(Product, int(request.form.get("product_id", 0)))
        quantity = int(request.form.get("quantity", 1))
        required_fields = [
            "full_name",
            "phone",
            "email",
            "delivery_address",
            "county",
            "town",
        ]

        if not product:
            flash("Choose a valid product.", "danger")
        elif any(not request.form.get(field) for field in required_fields):
            flash("Customer and location details are required.", "danger")
        elif quantity < 1:
            flash("Quantity must be at least 1.", "danger")
        elif product.category != "Empty Cylinder Purchase" and product.stock < quantity:
            flash("Selected quantity is above current stock.", "danger")
        else:
            order = create_order_from_form(current_user, request.form)
            db.session.commit()
            flash("Order placed successfully.", "success")
            return redirect(url_for("orders.detail", order_number=order.order_number))

    return render_template("orders/new.html", products=products)


@bp.route("")
@login_required
def account_orders():
    page = request.args.get("page", 1, type=int)
    orders_page = current_user.orders.order_by(Order.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    return render_template("account/orders.html", orders_page=orders_page)


@bp.route("/<order_number>")
@login_required
def detail(order_number):
    order = Order.query.filter_by(order_number=order_number.upper()).first_or_404()
    if order.user_id != current_user.id and not current_user.is_admin:
        flash("You do not have permission to view that order.", "danger")
        return redirect(url_for("orders.account_orders"))
    return render_template("orders/detail.html", order=order)


@bp.route("/<order_number>/reorder", methods=["POST"])
@login_required
def reorder(order_number):
    source = Order.query.filter_by(
        order_number=order_number.upper(), user_id=current_user.id
    ).first_or_404()
    item = source.items[0]
    form = {
        "product_id": str(item.product_id),
        "quantity": str(item.quantity),
        "full_name": current_user.name,
        "phone": current_user.phone,
        "email": current_user.email,
        "delivery_address": source.delivery_address,
        "county": source.county,
        "town": source.town,
        "street": source.street or "",
        "landmark": source.landmark or "",
        "latitude": source.latitude,
        "longitude": source.longitude,
        "notes": f"Reorder from {source.order_number}",
    }
    if item.product.category != "Empty Cylinder Purchase" and item.product.stock < item.quantity:
        flash("This item is currently out of stock for reorder.", "danger")
        return redirect(url_for("orders.account_orders"))

    order = create_order_from_form(current_user, form)
    db.session.commit()
    flash(f"Reorder created as {order.order_number}.", "success")
    return redirect(url_for("orders.detail", order_number=order.order_number))
