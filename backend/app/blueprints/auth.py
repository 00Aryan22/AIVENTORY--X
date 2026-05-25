"""auth.py – Authentication endpoints for AIventory."""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db
from app.models import User
from app.utils.rbac import admin_required, staff_or_admin

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/auth/login', methods=['POST'])
def login():
    """Authenticate and return a JWT access token."""
    data = request.get_json()
    if not data or 'email' not in data or 'password' not in data:
        return jsonify({'error': 'email and password required'}), 400

    user = User.query.filter_by(email=data['email']).first()
    if not user or not check_password_hash(user.password_hash, data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    if not user.is_active:
        return jsonify({'error': 'Account disabled'}), 403

    access_token = create_access_token(
        identity=str(user.user_id),
        additional_claims={'role': user.role, 'name': user.name},
    )
    return jsonify({
        'access_token': access_token,
        'user_id': user.user_id,
        'name': user.name,
        'role': user.role,
    }), 200


@auth_bp.route('/auth/signup', methods=['POST'])
def signup():
    """Public user signup."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid JSON'}), 400
    required = ['name', 'email', 'password']
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({'error': f'Missing fields: {missing}'}), 400

    role = data.get('role', 'staff')
    if role not in ('admin', 'staff'):
        return jsonify({'error': 'role must be admin or staff'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 409

    try:
        user = User(
            name=data['name'],
            email=data['email'],
            password_hash=generate_password_hash(data['password']),
            role=role,
            is_active=True,
        )
        db.session.add(user)
        db.session.commit()
        return jsonify({'message': 'Registration successful', 'id': user.user_id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@auth_bp.route('/auth/register', methods=['POST'])
@admin_required
def register():
    """Create a new user account (admin only)."""
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid JSON'}), 400
    required = ['name', 'email', 'password']
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({'error': f'Missing fields: {missing}'}), 400

    role = data.get('role', 'staff')
    if role not in ('admin', 'staff'):
        return jsonify({'error': 'role must be admin or staff'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 409

    try:
        user = User(
            name=data['name'],
            email=data['email'],
            password_hash=generate_password_hash(data['password']),
            role=role,
            is_active=True,
        )
        db.session.add(user)
        db.session.commit()
        return jsonify({'message': 'User created', 'id': user.user_id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400


@auth_bp.route('/auth/users', methods=['GET'])
@admin_required
def list_users():
    users = User.query.order_by(User.user_id).all()
    return jsonify([
        {
            'user_id': u.user_id,
            'name': u.name,
            'email': u.email,
            'role': u.role,
            'is_active': u.is_active,
            'created_at': u.created_at.isoformat() if u.created_at else None,
        }
        for u in users
    ]), 200


@auth_bp.route('/auth/me', methods=['GET'])
@staff_or_admin
def me():
    """Return the currently logged-in user's profile."""
    user_id = get_jwt_identity()
    user = User.query.get_or_404(int(user_id))
    return jsonify({
        'user_id': user.user_id,
        'name': user.name,
        'email': user.email,
        'role': user.role,
        'is_active': user.is_active,
    }), 200
