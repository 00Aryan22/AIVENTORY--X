# customer.py
"""Customer model for AIventory."""
from ..extensions import db
from datetime import datetime

class Customer(db.Model):
    __tablename__ = 'customers'
    customer_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(15), unique=True)
    email = db.Column(db.String(150))
    address = db.Column(db.Text)
    gstin = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Customer {self.name}>"
