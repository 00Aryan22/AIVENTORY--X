"""sales.py – Sales / Invoice CRUD + billing logic for AIventory.

Creating a sale automatically:
  - Generates a unique invoice number (INV-YYYYMMDD-NNNN)
  - Creates SaleItem rows
  - Deducts stock from each Product
  - Logs stock changes in StockLog
  - Computes subtotal, GST, and grand_total
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from app.utils.rbac import admin_required, staff_or_admin
from datetime import datetime
from decimal import Decimal
from app.extensions import db
from app.models import Sale, SaleItem, Product, StockLog

sales_bp = Blueprint('sales', __name__)

GST_RATE = Decimal('0.18')  # 18% split equally as CGST + SGST


def _generate_invoice_no():
    today = datetime.utcnow().strftime('%Y%m%d')
    last = (
        Sale.query
        .filter(Sale.invoice_no.like(f'INV-{today}-%'))
        .order_by(Sale.sale_id.desc())
        .first()
    )
    if last:
        seq = int(last.invoice_no.split('-')[-1]) + 1
    else:
        seq = 1
    return f'INV-{today}-{seq:04d}'


def _fmt_sale(s):
    return {
        'sale_id': s.sale_id,
        'invoice_no': s.invoice_no,
        'customer_id': s.customer_id,
        'user_id': s.user_id,
        'subtotal': str(s.subtotal),
        'cgst_amount': str(s.cgst_amount),
        'sgst_amount': str(s.sgst_amount),
        'grand_total': str(s.grand_total),
        'payment_mode': s.payment_mode,
        'sale_date': s.sale_date.isoformat() if s.sale_date else None,
        'notes': s.notes,
        'items': [
            {
                'item_id': i.item_id,
                'product_id': i.product_id,
                'quantity': i.quantity,
                'unit_price': str(i.unit_price),
                'subtotal': str(i.subtotal)
            }
            for i in s.items
        ]
    }


@sales_bp.route('/sales', methods=['GET'])
@staff_or_admin
def list_sales():
    sales = Sale.query.order_by(Sale.sale_id.desc()).all()
    return jsonify([_fmt_sale(s) for s in sales]), 200


@sales_bp.route('/sales/<int:sale_id>', methods=['GET'])
@staff_or_admin
def get_sale(sale_id):
    return jsonify(_fmt_sale(Sale.query.get_or_404(sale_id))), 200


@sales_bp.route('/sales', methods=['POST'])
@staff_or_admin
def create_sale():
    """
    Body:
    {
      "customer_id": 1,          # optional
      "payment_mode": "cash",    # cash | card | upi | credit
      "notes": "...",            # optional
      "items": [
        { "product_id": 3, "quantity": 2, "unit_price": 150.00 },
        ...
      ]
    }
    """
    data = request.get_json()
    if not data or not data.get('items'):
        return jsonify({'error': 'items list is required'}), 400

    user_id = int(get_jwt_identity())

    try:
        subtotal = Decimal('0')
        line_items = []

        for item in data['items']:
            product = Product.query.get(item['product_id'])
            if not product:
                return jsonify({'error': f"Product {item['product_id']} not found"}), 404
            qty = int(item['quantity'])
            if product.stock_quantity < qty:
                return jsonify({'error': f"Insufficient stock for {product.name}"}), 400
            unit_price = Decimal(str(item.get('unit_price', product.unit_price)))
            line_total = unit_price * qty
            subtotal += line_total
            line_items.append((product, qty, unit_price, line_total))

        cgst = (subtotal * GST_RATE / 2).quantize(Decimal('0.01'))
        sgst = cgst
        grand_total = subtotal + cgst + sgst

        sale = Sale(
            invoice_no=_generate_invoice_no(),
            customer_id=data.get('customer_id'),
            user_id=user_id,
            subtotal=subtotal,
            cgst_amount=cgst,
            sgst_amount=sgst,
            grand_total=grand_total,
            payment_mode=data.get('payment_mode', 'cash'),
            notes=data.get('notes')
        )
        db.session.add(sale)
        db.session.flush()  # get sale_id before commit

        for product, qty, unit_price, line_total in line_items:
            si = SaleItem(
                sale_id=sale.sale_id,
                product_id=product.product_id,
                quantity=qty,
                unit_price=unit_price,
                subtotal=line_total
            )
            db.session.add(si)
            # Deduct stock
            product.stock_quantity -= qty
            log = StockLog(
                product_id=product.product_id,
                change=-qty,
            )
            db.session.add(log)

        db.session.commit()
        return jsonify({
            'message': 'Sale created',
            'sale_id': sale.sale_id,
            'invoice_no': sale.invoice_no,
            'grand_total': str(grand_total)
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@sales_bp.route('/sales/<int:sale_id>', methods=['DELETE'])
@admin_required
def delete_sale(sale_id):
    """Delete a sale and restore stock."""
    sale = Sale.query.get_or_404(sale_id)
    try:
        for item in sale.items:
            product = Product.query.get(item.product_id)
            if product:
                product.stock_quantity += item.quantity
                log = StockLog(
                    product_id=item.product_id,
                    change=item.quantity,
                )
                db.session.add(log)
        db.session.delete(sale)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
