CREATE DATABASE IF NOT EXISTS cognizant_retail_sql;
USE cognizant_retail_sql;

CREATE TABLE products (
  id INT PRIMARY KEY, sku VARCHAR(20) NOT NULL UNIQUE,
  name VARCHAR(100) NOT NULL, category VARCHAR(50) NOT NULL,
  price DECIMAL(10,2) NOT NULL CHECK (price > 0),
  stock INT NOT NULL CHECK (stock >= 0),
  reorder_level INT NOT NULL CHECK (reorder_level >= 0)
);
CREATE TABLE customers (
  id INT PRIMARY KEY, name VARCHAR(100) NOT NULL
);
CREATE TABLE orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT NOT NULL,
  order_date DATE NOT NULL,
  FOREIGN KEY (customer_id) REFERENCES customers(id),
  INDEX (order_date)
);
CREATE TABLE order_items (
  order_id INT NOT NULL, product_id INT NOT NULL,
  quantity INT NOT NULL CHECK (quantity > 0),
  unit_price DECIMAL(10,2) NOT NULL CHECK (unit_price > 0),
  PRIMARY KEY (order_id, product_id),
  FOREIGN KEY (order_id) REFERENCES orders(id),
  FOREIGN KEY (product_id) REFERENCES products(id)
);
CREATE TABLE stock_movements (
  id INT AUTO_INCREMENT PRIMARY KEY,
  product_id INT NOT NULL, order_id INT,
  movement_date DATE NOT NULL,
  quantity_change INT NOT NULL CHECK (quantity_change <> 0),
  FOREIGN KEY (product_id) REFERENCES products(id),
  FOREIGN KEY (order_id, product_id) REFERENCES order_items(order_id, product_id),
  UNIQUE (order_id, product_id)
);
