"""suppliers.py – Supplier CRUD endpoints for AIventory."""
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Supplier
from app.utils.rbac import admin_required, staff_or_admin

suppliers_bp = Blueprint('suppliers', __name__)


def _fmt(s):
    return {
        'supplier_id': s.supplier_id,
        'name': s.name,
        'contact_person': s.contact_person,
        'phone': s.phone,
        'email': s.email,
        'address': s.address,
        'gstin': s.gstin,
        'created_at': s.created_at.isoformat() if s.created_at else None
    }


@suppliers_bp.route('/suppliers', methods=['GET'])
@staff_or_admin
def list_suppliers():
    return jsonify([_fmt(s) for s in Supplier.query.all()]), 200


@suppliers_bp.route('/suppliers/<int:supplier_id>', methods=['GET'])
@staff_or_admin
def get_supplier(supplier_id):
    return jsonify(_fmt(Supplier.query.get_or_404(supplier_id))), 200


@suppliers_bp.route('/suppliers', methods=['POST'])
@admin_required
def create_supplier():
    data = request.get_json()
    if not data or 'name' not in data:
        return jsonify({'error': 'name is required'}), 400
    try:
        s = Supplier(
            name=data['name'],
            contact_person=data.get('contact_person'),
            phone=data.get('phone'),
            email=data.get('email'),
            address=data.get('address'),
            gstin=data.get('gstin')
        )
        db.session.add(s)
        db.session.commit()
        return jsonify({'message': 'Supplier created', 'supplier_id': s.supplier_id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@suppliers_bp.route('/suppliers/<int:supplier_id>', methods=['PUT'])
@admin_required
def update_supplier(supplier_id):
    s = Supplier.query.get_or_404(supplier_id)
    data = request.get_json() or {}
    try:
        for field in ['name', 'contact_person', 'phone', 'email', 'address', 'gstin']:
            if field in data:
                setattr(s, field, data[field])
        db.session.commit()
        return jsonify({'message': 'Supplier updated'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@suppliers_bp.route('/suppliers/<int:supplier_id>', methods=['DELETE'])
@admin_required
def delete_supplier(supplier_id):
    s = Supplier.query.get_or_404(supplier_id)
    try:
        db.session.delete(s)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
