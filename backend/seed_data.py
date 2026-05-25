"""Seed sample categories, products, suppliers, customers. Run: python seed_data.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from dotenv import load_dotenv
load_dotenv('.env')

from app import create_app
from app.extensions import db
from app.models import Category, Product, Supplier, Customer

app = create_app()

SAMPLE = {
    'categories': [
        {'name': 'Electronics', 'description': 'Gadgets and devices'},
        {'name': 'Office Supplies', 'description': 'Stationery and office items'},
        {'name': 'Furniture', 'description': 'Desks, chairs, storage'},
    ],
    'suppliers': [
        {'name': 'TechSource India', 'phone': '9876500001', 'email': 'orders@techsource.in'},
        {'name': 'OfficeMart', 'phone': '9876500002', 'email': 'sales@officemart.in'},
    ],
    'customers': [
        {'name': 'Walk-in Retail', 'phone': '9000000001'},
        {'name': 'ABC Corp', 'phone': '9000000002', 'email': 'buyer@abccorp.com'},
    ],
}

with app.app_context():
    cat_map = {}
    for c in SAMPLE['categories']:
        existing = Category.query.filter_by(name=c['name']).first()
        if existing:
            cat_map[c['name']] = existing.category_id
            print(f"Skip category: {c['name']}")
        else:
            row = Category(name=c['name'], description=c['description'])
            db.session.add(row)
            db.session.flush()
            cat_map[c['name']] = row.category_id
            print(f"Created category: {c['name']}")

    products = [
        {'name': 'Wireless Mouse', 'sku': 'WM-001', 'category': 'Electronics', 'unit_price': 599, 'cost_price': 350, 'stock_quantity': 50},
        {'name': 'USB-C Hub', 'sku': 'HUB-002', 'category': 'Electronics', 'unit_price': 1299, 'cost_price': 800, 'stock_quantity': 30},
        {'name': 'A4 Paper Ream', 'sku': 'PAP-003', 'category': 'Office Supplies', 'unit_price': 280, 'cost_price': 200, 'stock_quantity': 100},
        {'name': 'Ergonomic Chair', 'sku': 'CHR-004', 'category': 'Furniture', 'unit_price': 8500, 'cost_price': 6000, 'stock_quantity': 8, 'reorder_level': 10},
        {'name': 'Standing Desk', 'sku': 'DSK-005', 'category': 'Furniture', 'unit_price': 12000, 'cost_price': 9000, 'stock_quantity': 5, 'reorder_level': 8},
    ]
    for p in products:
        if Product.query.filter_by(sku=p['sku']).first():
            print(f"Skip product: {p['sku']}")
            continue
        db.session.add(Product(
            name=p['name'],
            sku=p['sku'],
            category_id=cat_map[p['category']],
            unit_price=p['unit_price'],
            cost_price=p['cost_price'],
            stock_quantity=p['stock_quantity'],
            reorder_level=p.get('reorder_level', 10),
            is_active=True,
        ))
        print(f"Created product: {p['name']}")

    for s in SAMPLE['suppliers']:
        if Supplier.query.filter_by(name=s['name']).first():
            print(f"Skip supplier: {s['name']}")
            continue
        db.session.add(Supplier(**s))
        print(f"Created supplier: {s['name']}")

    for c in SAMPLE['customers']:
        if Customer.query.filter_by(name=c['name']).first():
            print(f"Skip customer: {c['name']}")
            continue
        db.session.add(Customer(**c))
        print(f"Created customer: {c['name']}")

    db.session.commit()
    print('Sample data ready.')
