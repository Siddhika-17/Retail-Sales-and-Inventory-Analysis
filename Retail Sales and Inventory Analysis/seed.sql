USE cognizant_retail_sql;
START TRANSACTION;
INSERT INTO customers VALUES (1,'Asha'),(2,'Ravi'),(3,'Meera');
INSERT INTO products VALUES
 (1,'EL-101','Mouse','Electronics',600,10,5),
 (2,'EL-102','Keyboard','Electronics',1200,4,5),
 (3,'ST-101','Notebook','Stationery',80,30,10),
 (4,'ST-102','Pen Set','Stationery',150,3,5);
INSERT INTO stock_movements (product_id, movement_date, quantity_change) VALUES
 (1,'2026-01-01',10),(2,'2026-01-01',4),(3,'2026-01-01',30),(4,'2026-01-01',3);
COMMIT;
