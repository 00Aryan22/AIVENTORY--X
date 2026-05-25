# extensions.py
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flask_cors import CORS

# Initialize extensions (to be attached to app in create_app)

db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()
cors = CORS()
