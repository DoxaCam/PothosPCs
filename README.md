# PothosPCs

A Flask + MySQL storefront for custom-built PCs. Customers can browse and view PCs, register/log in, manage a cart, check out, and view their account and order history.

## Requirements

- Python 3
- MySQL (or MariaDB) running on `localhost:3306`

## Setup

1. **Create the database and user** (as a MySQL admin):

   ```bash
   mysql -u root -p < perms.txt
   ```

2. **Create the tables and seed data:**

   ```bash
   mysql -u testuser -ppassword pothos_pcs < statements.txt
   ```

3. **Install dependencies:**

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Windows: .venv\Scripts\activate
   pip install flask mysql-connector-python
   ```

## Run

```bash
python app.py
```

Then open http://127.0.0.1:5000.

Database connection settings live in `db.py`.

## Project Layout

```
app.py          # Flask app entry point
db.py           # MySQL connection
routes/         # Blueprints: main, products, customers, cart
templates/      # Jinja HTML templates
static/         # CSS and images
statements.txt  # Schema + seed data
perms.txt       # DB + user setup
```
