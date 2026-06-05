import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-change-this-secret")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", f"sqlite:///{BASE_DIR / 'gasconnect_dev.db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    BUSINESS_NAME = os.getenv("BUSINESS_NAME", "GasConnect")
    BUSINESS_EMAIL = os.getenv("BUSINESS_EMAIL", "support@gasconnect.local")
    BUSINESS_PHONE = os.getenv("BUSINESS_PHONE", "+254 700 000 000")
    BUSINESS_ADDRESS = os.getenv("BUSINESS_ADDRESS", "Nairobi CBD, Kenya")
    BUSINESS_LAT = float(os.getenv("BUSINESS_LAT", "-1.286389"))
    BUSINESS_LNG = float(os.getenv("BUSINESS_LNG", "36.817223"))
    GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")

    DELIVERY_BASE_FEE = float(os.getenv("DELIVERY_BASE_FEE", "150"))
    DELIVERY_PER_KM = float(os.getenv("DELIVERY_PER_KM", "35"))
    DELIVERY_MIN_FEE = float(os.getenv("DELIVERY_MIN_FEE", "150"))

    MAIL_FROM = os.getenv("MAIL_FROM", BUSINESS_EMAIL)
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@gasconnect.local")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin@12345")
    SMTP_HOST = os.getenv("SMTP_HOST", "")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true").lower() == "true"

    ORDERS_PER_PAGE = 12
    PRODUCTS_PER_PAGE = 12
    CUSTOMERS_PER_PAGE = 12
