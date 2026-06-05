from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from ..extensions import db
from ..models import (
    ORDER_STATUSES,
    PRODUCT_CATEGORIES,
    CYLINDER_SIZES,
    GAS_BRANDS,
    BusinessSchedule,
    Order,
    Product,
    User,
)
from ..services import record_order_status_change


bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not current_user.is_admin:
            flash("Admin access is required.", "danger")
            return redirect(url_for("main.home"))
        return view(*args, **kwargs)

    return wrapped


@bp.route("")
@admin_required
def dashboard():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    products = Product.query.order_by(Product.stock.asc()).all()
    total_orders = len(orders)
    total_revenue = sum((order.total_price for order in orders), Decimal("0.00"))
    total_customers = User.query.filter_by(role="customer").count()
    pending_deliveries = Order.query.filter(
        Order.status.notin_(["Delivered", "Cancelled"])
    ).count()
    low_stock = [product for product in products if product.is_low_stock]

    monthly_sales = defaultdict(float)
    product_sales = Counter()
    delivery_stats = Counter()
    for order in orders:
        month = order.created_at.strftime("%b %Y")
        monthly_sales[month] += float(order.total_price)
        delivery_stats[order.status] += 1
        for item in order.items:
            product_sales[item.product.name] += item.quantity

    return render_template(
        "admin/dashboard.html",
        total_orders=total_orders,
        total_revenue=total_revenue,
        total_customers=total_customers,
        pending_deliveries=pending_deliveries,
        low_stock=low_stock[:6],
        recent_orders=orders[:8],
        monthly_sales=dict(monthly_sales),
        product_sales=dict(product_sales.most_common(8)),
        delivery_stats=dict(delivery_stats),
    )


@bp.route("/orders")
@admin_required
def orders():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()
    query = Order.query

    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Order.order_number.ilike(pattern),
                Order.full_name.ilike(pattern),
                Order.phone.ilike(pattern),
                Order.email.ilike(pattern),
                Order.town.ilike(pattern),
            )
        )
    if status:
        query = query.filter_by(status=status)

    orders_page = query.order_by(Order.created_at.desc()).paginate(
        page=page, per_page=12, error_out=False
    )
    return render_template(
        "admin/orders.html",
        orders_page=orders_page,
        search=search,
        status=status,
        statuses=ORDER_STATUSES + ["Cancelled"],
    )


@bp.route("/orders/<int:order_id>")
@admin_required
def order_detail(order_id):
    order = db.session.get(Order, order_id) or Order.query.get_or_404(order_id)
    return render_template("admin/order_detail.html", order=order, statuses=ORDER_STATUSES)


@bp.route("/orders/<int:order_id>/status", methods=["POST"])
@admin_required
def update_order_status(order_id):
    order = db.session.get(Order, order_id) or Order.query.get_or_404(order_id)
    new_status = request.form.get("status")
    rider_name = request.form.get("rider_name")
    rider_phone = request.form.get("rider_phone")
    if new_status not in ORDER_STATUSES + ["Cancelled"]:
        flash("Invalid order status.", "danger")
    else:
        record_order_status_change(order, new_status, rider_name, rider_phone)
        db.session.commit()
        flash("Order status updated.", "success")
    return redirect(request.referrer or url_for("admin.orders"))


@bp.route("/orders/<int:order_id>/cancel", methods=["POST"])
@admin_required
def cancel_order(order_id):
    order = db.session.get(Order, order_id) or Order.query.get_or_404(order_id)
    record_order_status_change(order, "Cancelled")
    db.session.commit()
    flash("Order cancelled.", "info")
    return redirect(url_for("admin.orders"))


@bp.route("/products")
@admin_required
def products():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    query = Product.query
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(Product.name.ilike(pattern), Product.description.ilike(pattern))
        )
    if category:
        query = query.filter_by(category=category)
    products_page = query.order_by(Product.category, Product.name).paginate(
        page=page, per_page=12, error_out=False
    )
    return render_template(
        "admin/products.html",
        products_page=products_page,
        categories=PRODUCT_CATEGORIES,
        search=search,
        category=category,
    )


@bp.route("/products/new", methods=["GET", "POST"])
@admin_required
def product_new():
    product = Product()
    if request.method == "POST":
        save_product_from_form(product)
        db.session.add(product)
        db.session.commit()
        flash("Product added.", "success")
        return redirect(url_for("admin.products"))
    return render_template(
        "admin/product_form.html",
        product=product,
        categories=PRODUCT_CATEGORIES,
        brands=GAS_BRANDS,
        sizes=CYLINDER_SIZES,
        title="Add Product",
    )


@bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@admin_required
def product_edit(product_id):
    product = db.session.get(Product, product_id) or Product.query.get_or_404(product_id)
    if request.method == "POST":
        save_product_from_form(product)
        db.session.commit()
        flash("Product updated.", "success")
        return redirect(url_for("admin.products"))
    return render_template(
        "admin/product_form.html",
        product=product,
        categories=PRODUCT_CATEGORIES,
        brands=GAS_BRANDS,
        sizes=CYLINDER_SIZES,
        title="Edit Product",
    )


@bp.route("/products/<int:product_id>/delete", methods=["POST"])
@admin_required
def product_delete(product_id):
    product = db.session.get(Product, product_id) or Product.query.get_or_404(product_id)
    if product.order_items:
        flash("Products with order history cannot be deleted. Set stock to 0 instead.", "warning")
        return redirect(url_for("admin.products"))
    db.session.delete(product)
    db.session.commit()
    flash("Product deleted.", "info")
    return redirect(url_for("admin.products"))


@bp.route("/customers")
@admin_required
def customers():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "").strip()
    query = User.query.filter_by(role="customer")
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(User.name.ilike(pattern), User.email.ilike(pattern), User.phone.ilike(pattern))
        )
    customers_page = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=12, error_out=False
    )
    recent_orders = {
        customer.id: customer.orders.order_by(Order.created_at.desc()).limit(3).all()
        for customer in customers_page.items
    }
    return render_template(
        "admin/customers.html",
        customers_page=customers_page,
        search=search,
        recent_orders=recent_orders,
    )


@bp.route("/inventory")
@admin_required
def inventory():
    products = Product.query.order_by(Product.category, Product.stock.asc()).all()
    return render_template("admin/inventory.html", products=products)


@bp.route("/analytics")
@admin_required
def analytics():
    return dashboard()


@bp.route("/schedule", methods=["GET", "POST"])
@admin_required
def schedule():
    schedules = BusinessSchedule.query.order_by(BusinessSchedule.id).all()
    if request.method == "POST":
        for item in schedules:
            opening = request.form.get(f"opening_time_{item.id}")
            closing = request.form.get(f"closing_time_{item.id}")
            if opening and closing:
                item.opening_time = datetime.strptime(opening, "%H:%M").time()
                item.closing_time = datetime.strptime(closing, "%H:%M").time()
        db.session.commit()
        flash("Business schedule updated.", "success")
        return redirect(url_for("admin.schedule"))
    return render_template("admin/schedule.html", schedules=schedules)


def save_product_from_form(product):
    product.name = request.form.get("name", "").strip()
    product.category = request.form.get("category", "").strip()
    product.description = request.form.get("description", "").strip()
    product.price = Decimal(request.form.get("price") or "0")
    product.stock = int(request.form.get("stock") or 0)
    product.image = request.form.get("image", "").strip()
    product.brand = request.form.get("brand") or None
    product.cylinder_size = request.form.get("cylinder_size") or None
    product.cylinder_type = request.form.get("cylinder_type") or None
