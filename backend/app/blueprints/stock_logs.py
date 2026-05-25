"""stock_logs.py – View inventory movement history."""
from flask import Blueprint, jsonify
from app.models import StockLog, Product
from app.utils.rbac import staff_or_admin

stock_logs_bp = Blueprint('stock_logs', __name__)


@stock_logs_bp.route('/stock-logs', methods=['GET'])
@staff_or_admin
def list_stock_logs():
    logs = StockLog.query.order_by(StockLog.timestamp.desc()).limit(200).all()
    result = []
    for log in logs:
        product = Product.query.get(log.product_id)
        result.append({
            'id': log.id,
            'product_id': log.product_id,
            'product_name': product.name if product else 'Unknown',
            'change': log.change,
            'timestamp': log.timestamp.isoformat() if log.timestamp else None,
        })
    return jsonify(result), 200
