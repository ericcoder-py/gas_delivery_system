from decimal import Decimal

import click
from flask import current_app

from .extensions import db
from .models import DEFAULT_SCHEDULE, BusinessSchedule, Product, User


PRODUCT_SEEDS = [
    ("Total 3kg Refill", "Gas Refill", "Total 3kg cooking gas refill.", 850, 40, "Total", "3kg", "Refill"),
    ("Total 6kg Refill", "Gas Refill", "Total 6kg cooking gas refill.", 1450, 35, "Total", "6kg", "Refill"),
    ("Total 13kg Refill", "Gas Refill", "Total 13kg cooking gas refill.", 3100, 30, "Total", "13kg", "Refill"),
    ("K-Gas 6kg Refill", "Gas Refill", "K-Gas 6kg cooking gas refill.", 1400, 30, "K-Gas", "6kg", "Refill"),
    ("K-Gas 13kg Refill", "Gas Refill", "K-Gas 13kg cooking gas refill.", 3000, 25, "K-Gas", "13kg", "Refill"),
    ("Afrigas 13kg Refill", "Gas Refill", "Afrigas 13kg cooking gas refill.", 2950, 24, "Afrigas", "13kg", "Refill"),
    ("ProGas 35kg Refill", "Gas Refill", "ProGas 35kg refill for heavy household use.", 7800, 12, "ProGas", "35kg", "Refill"),
    ("Hashi 50kg Refill", "Gas Refill", "Hashi 50kg commercial gas refill.", 11200, 8, "Hashi", "50kg", "Refill"),
    ("Total 6kg New Cylinder", "New Cylinder", "New Total 6kg cylinder with gas.", 4200, 18, "Total", "6kg", "New Cylinder"),
    ("K-Gas 13kg New Cylinder", "New Cylinder", "New K-Gas 13kg cylinder with gas.", 7600, 14, "K-Gas", "13kg", "New Cylinder"),
    ("Afrigas 35kg New Cylinder", "New Cylinder", "New Afrigas 35kg cylinder with gas.", 16800, 6, "Afrigas", "35kg", "New Cylinder"),
    ("6kg Empty Cylinder Buyback", "Empty Cylinder Purchase", "We buy clean 6kg empty cylinders.", 1200, 999, None, "6kg", None),
    ("13kg Empty Cylinder Buyback", "Empty Cylinder Purchase", "We buy clean 13kg empty cylinders.", 2500, 999, None, "13kg", None),
    ("Double Gas Burner", "Gas Burner", "Two-burner tabletop gas cooker.", 3200, 16, None, None, None),
    ("Single Gas Burner", "Gas Burner", "Compact one-burner tabletop cooker.", 1800, 22, None, None, None),
    ("Family Gas Griller", "Gas Griller", "Outdoor gas griller for family meals.", 12500, 7, None, None, None),
    ("Commercial Gas Griller", "Gas Griller", "Heavy-duty griller for catering and hotels.", 26000, 3, None, None, None),
]


def register_cli(app):
    @app.cli.command("init-db")
    def init_db():
        """Create tables and seed products, admin user, and schedule."""
        db.create_all()
        seed_products()
        seed_schedule()
        seed_admin()
        db.session.commit()
        click.echo("Database initialized and seeded.")

    @app.cli.command("seed")
    def seed():
        """Seed default data without dropping existing tables."""
        seed_products()
        seed_schedule()
        seed_admin()
        db.session.commit()
        click.echo("Seed data loaded.")


def seed_products():
    for name, category, description, price, stock, brand, size, cylinder_type in PRODUCT_SEEDS:
        product = Product.query.filter_by(name=name).first()
        if not product:
            product = Product(name=name)
            db.session.add(product)
        product.category = category
        product.description = description
        product.price = Decimal(price)
        product.stock = stock
        product.brand = brand
        product.cylinder_size = size
        product.cylinder_type = cylinder_type
        product.image = product.image or ""


def seed_schedule():
    for day, opening, closing in DEFAULT_SCHEDULE:
        schedule = BusinessSchedule.query.filter_by(day=day).first()
        if not schedule:
            schedule = BusinessSchedule(day=day)
            db.session.add(schedule)
        schedule.opening_time = opening
        schedule.closing_time = closing


def seed_admin():
    email = current_app.config.get("ADMIN_EMAIL", "admin@gasconnect.local")
    admin = User.query.filter_by(email=email).first()
    if not admin:
        admin = User(
            name="GasConnect Admin",
            email=email,
            phone="+254 700 000 001",
            role="admin",
        )
        admin.set_password(current_app.config.get("ADMIN_PASSWORD", "Admin@12345"))
        db.session.add(admin)
