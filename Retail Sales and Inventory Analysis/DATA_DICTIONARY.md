# Data dictionary

Schema: `cognizant_retail_sql`

| Table | Main fields | Purpose and relationships |
|---|---|---|
| `customers` | `id`, `name` | Customer master. One customer can have many orders. |
| `products` | `id`, `sku`, `name`, `category`, `price`, `stock`, `reorder_level` | Product catalog and current on-hand quantity. SKU is unique. |
| `orders` | `id`, `customer_id`, `order_date` | Order header. Each order belongs to one customer. |
| `order_items` | `order_id`, `product_id`, `quantity`, `unit_price` | Products and quantities sold per order. `unit_price` captures the price at the time of sale. |
| `stock_movements` | `id`, `product_id`, `order_id`, `movement_date`, `quantity_change` | Inventory ledger. Opening stock is positive; sales deductions are negative. |

## Integrity rules

- Primary and foreign keys connect records and prevent orphaned orders/items.
- Product prices and item quantities must be positive; stock cannot be negative.
- A stock movement tied to an order references the matching order item.
- Each order can include a given product once in this demo model.
- `place_order` conditionally reduces stock, so concurrent requests cannot both sell beyond the available quantity. It rolls back if any part of the order fails.

## Reconciliation

For each SKU, sum `stock_movements.quantity_change`. The result should equal `products.stock`. A mismatch indicates that inventory and the movement ledger have diverged.
