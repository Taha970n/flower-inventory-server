from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

# ---------------- DATABASE ---------------- #
def get_db():
    conn = sqlite3.connect("inventory.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            qty INTEGER,
            sold INTEGER,
            image TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- ROUTES ---------------- #

@app.route("/")
def home():
    return "Flower Inventory API Running"


# GET ALL PRODUCTS
@app.route("/products", methods=["GET"])
def get_products():
    conn = get_db()
    products = conn.execute("SELECT * FROM products").fetchall()
    conn.close()

    return jsonify([dict(row) for row in products])


# ADD PRODUCT
@app.route("/add", methods=["POST"])
def add_product():
    data = request.json

    conn = get_db()
    conn.execute(
        "INSERT INTO products (name, qty, sold, image) VALUES (?, ?, ?, ?)",
        (data["name"], data["qty"], 0, data.get("image", ""))
    )
    conn.commit()
    conn.close()

    return jsonify({"status": "added"})


# SELL PRODUCT
@app.route("/sell", methods=["POST"])
def sell():
    data = request.json

    conn = get_db()
    product = conn.execute(
        "SELECT * FROM products WHERE id=?",
        (data["id"],)
    ).fetchone()

    if not product:
        return jsonify({"error": "Not found"}), 404

    if product["qty"] < data["amount"]:
        return jsonify({"error": "Not enough stock"}), 400

    conn.execute(
        "UPDATE products SET qty=?, sold=? WHERE id=?",
        (product["qty"] - data["amount"], product["sold"] + data["amount"], data["id"])
    )

    conn.commit()
    conn.close()

    return jsonify({"status": "sold"})


# RESTOCK
@app.route("/restock", methods=["POST"])
def restock():
    data = request.json

    conn = get_db()
    conn.execute(
        "UPDATE products SET qty = qty + ? WHERE id=?",
        (data["amount"], data["id"])
    )

    conn.commit()
    conn.close()

    return jsonify({"status": "restocked"})


# DELETE
@app.route("/delete", methods=["POST"])
def delete():
    data = request.json

    conn = get_db()
    conn.execute("DELETE FROM products WHERE id=?", (data["id"],))
    conn.commit()
    conn.close()

    return jsonify({"status": "deleted"})


if __name__ == "__main__":
    app.run(debug=True)