from datetime import datetime
from app.extensions import db

class StockLog(db.Model):
    __tablename__ = "stock_logs"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.product_id'), nullable=False)
    change = db.Column(db.Integer, nullable=False)  # positive for addition, negative for removal
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<StockLog {self.id} product={self.product_id} change={self.change}>"
