from flask import Flask
from .config import Config
from .extensions import db, jwt, migrate, cors
from .blueprints.auth import auth_bp
from .blueprints.inventory import inventory_bp
from .blueprints.categories import categories_bp
from .blueprints.customers import customers_bp
from .blueprints.suppliers import suppliers_bp
from .blueprints.sales import sales_bp
from .blueprints.purchase_orders import purchase_orders_bp
from .blueprints.dashboard import dashboard_bp
from .blueprints.stock_logs import stock_logs_bp


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    origins = app.config.get('CORS_ORIGINS', '*')
    if origins != '*':
        origins = [o.strip() for o in origins.split(',')]
    cors.init_app(app, resources={r'/api/*': {'origins': origins}}, supports_credentials=True)

    # All blueprints share /api/v1; routes define their own paths
    # (e.g. /auth/login, /products, /categories, /sales, /purchase-orders)
    api_prefix = '/api/v1'
    app.register_blueprint(auth_bp, url_prefix=api_prefix)
    app.register_blueprint(inventory_bp, url_prefix=api_prefix)
    app.register_blueprint(categories_bp, url_prefix=api_prefix)
    app.register_blueprint(customers_bp, url_prefix=api_prefix)
    app.register_blueprint(suppliers_bp, url_prefix=api_prefix)
    app.register_blueprint(sales_bp, url_prefix=api_prefix)
    app.register_blueprint(purchase_orders_bp, url_prefix=api_prefix)
    app.register_blueprint(dashboard_bp, url_prefix=api_prefix)
    app.register_blueprint(stock_logs_bp, url_prefix=api_prefix)

    @app.route('/')
    @app.route('/health')
    def index():
        return {"message": "AIventory backend is running", "status": "ok"}

    return app
