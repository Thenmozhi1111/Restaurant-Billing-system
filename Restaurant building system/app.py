from flask import Flask, render_template, request, redirect
import mysql.connector
from datetime import datetime

app = Flask(__name__)

# DB Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",          # use your DB username
    password="Thenu",          # your DB password
    database="RestaurantDB"
)
cursor = db.cursor(dictionary=True)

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
    cursor.execute("SELECT * FROM Menu")
    items = cursor.fetchall()
    return render_template('menu.html', menu_items=items)

@app.route('/order', methods=['POST'])
def order():
    customer_name = (request.form.get('name') or '').strip()
    customer_phone = (request.form.get('phone') or '').strip()
    raw_table_id = request.form.get('table_id', '').strip()
    selected_items = request.form.getlist('item')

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

    # Save customer
    cursor.execute("INSERT INTO Customer (name, phone) VALUES (%s, %s)", (customer_name, customer_phone))
    customer_id = cursor.lastrowid
    
    # Create order
    cursor.execute("INSERT INTO Orders (table_id) VALUES (%s)", (table_id,))
    order_id = cursor.lastrowid
    
    # Add selected items
    for item_id, quantity in order_items:
        cursor.execute("INSERT INTO OrderItems (order_id, item_id, quantity) VALUES (%s, %s, %s)", 
                       (order_id, item_id, quantity))
    
    # Add payment
    cursor.execute("INSERT INTO Payment (order_id, customer_id, amount, payment_method) VALUES (%s, %s, %s, %s)",
                   (order_id, customer_id, total_amount, "Cash"))

    db.commit()

    return render_template("bill.html", amount=total_amount, order_id=order_id, customer_name=customer_name)

if __name__ == '__main__':
    app.run(debug=True)
