"""purchase_orders.py – Purchase order CRUD + receive stock."""
from flask import Blueprint, request, jsonify
from app.utils.rbac import admin_required
from datetime import datetime
from decimal import Decimal
from app.extensions import db
from app.models import PurchaseOrder, Product, StockLog

purchase_orders_bp = Blueprint('purchase_orders', __name__)


def _fmt(po):
    return {
        'po_id': po.po_id,
        'supplier_id': po.supplier_id,
        'product_id': po.product_id,
        'quantity': po.quantity,
        'unit_cost': str(po.unit_cost),
        'total_cost': str(po.total_cost),
        'status': po.status,
        'order_date': po.order_date.isoformat() if po.order_date else None,
        'received_date': po.received_date.isoformat() if po.received_date else None,
    }


def _receive_po(po):
    """Mark PO received and add stock to product."""
    if po.status == 'received':
        return False, 'Already received'
    if po.status == 'cancelled':
        return False, 'Cannot receive a cancelled order'

    product = Product.query.get(po.product_id)
    if not product:
        return False, 'Product not found'

    product.stock_quantity += po.quantity
    db.session.add(StockLog(product_id=po.product_id, change=po.quantity))
    po.status = 'received'
    po.received_date = datetime.utcnow()
    return True, None


@purchase_orders_bp.route('/purchase-orders', methods=['GET'])
@admin_required
def list_purchase_orders():
    orders = PurchaseOrder.query.order_by(PurchaseOrder.po_id.desc()).all()
    return jsonify([_fmt(po) for po in orders]), 200


@purchase_orders_bp.route('/purchase-orders/<int:po_id>', methods=['GET'])
@admin_required
def get_purchase_order(po_id):
    return jsonify(_fmt(PurchaseOrder.query.get_or_404(po_id))), 200


@purchase_orders_bp.route('/purchase-orders', methods=['POST'])
@admin_required
def create_purchase_order():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid JSON'}), 400
    required = ['supplier_id', 'product_id', 'quantity', 'unit_cost']
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({'error': f'Missing fields: {missing}'}), 400
    try:
        qty = int(data['quantity'])
        unit_cost = Decimal(str(data['unit_cost']))
        total_cost = unit_cost * qty
        po = PurchaseOrder(
            supplier_id=data['supplier_id'],
            product_id=data['product_id'],
            quantity=qty,
            unit_cost=unit_cost,
            total_cost=total_cost,
            status='pending',
        )
        db.session.add(po)
        db.session.commit()
        return jsonify({'message': 'Purchase order created', 'po_id': po.po_id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@purchase_orders_bp.route('/purchase-orders/<int:po_id>/receive', methods=['POST'])
@admin_required
def receive_purchase_order(po_id):
    po = PurchaseOrder.query.get_or_404(po_id)
    try:
        ok, err = _receive_po(po)
        if not ok:
            return jsonify({'error': err}), 400
        db.session.commit()
        return jsonify({'message': 'Purchase order received', 'po': _fmt(po)}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@purchase_orders_bp.route('/purchase-orders/<int:po_id>', methods=['PUT'])
@admin_required
def update_purchase_order(po_id):
    po = PurchaseOrder.query.get_or_404(po_id)
    data = request.get_json() or {}
    try:
        if data.get('status') == 'received' and po.status != 'received':
            ok, err = _receive_po(po)
            if not ok:
                return jsonify({'error': err}), 400
        elif 'status' in data:
            po.status = data['status']
            if data['status'] == 'cancelled':
                po.received_date = None

        if po.status == 'pending':
            for field in ['supplier_id', 'product_id', 'quantity', 'unit_cost']:
                if field in data:
                    setattr(po, field, data[field])
            if 'quantity' in data or 'unit_cost' in data:
                po.total_cost = Decimal(str(po.unit_cost)) * int(po.quantity)

        db.session.commit()
        return jsonify({'message': 'Purchase order updated', 'po': _fmt(po)}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@purchase_orders_bp.route('/purchase-orders/<int:po_id>', methods=['DELETE'])
@admin_required
def delete_purchase_order(po_id):
    po = PurchaseOrder.query.get_or_404(po_id)
    if po.status == 'received':
        return jsonify({'error': 'Cannot delete a received order'}), 400
    try:
        db.session.delete(po)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
