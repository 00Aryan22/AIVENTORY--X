from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Product, StockLog
from app.utils.rbac import admin_required, staff_or_admin

inventory_bp = Blueprint('inventory', __name__)


@inventory_bp.route('/products', methods=['GET'])
@staff_or_admin
def list_products():
    products = Product.query.all()
    result = []
    for p in products:
        result.append({
            'id': p.product_id,
            'name': p.name,
            'sku': p.sku,
            'description': p.description,
            'category_id': p.category_id,
            'unit_price': str(p.unit_price),
            'cost_price': str(p.cost_price),
            'stock_quantity': p.stock_quantity,
            'reorder_level': p.reorder_level,
            'barcode': p.barcode,
            'image_url': p.image_url,
            'is_active': p.is_active,
            'created_at': p.created_at.isoformat() if p.created_at else None,
            'updated_at': p.updated_at.isoformat() if p.updated_at else None,
        })
    return jsonify(result), 200


@inventory_bp.route('/products/<int:product_id>', methods=['GET'])
@staff_or_admin
def get_product(product_id):
    product = Product.query.get_or_404(product_id)
    return jsonify({
        'id': product.product_id,
        'name': product.name,
        'sku': product.sku,
        'description': product.description,
        'category_id': product.category_id,
        'unit_price': str(product.unit_price),
        'cost_price': str(product.cost_price),
        'stock_quantity': product.stock_quantity,
        'reorder_level': product.reorder_level,
        'barcode': product.barcode,
        'image_url': product.image_url,
        'is_active': product.is_active,
        'created_at': product.created_at.isoformat() if product.created_at else None,
        'updated_at': product.updated_at.isoformat() if product.updated_at else None,
    }), 200


@inventory_bp.route('/products', methods=['POST'])
@admin_required
def create_product():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid JSON'}), 400
    try:
        product = Product(
            name=data['name'],
            sku=data['sku'],
            description=data.get('description'),
            category_id=data['category_id'],
            unit_price=data['unit_price'],
            cost_price=data['cost_price'],
            stock_quantity=data.get('stock_quantity', 0),
            reorder_level=data.get('reorder_level', 10),
            barcode=data.get('barcode'),
            image_url=data.get('image_url'),
            is_active=data.get('is_active', True),
        )
        db.session.add(product)
        db.session.commit()
        return jsonify({'message': 'Product created', 'id': product.product_id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@inventory_bp.route('/products/<int:product_id>', methods=['PUT'])
@admin_required
def update_product(product_id):
    product = Product.query.get_or_404(product_id)
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid JSON'}), 400
    try:
        for field in [
            'name', 'sku', 'description', 'category_id', 'unit_price', 'cost_price',
            'stock_quantity', 'reorder_level', 'barcode', 'image_url', 'is_active',
        ]:
            if field in data:
                setattr(product, field, data[field])
        db.session.commit()
        return jsonify({'message': 'Product updated'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@inventory_bp.route('/products/<int:product_id>', methods=['DELETE'])
@admin_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    try:
        db.session.delete(product)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@inventory_bp.route('/stock', methods=['POST'])
@staff_or_admin
def adjust_stock():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid JSON'}), 400
    product_id = data.get('product_id')
    change = data.get('change')
    if product_id is None or change is None:
        return jsonify({'error': 'product_id and change required'}), 400
    product = Product.query.get_or_404(product_id)
    try:
        product.stock_quantity += int(change)
        stock_log = StockLog(product_id=product_id, change=int(change))
        db.session.add(stock_log)
        db.session.commit()
        return jsonify({'message': 'Stock adjusted', 'new_quantity': product.stock_quantity}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
