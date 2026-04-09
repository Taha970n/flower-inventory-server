from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

# ---------------- DATABASE ---------------- #
def get_db():
    return sqlite3.connect("inventory.db")

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            qty INTEGER NOT NULL,
            sold INTEGER NOT NULL,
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


# 📥 GET ALL PRODUCTS
@app.route("/products", methods=["GET"])
def get_products():
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM products")
        rows = cursor.fetchall()
        conn.close()

        products = []
        for row in rows:
            products.append({
                "id": row[0],
                "name": row[1],
                "qty": row[2],
                "sold": row[3],
                "image": row[4]
            })

        return jsonify(products)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ➕ ADD PRODUCT
@app.route("/add", methods=["POST"])
def add_product():
    try:
        data = request.json

        name = data.get("name")
        qty = data.get("qty")
        image = data.get("image", "")

        if not name or qty is None:
            return jsonify({"error": "Missing data"}), 400

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO products (name, qty, sold, image) VALUES (?, ?, ?, ?)",
            (name, qty, 0, image)
        )

        conn.commit()
        conn.close()

        return jsonify({"status": "product added"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# 🛒 SELL PRODUCT
@app.route("/sell", methods=["POST"])
def sell():
    try:
        data = request.json
        product_id = data.get("id")
        amount = data.get("amount")

        if not product_id or not amount:
            return jsonify({"error": "Missing data"}), 400

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT qty, sold FROM products WHERE id=?", (product_id,))
        result = cursor.fetchone()

        if not result:
            return jsonify({"error": "Product not found"}), 404

        qty, sold = result

        if qty < amount:
            return jsonify({"error": "Not enough stock"}), 400

        cursor.execute(
            "UPDATE products SET qty=?, sold=? WHERE id=?",
            (qty - amount, sold + amount, product_id)
        )

        conn.commit()
        conn.close()

        return jsonify({"status": "sale successful"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# 📦 RESTOCK PRODUCT
@app.route("/restock", methods=["POST"])
def restock():
    try:
        data = request.json
        product_id = data.get("id")
        amount = data.get("amount")

        if not product_id or not amount:
            return jsonify({"error": "Missing data"}), 400

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE products SET qty = qty + ? WHERE id=?",
            (amount, product_id)
        )

        conn.commit()
        conn.close()

        return jsonify({"status": "restocked"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ❌ DELETE PRODUCT (ADMIN ONLY)
@app.route("/delete", methods=["POST"])
def delete():
    try:
        data = request.json
        product_id = data.get("id")

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM products WHERE id=?", (product_id,))
        conn.commit()
        conn.close()

        return jsonify({"status": "deleted"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------- RUN ---------------- #
if __name__ == "__main__":
    app.run(debug=True)