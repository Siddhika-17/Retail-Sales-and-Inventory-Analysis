USE cognizant_retail_sql;
DELIMITER $$
CREATE PROCEDURE place_order(
  IN p_customer INT, IN p_product INT, IN p_quantity INT, IN p_date DATE
)
BEGIN
  DECLARE v_order INT;
  DECLARE v_price DECIMAL(10,2);
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;

  START TRANSACTION;
  IF p_quantity IS NULL OR p_quantity <= 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Quantity must be positive';
  END IF;

  UPDATE products SET stock = stock - p_quantity
  WHERE id = p_product AND stock >= p_quantity;
  IF ROW_COUNT() = 0 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Product unavailable or insufficient stock';
  END IF;

  SELECT price INTO v_price FROM products WHERE id = p_product;
  INSERT INTO orders (customer_id, order_date) VALUES (p_customer, p_date);
  SET v_order = LAST_INSERT_ID();
  INSERT INTO order_items VALUES (v_order, p_product, p_quantity, v_price);
  INSERT INTO stock_movements (product_id, order_id, movement_date, quantity_change)
  VALUES (p_product, v_order, p_date, -p_quantity);
  COMMIT;
END$$
DELIMITER ;
