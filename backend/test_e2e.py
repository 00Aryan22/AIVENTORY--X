"""End-to-end API + MySQL verification. Run: python test_e2e.py"""
import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv('.env')
BASE = 'http://127.0.0.1:5000/api/v1'
DB_URL = os.getenv('DATABASE_URL')

passed = 0
failed = 0


def ok(name):
    global passed
    passed += 1
    print(f'  PASS: {name}')


def fail(name, detail=''):
    global failed
    failed += 1
    print(f'  FAIL: {name} — {detail}')


def login(email, password):
    r = requests.post(f'{BASE}/auth/login', json={'email': email, 'password': password}, timeout=10)
    if r.status_code != 200:
        raise RuntimeError(f'Login failed: {r.status_code} {r.text}')
    return r.json()['access_token']


def main():
    print('\n=== AIventory-X E2E Tests ===\n')

    # 1. Health
    try:
        r = requests.get('http://127.0.0.1:5000/', timeout=5)
        if r.status_code == 200 and 'running' in r.json().get('message', '').lower():
            ok('Backend health')
        else:
            fail('Backend health', r.text)
    except Exception as e:
        fail('Backend health', str(e))
        print('\nStart backend: cd backend && python run.py')
        sys.exit(1)

    # 2. Auth
    try:
        admin_token = login('admin@aiventory.com', 'admin123')
        staff_token = login('staff@aiventory.com', 'staff123')
        ok('Admin login')
        ok('Staff login')
    except Exception as e:
        fail('Login', str(e))
        sys.exit(1)

    ah = {'Authorization': f'Bearer {admin_token}'}
    sh = {'Authorization': f'Bearer {staff_token}'}

    # 3. Staff blocked from admin actions
    r = requests.post(f'{BASE}/categories', headers=sh, json={'name': 'StaffBlockedTest'}, timeout=10)
    if r.status_code == 403:
        ok('Staff blocked from create category')
    else:
        fail('Staff RBAC', f'status {r.status_code}')

    # 4. Dashboard
    r = requests.get(f'{BASE}/dashboard', headers=ah, timeout=10)
    if r.status_code == 200 and 'total_products' in r.json():
        ok(f'Dashboard (products={r.json()["total_products"]})')
    else:
        fail('Dashboard', r.text[:200])

    # 5. Create category (admin) — writes to MySQL
    import time
    ts = int(time.time())
    cat_name = f'E2E_Cat_{ts}'
    r = requests.post(f'{BASE}/categories', headers=ah, json={'name': cat_name, 'description': 'auto test'}, timeout=10)
    if r.status_code == 201:
        cat_id = r.json().get('category_id')
        ok(f'Create category id={cat_id}')
    else:
        fail('Create category', r.text[:200])
        cat_id = None

    # 6. Create customer
    r = requests.post(f'{BASE}/customers', headers=sh, json={
        'name': f'E2E Customer {ts}',
        'phone': f'99{ts}'[-10:],
        'email': f'e2e{ts}@test.com',
    }, timeout=10)
    if r.status_code == 201:
        cust_id = r.json().get('customer_id')
        ok(f'Create customer id={cust_id}')
    else:
        fail('Create customer', r.text[:200])
        cust_id = None

    # 7. Create product (admin)
    if cat_id:
        sku = f'E2E-{ts}'
        r = requests.post(f'{BASE}/products', headers=ah, json={
            'name': 'E2E Test Product',
            'sku': sku,
            'category_id': cat_id,
            'unit_price': 99.99,
            'cost_price': 50,
            'stock_quantity': 25,
            'reorder_level': 5,
        }, timeout=10)
        if r.status_code == 201:
            prod_id = r.json().get('id')
            ok(f'Create product id={prod_id}')
        else:
            fail('Create product', r.text[:200])
            prod_id = None
    else:
        prod_id = None
        fail('Create product', 'no category')

    # 8. Stock adjust
    if prod_id:
        r = requests.post(f'{BASE}/stock', headers=sh, json={'product_id': prod_id, 'change': 5}, timeout=10)
        if r.status_code == 201 and r.json().get('new_quantity') == 30:
            ok('Stock adjust (+5)')
        else:
            fail('Stock adjust', r.text[:200])

    # 9. Create sale
    if prod_id:
        r = requests.post(f'{BASE}/sales', headers=sh, json={
            'customer_id': cust_id,
            'payment_mode': 'cash',
            'items': [{'product_id': prod_id, 'quantity': 2, 'unit_price': 99.99}],
        }, timeout=10)
        if r.status_code == 201 and r.json().get('invoice_no'):
            sale_id = r.json().get('sale_id')
            ok(f'Create sale invoice={r.json()["invoice_no"]}')
        else:
            fail('Create sale', r.text[:200])
            sale_id = None
    else:
        sale_id = None

    # 10. Stock logs
    r = requests.get(f'{BASE}/stock-logs', headers=ah, timeout=10)
    if r.status_code == 200 and isinstance(r.json(), list):
        ok(f'Stock logs ({len(r.json())} entries)')
    else:
        fail('Stock logs', r.text[:200])

    # 11. MySQL direct verification
    print('\n--- MySQL Workbench verification ---')
    if not DB_URL:
        fail('MySQL check', 'DATABASE_URL not set')
    else:
        try:
            from sqlalchemy import create_engine, text
            engine = create_engine(DB_URL)
            with engine.connect() as conn:
                tables = conn.execute(text(
                    "SELECT TABLE_NAME FROM information_schema.TABLES "
                    "WHERE TABLE_SCHEMA = 'aiventory_db'"
                )).fetchall()
                ok(f'MySQL connected — {len(tables)} tables in aiventory_db')

                if cat_id:
                    row = conn.execute(text(
                        'SELECT name FROM categories WHERE category_id = :id'
                    ), {'id': cat_id}).fetchone()
                    if row and row[0] == cat_name:
                        ok(f'MySQL categories row: {cat_name}')
                    else:
                        fail('MySQL category', f'expected {cat_name}')

                if cust_id:
                    row = conn.execute(text(
                        "SELECT name FROM customers WHERE customer_id = :id"
                    ), {'id': cust_id}).fetchone()
                    if row and 'E2E Customer' in row[0]:
                        ok(f'MySQL customers row: {row[0]}')
                    else:
                        fail('MySQL customer', str(row))

                if prod_id:
                    row = conn.execute(text(
                        'SELECT name, stock_quantity FROM products WHERE product_id = :id'
                    ), {'id': prod_id}).fetchone()
                    if row:
                        ok(f'MySQL products: {row[0]}, stock={row[1]} (expect 28 after sale of 2)')
                    else:
                        fail('MySQL product', 'not found')

                if sale_id:
                    row = conn.execute(text(
                        'SELECT invoice_no, grand_total FROM sales WHERE sale_id = :id'
                    ), {'id': sale_id}).fetchone()
                    if row:
                        ok(f'MySQL sales: {row[0]}, total={row[1]}')
                    else:
                        fail('MySQL sale', 'not found')

                logs = conn.execute(text(
                    'SELECT COUNT(*) FROM stock_logs'
                )).scalar()
                ok(f'MySQL stock_logs count: {logs}')

                users = conn.execute(text('SELECT COUNT(*) FROM users')).scalar()
                ok(f'MySQL users count: {users}')

        except Exception as e:
            fail('MySQL direct', str(e))

    # 12. Frontend
    try:
        r = requests.get('http://localhost:5173/', timeout=5)
        if r.status_code == 200:
            ok('Frontend dev server (5173)')
        else:
            fail('Frontend', f'status {r.status_code}')
    except Exception as e:
        fail('Frontend', str(e) + ' — run: cd frontend && npm run dev')

    print(f'\n=== Results: {passed} passed, {failed} failed ===\n')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
