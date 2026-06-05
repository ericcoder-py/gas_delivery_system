from flask import Flask

from .config import Config
from .extensions import db, login_manager


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    login_manager.init_app(app)

    from .cli import register_cli
    from .routes import admin, auth, main, orders

    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(orders.bp)
    app.register_blueprint(admin.bp)
    register_cli(app)

    return app
