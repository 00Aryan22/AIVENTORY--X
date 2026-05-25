"""dashboard.py – Summary stats for the home screen."""
from flask import Blueprint, jsonify
from datetime import datetime, timedelta
from sqlalchemy import func
from app.extensions import db
from app.models import Product, Sale, Customer, PurchaseOrder, Category
from app.utils.rbac import staff_or_admin

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/dashboard', methods=['GET'])
@staff_or_admin
def stats():
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    total_products = Product.query.filter_by(is_active=True).count()
    low_stock = Product.query.filter(
        Product.stock_quantity <= Product.reorder_level,
        Product.is_active == True,
    ).count()
    total_customers = Customer.query.count()
    total_categories = Category.query.count()

    sales_today = Sale.query.filter(Sale.sale_date >= today_start).count()
    revenue_today = (
        db.session.query(func.coalesce(func.sum(Sale.grand_total), 0))
        .filter(Sale.sale_date >= today_start)
        .scalar()
    )
    revenue_all = db.session.query(func.coalesce(func.sum(Sale.grand_total), 0)).scalar()
    total_sales = Sale.query.count()
    pending_pos = PurchaseOrder.query.filter_by(status='pending').count()

    low_stock_products = Product.query.filter(
        Product.stock_quantity <= Product.reorder_level,
        Product.is_active == True,
    ).order_by(Product.stock_quantity).limit(10).all()

    recent_sales = Sale.query.order_by(Sale.sale_id.desc()).limit(5).all()

    return jsonify({
        'total_products': total_products,
        'low_stock_count': low_stock,
        'total_customers': total_customers,
        'total_categories': total_categories,
        'sales_today': sales_today,
        'revenue_today': str(revenue_today or 0),
        'revenue_all_time': str(revenue_all or 0),
        'total_sales': total_sales,
        'pending_purchase_orders': pending_pos,
        'low_stock_products': [
            {
                'id': p.product_id,
                'name': p.name,
                'stock_quantity': p.stock_quantity,
                'reorder_level': p.reorder_level,
            }
            for p in low_stock_products
        ],
        'recent_sales': [
            {
                'sale_id': s.sale_id,
                'invoice_no': s.invoice_no,
                'grand_total': str(s.grand_total),
                'sale_date': s.sale_date.isoformat() if s.sale_date else None,
            }
            for s in recent_sales
        ],
    }), 200
