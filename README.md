# AIventory-X

Full-stack inventory management: **Flask + MySQL + React**. Every UI action writes to MySQL — refresh **MySQL Workbench** to see changes instantly.

## Features

- JWT login with **Admin** and **Staff** roles
- Dashboard with live stats, low-stock alerts, recent sales
- Products, categories, customers, sales (GST billing)
- Stock movement log
- Purchase orders with **Receive** (adds stock to DB)
- Supplier & user management (admin only)
- Role-based API and UI permissions

## Project structure

```
AIVENTORY-X/
├── backend/          Flask API, models, Alembic migrations
├── frontend/         React + Vite UI
├── scripts/          Windows setup & start scripts
├── alembic.ini       DB migrations (run from root)
└── docker-compose.yml
```

## Prerequisites

- Python 3.10+
- Node.js 18+
- MySQL 8 (Workbench or service)
- Database `aiventory_db` created

```sql
CREATE DATABASE IF NOT EXISTS aiventory_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

## Quick start (Windows)

```powershell
# 1. Configure DB password in backend/.env (encode @ as %40 in URL)

# 2. One-time setup
.\scripts\setup.ps1

# 3. Migrations (from project root)
alembic upgrade head

# 4. Run (two terminals)
.\scripts\start-backend.ps1
.\scripts\start-frontend.ps1
```

Open **http://localhost:5173**

### Demo accounts

| Role  | Email               | Password  |
|-------|---------------------|-----------|
| Admin | admin@aiventory.com | admin123  |
| Staff | staff@aiventory.com | staff123  |

## Manual setup

```bash
# Backend
cd backend
pip install -r requirements.txt
python seed_all.py      # users + sample products
flask run

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

## Role permissions

| Feature              | Admin | Staff |
|----------------------|-------|-------|
| Dashboard            | Yes   | Yes   |
| View products        | Yes   | Yes   |
| Add/edit/delete products | Yes | No |
| Adjust stock         | Yes   | Yes   |
| Categories CRUD      | Yes   | View  |
| Customers CRUD       | Yes   | Yes   |
| Create sales         | Yes   | Yes   |
| Delete sales         | Yes   | No    |
| Stock log            | Yes   | Yes   |
| Suppliers            | Yes   | No    |
| Purchase orders      | Yes   | No    |
| Manage users         | Yes   | No    |

## API overview

Base URL: `http://localhost:5000/api/v1`

| Endpoint | Description |
|----------|-------------|
| `POST /auth/login` | Login |
| `GET /dashboard` | Stats |
| `GET/POST /products` | Inventory |
| `POST /stock` | Adjust stock |
| `GET /stock-logs` | Movement history |
| `GET/POST /sales` | Invoicing |
| `GET/POST /purchase-orders` | Admin POs |
| `POST /purchase-orders/:id/receive` | Receive stock |

All routes except `/auth/login` require header: `Authorization: Bearer <token>`

## Verify in MySQL Workbench

```sql
USE aiventory_db;
SELECT * FROM products ORDER BY product_id DESC LIMIT 5;
SELECT * FROM sales ORDER BY sale_id DESC LIMIT 5;
SELECT * FROM stock_logs ORDER BY id DESC LIMIT 10;
```

Right-click schema → **Refresh All** after UI changes.

## Docker (optional)

```bash
docker-compose up --build
```

Uses MySQL in Docker; update `DATABASE_URL` for local Workbench if needed.

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Access denied | Check `backend/.env` password; `@` → `%40` |
| Unknown database | Create `aiventory_db` in Workbench |
| 403 on admin actions | Log in as admin; restart Flask after code changes |
| CORS errors | Backend must run on port 5000; use Vite dev server |
