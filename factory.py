from flask import Flask
from config import Config
from extensions import db
from seed import seed_categories


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)

    # Register blueprints
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.expenses import expenses_bp
    from routes.charts import charts_bp
    from routes.forecast import forecast_bp
    from routes.income import income_bp
    from routes.goals import goals_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(expenses_bp)
    app.register_blueprint(charts_bp)
    app.register_blueprint(forecast_bp)
    app.register_blueprint(income_bp)
    app.register_blueprint(goals_bp)

    # Create tables and seed default data
    with app.app_context():
        db.create_all()
        seed_categories()

    return app
