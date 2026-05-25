"""customers.py – Customer CRUD endpoints for AIventory."""
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Customer
from app.utils.rbac import staff_or_admin

customers_bp = Blueprint('customers', __name__)


def _fmt(c):
    return {
        'customer_id': c.customer_id,
        'name': c.name,
        'phone': c.phone,
        'email': c.email,
        'address': c.address,
        'gstin': c.gstin,
        'created_at': c.created_at.isoformat() if c.created_at else None
    }


@customers_bp.route('/customers', methods=['GET'])
@staff_or_admin
def list_customers():
    return jsonify([_fmt(c) for c in Customer.query.all()]), 200


@customers_bp.route('/customers/<int:customer_id>', methods=['GET'])
@staff_or_admin
def get_customer(customer_id):
    return jsonify(_fmt(Customer.query.get_or_404(customer_id))), 200


@customers_bp.route('/customers', methods=['POST'])
@staff_or_admin
def create_customer():
    data = request.get_json()
    if not data or 'name' not in data:
        return jsonify({'error': 'name is required'}), 400
    try:
        c = Customer(
            name=data['name'],
            phone=data.get('phone'),
            email=data.get('email'),
            address=data.get('address'),
            gstin=data.get('gstin')
        )
        db.session.add(c)
        db.session.commit()
        return jsonify({'message': 'Customer created', 'customer_id': c.customer_id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@customers_bp.route('/customers/<int:customer_id>', methods=['PUT'])
@staff_or_admin
def update_customer(customer_id):
    c = Customer.query.get_or_404(customer_id)
    data = request.get_json() or {}
    try:
        for field in ['name', 'phone', 'email', 'address', 'gstin']:
            if field in data:
                setattr(c, field, data[field])
        db.session.commit()
        return jsonify({'message': 'Customer updated'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@customers_bp.route('/customers/<int:customer_id>', methods=['DELETE'])
@staff_or_admin
def delete_customer(customer_id):
    c = Customer.query.get_or_404(customer_id)
    try:
        db.session.delete(c)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
