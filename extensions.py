from flask_sqlalchemy import SQLAlchemy

# Instantiated here, initialized in factory.py via db.init_app(app)
# Import this object everywhere you need the database — never import from app.py
db = SQLAlchemy()
