import pytest

from gasconnect import create_app
from gasconnect.cli import seed_admin, seed_products, seed_schedule
from gasconnect.config import Config
from gasconnect.extensions import db
from gasconnect.models import Notification, Order, Product


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        seed_products()
        seed_schedule()
        seed_admin()
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def register_and_login(client):
    response = client.post(
        "/register",
        data={
            "name": "Jane Customer",
            "phone": "+254700111222",
            "email": "jane@example.com",
            "password": "Password123!",
            "confirm_password": "Password123!",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"GasConnect" in response.data


def test_customer_can_place_order(client, app):
    register_and_login(client)
    with app.app_context():
        product = Product.query.filter_by(category="Gas Refill").first()

    response = client.post(
        "/orders/new",
        data={
            "product_id": product.id,
            "quantity": "1",
            "full_name": "Jane Customer",
            "phone": "+254700111222",
            "email": "jane@example.com",
            "delivery_address": "House 12",
            "county": "Nairobi",
            "town": "Nairobi",
            "street": "Moi Avenue",
            "landmark": "Near town",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    with app.app_context():
        order = Order.query.one()
        assert order.order_number.startswith("GC-")
        assert order.status == "Order Received"
        assert Notification.query.count() == 1


def test_admin_dashboard_requires_login(client):
    response = client.get("/admin", follow_redirects=True)
    assert response.status_code == 200
    assert b"Login" in response.data


def test_admin_can_load_dashboard(client):
    response = client.post(
        "/login",
        data={"email": "admin@gasconnect.local", "password": "Admin@12345"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Overview" in response.data

    response = client.get("/admin/products")
    assert response.status_code == 200
    assert b"Manage Products" in response.data
