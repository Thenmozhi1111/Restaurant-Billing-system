import os

from dotenv import load_dotenv
from flask import Flask, current_app, render_template, request
import mysql.connector

load_dotenv()
app = Flask(__name__, template_folder="Templates")


def get_db_connection():
    required_settings = ("DB_HOST", "DB_USER", "DB_NAME")
    missing_settings = [name for name in required_settings if not os.environ.get(name)]
    if missing_settings:
        raise RuntimeError("Database environment variables are not configured.")

    return mysql.connector.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ["DB_USER"],
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ["DB_NAME"],
        connection_timeout=5,
    )


def database_unavailable():
    return (
        "The restaurant database is unavailable. Configure DB_HOST, DB_PORT, "
        "DB_USER, DB_PASSWORD, and DB_NAME for this deployment.",
        503,
    )

@app.route('/')
def home():
    return render_template('rbs.html')
@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/menus')
def menus():
    return render_template('menus.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/menu', methods=['GET'])
def menu():
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Menu")
        items = cursor.fetchall()
        return render_template('menu.html', menu_items=items)
    except (RuntimeError, ValueError, mysql.connector.Error):
        current_app.logger.exception("Unable to load the restaurant menu.")
        return database_unavailable()
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()

@app.route('/order', methods=['POST'])
def order():
    customer_name = (request.form.get('name') or '').strip()
    customer_phone = (request.form.get('phone') or '').strip()
    raw_table_id = request.form.get('table_id', '').strip()
    selected_items = request.form.getlist('item')

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        def invalid_order(message):
            cursor.execute("SELECT * FROM Menu")
            return render_template("menu.html", menu_items=cursor.fetchall(), error=message)

        if not customer_name or not customer_phone or not raw_table_id:
            return invalid_order("Please enter your name, phone number, and table ID.")
        if not selected_items:
            return invalid_order("Please select at least one food item.")

        try:
            table_id = int(raw_table_id)
        except ValueError:
            return invalid_order("Please choose a valid table ID.")

        cursor.execute("SELECT table_id FROM Tables WHERE table_id = %s", (table_id,))
        if not cursor.fetchone():
            return invalid_order("That table is not available. Please choose a listed table.")

        order_items = []
        total_amount = 0
        for raw_item_id in selected_items:
            try:
                item_id = int(raw_item_id)
                quantity = int(request.form.get(f"quantity_{raw_item_id}", ""))
            except ValueError:
                return invalid_order("Please enter a valid quantity for each selected item.")

            if quantity < 1 or quantity > 999:
                return invalid_order("Quantities must be between 1 and 999.")

            cursor.execute("SELECT price FROM Menu WHERE item_id = %s", (item_id,))
            menu_item = cursor.fetchone()
            if not menu_item:
                return invalid_order("One of the selected menu items is no longer available.")

            total_amount += menu_item['price'] * quantity
            order_items.append((item_id, quantity))

        cursor.execute("INSERT INTO Customer (name, phone) VALUES (%s, %s)", (customer_name, customer_phone))
        customer_id = cursor.lastrowid
        cursor.execute("INSERT INTO Orders (table_id) VALUES (%s)", (table_id,))
        order_id = cursor.lastrowid

        for item_id, quantity in order_items:
            cursor.execute(
                "INSERT INTO OrderItems (order_id, item_id, quantity) VALUES (%s, %s, %s)",
                (order_id, item_id, quantity),
            )

        cursor.execute(
            "INSERT INTO Payment (order_id, customer_id, amount, payment_method) VALUES (%s, %s, %s, %s)",
            (order_id, customer_id, total_amount, "Cash"),
        )
        connection.commit()
        return render_template("bill.html", amount=total_amount, order_id=order_id, customer_name=customer_name)
    except (RuntimeError, ValueError, mysql.connector.Error):
        if connection is not None:
            connection.rollback()
        current_app.logger.exception("Unable to process the restaurant order.")
        return database_unavailable()
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()

if __name__ == '__main__':
    app.run(debug=True)
