# sale_item.py
"""SaleItem model for AIventory."""
from ..extensions import db

class SaleItem(db.Model):
    __tablename__ = 'sale_items'
    item_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    sale_id = db.Column(db.Integer, db.ForeignKey('sales.sale_id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.product_id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    subtotal = db.Column(db.Numeric(12, 2), nullable=False)

    # Relationships
    product = db.relationship('Product', backref=db.backref('sale_items', lazy=True))

    def __repr__(self):
        return f"<SaleItem {self.item_id}>"
