# purchase_order.py
"""PurchaseOrder model for AIventory."""
from ..extensions import db
from datetime import datetime

class PurchaseOrder(db.Model):
    __tablename__ = 'purchase_orders'
    po_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.supplier_id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.product_id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_cost = db.Column(db.Numeric(10, 2), nullable=False)
    total_cost = db.Column(db.Numeric(12, 2), nullable=False)
    status = db.Column(db.Enum('pending', 'received', 'cancelled', name='po_status'), nullable=False, default='pending')
    order_date = db.Column(db.DateTime, default=datetime.utcnow)
    received_date = db.Column(db.DateTime)

    # Relationships
    supplier = db.relationship('Supplier', backref=db.backref('purchase_orders', lazy=True))
    product = db.relationship('Product', backref=db.backref('purchase_orders', lazy=True))

    def __repr__(self):
        return f"<PurchaseOrder {self.po_id}>"
