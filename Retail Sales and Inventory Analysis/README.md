# Retail Sales and Inventory Analysis

A portfolio project that combines a MySQL 8 relational database, SQL reporting, a Flask API, and a responsive browser dashboard. It demonstrates how retail order activity can be recorded consistently and turned into sales and inventory insights.

**Stack:** MySQL 8 · Python · Flask · HTML · CSS · JavaScript

All included names and transactions are fictional sample data. This project is a learning portfolio build; it is not connected to Cognizant systems or real retail operations.

## What the project does

- Stores customers, products, orders, order line items, and stock movements with keys and constraints.
- Uses a MySQL stored procedure to place an order in a transaction, reject invalid or unavailable quantities, and update stock and the movement ledger together.
- Shows revenue, order counts, product inventory, reorder alerts, recent orders, and a monthly revenue chart in a browser dashboard.
- Exports order line details as CSV.
- Includes SQL reports for monthly revenue, low stock, repeat customers, category best sellers (CTE + window function), and stock-to-ledger reconciliation.

## Project structure

| File | Purpose |
|---|---|
| `schema.sql` | Creates the database and relational tables |
| `seed.sql` | Inserts fictional customers, products, and opening stock |
| `order_transaction.sql` | Defines the transactional `place_order` procedure |
| `demo.sql` | Adds four sample orders for the reports |
| `queries.sql` | Runs the five business reports |
| `app.py` | Flask pages and JSON API backed by MySQL |
| `templates/index.html` | Dashboard page structure |
| `static/css/style.css` | Responsive dashboard styling |
| `static/js/app.js` | Dashboard data loading, rendering, and order form |
| `.env.example` | Local database configuration template |

## Database setup

Use MySQL Workbench and run the scripts in this order on a **fresh database**:

1. `schema.sql`
2. `seed.sql`
3. `order_transaction.sql`
4. `demo.sql`
5. `queries.sql`

Run each file once. `seed.sql` and `demo.sql` use fixed sample records, so rerunning them can create duplicate-key errors. If you already ran the original project in Workbench and the `cognizant_retail_sql` schema contains these tables and the `place_order` procedure, keep that database and skip the SQL setup steps. The dashboard reads from it.

## Run the dashboard on Windows

1. Install Python 3.10+ and keep MySQL Server running.
2. In this project folder, open PowerShell and run:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

3. Edit `.env` and enter your local MySQL password in `DB_PASSWORD`. Keep `.env` private; it is ignored by Git.
4. Start the app:

   ```powershell
   py app.py
   ```

5. Open `http://127.0.0.1:5000` in your browser.

The browser dashboard calls the local Flask API, which queries MySQL. It does not connect directly from JavaScript to the database, so database credentials stay on the server side.

## Verify the transaction behavior

With the demo data loaded, use the dashboard to place a small in-stock order. Refresh the page and confirm that order count, revenue, product stock, and recent orders update. Then try an order larger than available stock; the procedure should reject it and leave stock and ledger values unchanged. You may also run the commented insufficient-stock call at the end of `demo.sql` separately in Workbench.

## SQL concepts demonstrated

Relational schema design, primary and foreign keys, unique and check constraints, joins, aggregation, `GROUP BY`, `HAVING`, CTEs, window functions, stored procedures, transactions, error handling, conditional stock updates, and data reconciliation.

## Limitations and next steps

The project uses a small static sample dataset, a single-product-per-order procedure, and local MySQL credentials. A production version would need authentication, role permissions, input rate limits, audit logging, migrations, pagination, and a larger validated dataset. Do not use real customer information in the demo.
