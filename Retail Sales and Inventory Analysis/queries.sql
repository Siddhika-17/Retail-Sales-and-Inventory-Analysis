USE cognizant_retail_sql;

-- Monthly revenue and order volume
SELECT DATE_FORMAT(o.order_date,'%Y-%m') AS sales_month,
       COUNT(DISTINCT o.id) AS orders_placed,
       SUM(i.quantity * i.unit_price) AS revenue
FROM orders o JOIN order_items i ON i.order_id = o.id
GROUP BY sales_month ORDER BY sales_month;

-- Products at or below their reorder levels
SELECT sku, name, stock, reorder_level
FROM products WHERE stock <= reorder_level ORDER BY stock, id;

-- Customers who placed multiple orders
SELECT c.id, c.name, COUNT(o.id) AS order_count
FROM customers c JOIN orders o ON o.customer_id = c.id
GROUP BY c.id, c.name HAVING COUNT(o.id) > 1;

-- Best sellers by units within each category, with ties
WITH sales AS (
  SELECT p.category, p.name, SUM(i.quantity) AS units
  FROM products p JOIN order_items i ON i.product_id = p.id
  GROUP BY p.id, p.category, p.name
), ranked AS (
  SELECT *, DENSE_RANK() OVER (PARTITION BY category ORDER BY units DESC) AS category_rank
  FROM sales
)
SELECT category, name, units FROM ranked WHERE category_rank = 1 ORDER BY category, name;

-- Compare current stock with the sum of logged movements
SELECT p.sku, p.stock, COALESCE(SUM(m.quantity_change),0) AS ledger_stock
FROM products p LEFT JOIN stock_movements m ON m.product_id = p.id
GROUP BY p.id, p.sku, p.stock ORDER BY p.id;
