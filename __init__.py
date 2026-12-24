import os
from pathlib import Path
from flask import Flask
from dotenv import load_dotenv
from flask_wtf.csrf import CSRFProtect
from .db import init_db

csrf = CSRFProtect()

def create_app(test_config=None):
    load_dotenv()
    app = Flask(__name__, instance_relative_config=True, template_folder="../templates", static_folder="../static")
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-only-change-this-secret"),
        DATABASE=os.getenv("DATABASE_PATH", str(Path(app.instance_path) / "furnishfusion.db")),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "false").lower() == "true",
    )
    if test_config:
        app.config.update(test_config)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    csrf.init_app(app)
    init_db(app)
    from .routes.main import main_bp
    from .routes.auth import auth_bp
    from .routes.products import products_bp
    from .routes.cart import cart_bp
    from .routes.orders import orders_bp
    for blueprint in (main_bp, auth_bp, products_bp, cart_bp, orders_bp):
        app.register_blueprint(blueprint)
    @app.context_processor
    def globals_for_templates():
        from .services.cart_service import get_cart_count
        return {"cart_count": get_cart_count()}
    @app.errorhandler(404)
    def not_found(_error):
        from flask import render_template
        return render_template("404.html"), 404
    return app
