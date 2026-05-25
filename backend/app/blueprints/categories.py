"""categories.py – Category CRUD endpoints for AIventory."""
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Category
from app.utils.rbac import admin_required, staff_or_admin

categories_bp = Blueprint('categories', __name__)


def _fmt(c):
    return {
        'category_id': c.category_id,
        'name': c.name,
        'description': c.description,
        'created_at': c.created_at.isoformat() if c.created_at else None
    }


@categories_bp.route('/categories', methods=['GET'])
@staff_or_admin
def list_categories():
    return jsonify([_fmt(c) for c in Category.query.all()]), 200


@categories_bp.route('/categories/<int:category_id>', methods=['GET'])
@staff_or_admin
def get_category(category_id):
    return jsonify(_fmt(Category.query.get_or_404(category_id))), 200


@categories_bp.route('/categories', methods=['POST'])
@admin_required
def create_category():
    data = request.get_json()
    if not data or 'name' not in data:
        return jsonify({'error': 'name is required'}), 400
    try:
        c = Category(name=data['name'], description=data.get('description'))
        db.session.add(c)
        db.session.commit()
        return jsonify({'message': 'Category created', 'category_id': c.category_id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@categories_bp.route('/categories/<int:category_id>', methods=['PUT'])
@admin_required
def update_category(category_id):
    c = Category.query.get_or_404(category_id)
    data = request.get_json() or {}
    try:
        for field in ['name', 'description']:
            if field in data:
                setattr(c, field, data[field])
        db.session.commit()
        return jsonify({'message': 'Category updated'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@categories_bp.route('/categories/<int:category_id>', methods=['DELETE'])
@admin_required
def delete_category(category_id):
    c = Category.query.get_or_404(category_id)
    try:
        db.session.delete(c)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400
