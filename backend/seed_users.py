"""Create default admin and staff users. Run: python seed_users.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv('.env')

from app import create_app
from app.extensions import db
from app.models import User
from werkzeug.security import generate_password_hash

USERS = [
    {'name': 'Admin User', 'email': 'admin@aiventory.com', 'password': 'admin123', 'role': 'admin'},
    {'name': 'Staff User', 'email': 'staff@aiventory.com', 'password': 'staff123', 'role': 'staff'},
]

app = create_app()

with app.app_context():
    for u in USERS:
        existing = User.query.filter_by(email=u['email']).first()
        if existing:
            print(f"Skip (exists): {u['email']}")
            continue
        user = User(
            name=u['name'],
            email=u['email'],
            password_hash=generate_password_hash(u['password']),
            role=u['role'],
            is_active=True,
        )
        db.session.add(user)
        print(f"Created: {u['email']} ({u['role']})")
    db.session.commit()
    print('Done.')
