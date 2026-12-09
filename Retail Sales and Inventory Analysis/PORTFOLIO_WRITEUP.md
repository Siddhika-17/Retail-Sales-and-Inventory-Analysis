# Portfolio project summary

## Retail Sales and Inventory Analysis

I built a small retail analytics application using MySQL 8, Python Flask, and a responsive web interface. The database separates customers, products, order headers, order items, and stock movements. Primary and foreign keys, unique identifiers, and check constraints help protect data quality.

The core workflow is a MySQL stored procedure that places a single-product order inside a transaction. It checks that the requested quantity is positive and available, reduces stock with a conditional update, creates the order and order item, and writes a negative stock movement. If a step fails, the procedure rolls back, preventing a partial order or an oversold product.

The Flask API reads metrics and report data from MySQL and provides an order endpoint that calls the stored procedure. The browser dashboard displays revenue, order totals, product inventory, low-stock alerts, monthly sales, and recent orders. It also supports CSV export. Database credentials are read from a local environment file and are not placed in browser code.

The SQL reports use joins and aggregations for monthly revenue and repeat customers, a common table expression and window function to rank best sellers within categories, and a stock-ledger reconciliation query. The included data is fictional and intended only for demonstration. This project helped me practice relational database design, SQL reporting, transaction handling, API development, and connecting a user interface to a database-backed service.

## Be ready to discuss

- Why `unit_price` is stored on `order_items`: historical sales should preserve the price charged even if the current catalog price changes.
- Why stock changes are transactional: the order, stock value, and movement ledger must stay consistent.
- How overselling is avoided: the `UPDATE` only succeeds when current stock is at least the requested quantity.
- How the reports help a business: they summarize sales, surface reorder needs, identify repeat customers, compare category demand, and catch ledger mismatches.
