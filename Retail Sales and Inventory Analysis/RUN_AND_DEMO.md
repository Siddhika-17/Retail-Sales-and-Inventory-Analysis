# Setup and demo checklist

## Before starting

- MySQL Server is running and accessible through MySQL Workbench.
- The project schema, sample data, stored procedure, and four demo orders have been loaded, or the existing project database is ready.
- Python dependencies are installed and `.env` has the correct local connection settings.

## Demo flow (about 3 minutes)

1. Open the dashboard and point out the live MySQL connection indicator.
2. Explain the KPI cards: revenue, order count, products, and reorder alerts.
3. Show monthly revenue and the reorder watchlist, then open the inventory table.
4. Place a small order for an item with available stock. Refresh and show the order, revenue, and stock change.
5. Attempt to order more units than are available. Explain that the stored procedure rejects the request and rolls back changes.
6. Show the recent orders table and export it as CSV.
7. In Workbench, run `queries.sql`; describe the monthly sales, low-stock, repeat-customer, category ranking, and stock reconciliation reports.

## Expected sample outcomes before additional dashboard orders

- January revenue: INR 2,400 from two orders.
- February revenue: INR 550 from two orders.
- Low stock: Pen Set (2 units) and Keyboard (3 units).
- Repeat customer: Asha (two orders).
- Stock-to-ledger reconciliation: all four sample products match.

After placing more orders, the dashboard totals and report values change. The expected figures above apply to the original four-order sample only.

## Troubleshooting

- **Database connection unavailable:** start MySQL Server, verify the port and database name in `.env`, and check that the schema exists.
- **Unknown database/table/procedure:** run the SQL setup files in the README order on a fresh schema, or ensure the existing schema has all five tables and `place_order`.
- **Order rejected:** confirm the selected customer/product exists and enough stock is available.
- **Port in use:** set `PORT=5001` in `.env` and open `http://127.0.0.1:5001`.
