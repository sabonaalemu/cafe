# Cafe Management System

Django 5.2 · Bootstrap 5 · Chart.js · SQLite (PostgreSQL ready)

> This code was written without Django available to run it, so it has not been executed yet.
> Run `python manage.py test` after setup. If anything fails, send the full error message back.

## Quick start (Windows)
1. Install Python 3.10 or newer (tick "Add Python to PATH").
2. Unzip, open the folder, double-click `setup.bat` (needs internet to download packages).
3. Double-click `run.bat`, then open http://127.0.0.1:8000/

macOS / Linux: `./setup.sh`, then `. venv/bin/activate && python manage.py runserver`

## Manual commands
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py makemigrations
    python manage.py migrate
    python manage.py seed_demo      (sample data, optional)
    python manage.py test
    python manage.py runserver

`makemigrations` creates the database migration files from the models on your machine. Keep them.

## Demo logins (password `Cafe@12345`, change before real use)
| User | Can use |
|---|---|
| admin | Everything, including users, settings and /admin/ |
| manager | Dashboard, products, inventory, employees, expenses, reports, refunds |
| cashier | POS, payments, receipts, orders, tables, reservations, customers |
| waiter | Take orders, tables, reservations, customers (no payments or discounts) |

Without sample data, create your own admin with `python manage.py createsuperuser`.

## How it works
- Tax is calculated on the price after discount. Set the tax rate and currency under Settings.
- Stock is deducted when an order is paid, using the Recipes page. A refund returns it.
- Profit = sales without tax - ingredients used - expenses. Do not also enter ingredient purchases as expenses.
- Card payments are only recorded; no card terminal or payment gateway is connected.
- Bootstrap, icons and Chart.js load from a CDN, so the browser needs internet for styling and charts.
- PDF export uses Latin fonts. Amharic text in PDFs needs an Ethiopic TTF font added in `reports/exports.py`.

## Structure
`config/` settings · `core/` settings page, permissions, reusable CRUD views · one folder per module ·
`templates/` · `static/` · `tests/`

## PostgreSQL / production
    pip install -r requirements-postgres.txt
Set environment variables: `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`,
`DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`. Then run `migrate`, `createsuperuser`
and `collectstatic`, and serve with a production server (for example waitress or gunicorn) behind a
web server that serves `/static/` and `/media/` over HTTPS.
