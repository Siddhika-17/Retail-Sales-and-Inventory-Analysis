"""Flask API and web app for the Retail Sales and Inventory dashboard."""
import csv
import io
import os
from datetime import date
from decimal import Decimal

import mysql.connector
from flask import Flask, jsonify, make_response, render_template, request
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, template_folder="templates", static_folder="static")


def connect_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "cognizant_retail_sql"),
    )


def query_all(sql, params=()):
    connection = connect_db()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        cursor.close()
        return rows
    finally:
        connection.close()


def money(value):
    return float(value or 0)


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/health")
def health():
    try:
        rows = query_all("SELECT DATABASE() AS schema_name, VERSION() AS mysql_version")
        return jsonify({"status": "ok", **rows[0]})
    except mysql.connector.Error as exc:
        return jsonify({"status": "error", "message": str(exc)}), 503


@app.get("/api/summary")
def summary():
    rows = query_all("""
        SELECT (SELECT COUNT(*) FROM products) AS product_count,
               (SELECT COUNT(*) FROM customers) AS customer_count,
               (SELECT COUNT(*) FROM orders) AS order_count,
               (SELECT COALESCE(SUM(oi.quantity * oi.unit_price), 0)
                  FROM order_items oi JOIN orders o ON o.id = oi.order_id) AS revenue,
               (SELECT COALESCE(SUM(stock), 0) FROM products) AS units_in_stock,
               (SELECT COUNT(*) FROM products WHERE stock <= reorder_level) AS low_stock_count
    """)
    data = rows[0]
    data["revenue"] = money(data["revenue"])
    return jsonify(data)


@app.get("/api/products")
def products():
    return jsonify(query_all("""
        SELECT id, sku, name, category, price, stock, reorder_level,
               CASE WHEN stock <= reorder_level THEN 'Reorder' ELSE 'Healthy' END AS stock_status
        FROM products ORDER BY (stock <= reorder_level) DESC, name
    """))


@app.get("/api/customers")
def customers():
    return jsonify(query_all("SELECT id, name FROM customers ORDER BY name"))


@app.get("/api/orders")
def orders():
    return jsonify(query_all("""
        SELECT o.id, o.order_date, c.name AS customer_name,
               COUNT(oi.product_id) AS line_count,
               SUM(oi.quantity) AS units,
               SUM(oi.quantity * oi.unit_price) AS total
        FROM orders o JOIN customers c ON c.id = o.customer_id
        JOIN order_items oi ON oi.order_id = o.id
        GROUP BY o.id, o.order_date, c.name
        ORDER BY o.order_date DESC, o.id DESC LIMIT 12
    """))


@app.get("/api/reports/monthly")
def monthly_report():
    return jsonify(query_all("""
        SELECT DATE_FORMAT(o.order_date, '%Y-%m') AS month,
               COUNT(DISTINCT o.id) AS orders,
               SUM(i.quantity * i.unit_price) AS revenue
        FROM orders o JOIN order_items i ON i.order_id = o.id
        GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
        ORDER BY month
    """))


@app.get("/api/reports/low-stock")
def low_stock_report():
    return jsonify(query_all("""
        SELECT sku, name, category, stock, reorder_level,
               GREATEST(reorder_level - stock, 0) AS suggested_reorder
        FROM products WHERE stock <= reorder_level
        ORDER BY stock, name
    """))


@app.post("/api/orders")
def create_order():
    payload = request.get_json(silent=True) or {}
    try:
        customer_id = int(payload.get("customer_id"))
        product_id = int(payload.get("product_id"))
        quantity = int(payload.get("quantity"))
        order_date = date.fromisoformat(payload.get("order_date", date.today().isoformat()))
        if quantity < 1:
            raise ValueError("Quantity must be at least 1.")
    except (TypeError, ValueError):
        return jsonify({"error": "Enter a valid customer, product, positive quantity, and date."}), 400

    connection = connect_db()
    try:
        cursor = connection.cursor()
        cursor.execute("CALL place_order(%s, %s, %s, %s)",
                       (customer_id, product_id, quantity, order_date))
        while cursor.nextset():
            pass
        connection.commit()
        cursor.close()
        return jsonify({"message": "Order placed. Stock and movement ledger were updated."}), 201
    except mysql.connector.Error as exc:
        connection.rollback()
        return jsonify({"error": str(exc)}), 400
    finally:
        connection.close()


@app.get("/api/export/orders.csv")
def export_orders():
    rows = query_all("""
        SELECT o.id AS order_id, o.order_date, c.name AS customer,
               p.sku, p.name AS product, oi.quantity, oi.unit_price,
               (oi.quantity * oi.unit_price) AS line_total
        FROM orders o JOIN customers c ON c.id = o.customer_id
        JOIN order_items oi ON oi.order_id = o.id
        JOIN products p ON p.id = oi.product_id
        ORDER BY o.order_date, o.id
    """)
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(rows[0].keys()) if rows else
                            ["order_id", "order_date", "customer", "sku", "product", "quantity", "unit_price", "line_total"])
    writer.writeheader()
    for row in rows:
        writer.writerow({key: (float(value) if isinstance(value, Decimal) else value)
                         for key, value in row.items()})
    response = make_response(output.getvalue())
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = "attachment; filename=retail_orders.csv"
    return response


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)

