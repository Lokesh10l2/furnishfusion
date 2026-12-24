import os
import uuid
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key-before-deployment")

AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
USERS_TABLE = os.getenv("USERS_TABLE", "FurnishFusionUsers")
PRODUCTS_TABLE = os.getenv("PRODUCTS_TABLE", "FurnishFusionProducts")
ORDERS_TABLE = os.getenv("ORDERS_TABLE", "FurnishFusionOrders")
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN", "")
SES_SENDER_EMAIL = os.getenv("SES_SENDER_EMAIL", "")

# Demo products are used when AWS is not configured or tables are unavailable.
DEMO_PRODUCTS = [
    {"id": "p1", "name": "Modern Sofa", "category": "Living Room", "price": 24999, "description": "Comfortable three-seater sofa with a modern finish.", "emoji": "🛋️"},
    {"id": "p2", "name": "Wooden Dining Table", "category": "Dining", "price": 18999, "description": "Elegant dining table for family meals.", "emoji": "🪑"},
    {"id": "p3", "name": "Queen Size Bed", "category": "Bedroom", "price": 32999, "description": "Sturdy bed frame with a minimalist design.", "emoji": "🛏️"},
    {"id": "p4", "name": "Study Desk", "category": "Office", "price": 7999, "description": "Practical desk for study and work.", "emoji": "🖥️"},
    {"id": "p5", "name": "Accent Chair", "category": "Living Room", "price": 5999, "description": "A stylish accent chair for your home.", "emoji": "💺"},
    {"id": "p6", "name": "Bookshelf", "category": "Storage", "price": 8999, "description": "Space-saving bookshelf with multiple shelves.", "emoji": "📚"},
]

def dynamodb_resource():
    """Return DynamoDB resource when AWS credentials are available."""
    return boto3.resource("dynamodb", region_name=AWS_REGION)

def get_products():
    if os.getenv("USE_AWS", "false").lower() != "true":
        return DEMO_PRODUCTS
    try:
        table = dynamodb_resource().Table(PRODUCTS_TABLE)
        response = table.scan()
        items = response.get("Items", [])
        return items or DEMO_PRODUCTS
    except (BotoCoreError, ClientError) as exc:
        app.logger.warning("Could not load DynamoDB products: %s", exc)
        return DEMO_PRODUCTS

def find_user(email):
    if os.getenv("USE_AWS", "false").lower() != "true":
        return session.get("_demo_users", {}).get(email)
    try:
        response = dynamodb_resource().Table(USERS_TABLE).get_item(Key={"email": email})
        return response.get("Item")
    except (BotoCoreError, ClientError) as exc:
        app.logger.error("DynamoDB user lookup failed: %s", exc)
        return None

def save_user(user):
    if os.getenv("USE_AWS", "false").lower() != "true":
        users = session.get("_demo_users", {})
        users[user["email"]] = user
        session["_demo_users"] = users
        return True
    try:
        dynamodb_resource().Table(USERS_TABLE).put_item(Item=user)
        return True
    except (BotoCoreError, ClientError) as exc:
        app.logger.error("DynamoDB user save failed: %s", exc)
        return False

def save_order(order):
    if os.getenv("USE_AWS", "false").lower() != "true":
        orders = session.get("_demo_orders", [])
        orders.append(order)
        session["_demo_orders"] = orders
        return True
    try:
        dynamodb_resource().Table(ORDERS_TABLE).put_item(Item=order)
        return True
    except (BotoCoreError, ClientError) as exc:
        app.logger.error("DynamoDB order save failed: %s", exc)
        return False

def send_order_notifications(order):
    """Publish an SNS event and optionally send a customer confirmation through SES."""
    if os.getenv("USE_AWS", "false").lower() != "true":
        app.logger.info("Demo order notification: %s", order["order_id"])
        return
    try:
        if SNS_TOPIC_ARN:
            sns = boto3.client("sns", region_name=AWS_REGION)
            sns.publish(
                TopicArn=SNS_TOPIC_ARN,
                Subject="FurnishFusion - New order",
                Message=f"Order {order['order_id']} placed by {order['customer_email']}. Total: Rs. {order['total']}"
            )
        if SES_SENDER_EMAIL and order.get("customer_email"):
            ses = boto3.client("ses", region_name=AWS_REGION)
            ses.send_email(
                Source=SES_SENDER_EMAIL,
                Destination={"ToAddresses": [order["customer_email"]]},
                Message={
                    "Subject": {"Data": f"Your FurnishFusion order {order['order_id']}"},
                    "Body": {"Text": {"Data": (
                        f"Hello {order['customer_name']},\n\n"
                        f"Your order has been received.\nOrder ID: {order['order_id']}\n"
                        f"Total: Rs. {order['total']}\n\nThank you for shopping with FurnishFusion."
                    )}}
                }
            )
    except (BotoCoreError, ClientError) as exc:
        app.logger.error("Notification delivery failed: %s", exc)

@app.context_processor
def inject_cart_count():
    return {"cart_count": sum(session.get("cart", {}).values())}

@app.route("/")
def index():
    products = get_products()
    query = request.args.get("q", "").strip().lower()
    category = request.args.get("category", "").strip()
    if query:
        products = [p for p in products if query in str(p.get("name", "")).lower() or query in str(p.get("description", "")).lower()]
    if category:
        products = [p for p in products if p.get("category") == category]
    categories = sorted({p.get("category", "Other") for p in get_products()})
    return render_template("index.html", products=products, categories=categories, query=request.args.get("q", ""), selected_category=category)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 6:
            flash("Enter your name and email. Password must be at least 6 characters.", "error")
        elif find_user(email):
            flash("An account with this email already exists.", "error")
        else:
            user = {"email": email, "name": name, "password_hash": generate_password_hash(password)}
            if save_user(user):
                session["user"] = {"email": email, "name": name}
                flash("Account created successfully.", "success")
                return redirect(url_for("index"))
            flash("Could not create account. Check your AWS configuration.", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = find_user(email)
        if user and check_password_hash(user.get("password_hash", ""), request.form.get("password", "")):
            session["user"] = {"email": user["email"], "name": user.get("name", "Customer")}
            flash("Welcome back!", "success")
            return redirect(url_for("index"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))

@app.route("/cart")
def cart():
    cart_data = session.get("cart", {})
    products = {str(p["id"]): p for p in get_products()}
    items, total = [], 0
    for product_id, quantity in cart_data.items():
        product = products.get(str(product_id))
        if product:
            subtotal = int(product["price"]) * int(quantity)
            items.append({"product": product, "quantity": int(quantity), "subtotal": subtotal})
            total += subtotal
    return render_template("cart.html", items=items, total=total)

@app.route("/cart/add/<product_id>", methods=["POST"])
def add_to_cart(product_id):
    product_ids = {str(p["id"]) for p in get_products()}
    if product_id not in product_ids:
        flash("Product not found.", "error")
        return redirect(url_for("index"))
    cart_data = session.get("cart", {})
    cart_data[product_id] = cart_data.get(product_id, 0) + 1
    session["cart"] = cart_data
    flash("Product added to cart.", "success")
    return redirect(request.referrer or url_for("index"))

@app.route("/cart/update", methods=["POST"])
def update_cart():
    cart_data = session.get("cart", {})
    for product_id in list(cart_data):
        try:
            quantity = int(request.form.get(product_id, 0))
            if quantity <= 0:
                cart_data.pop(product_id, None)
            else:
                cart_data[product_id] = min(quantity, 20)
        except ValueError:
            continue
    session["cart"] = cart_data
    flash("Cart updated.", "success")
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if not session.get("user"):
        flash("Please log in before checkout.", "error")
        return redirect(url_for("login"))
    cart_data = session.get("cart", {})
    products = {str(p["id"]): p for p in get_products()}
    items, total = [], 0
    for product_id, quantity in cart_data.items():
        product = products.get(str(product_id))
        if product:
            subtotal = int(product["price"]) * int(quantity)
            items.append({"product_id": product_id, "name": product["name"], "quantity": int(quantity), "price": int(product["price"]), "subtotal": subtotal})
            total += subtotal
    if not items:
        flash("Your cart is empty.", "error")
        return redirect(url_for("index"))
    if request.method == "POST":
        order = {
            "order_id": "FF-" + uuid.uuid4().hex[:10].upper(),
            "customer_email": session["user"]["email"],
            "customer_name": session["user"]["name"],
            "items": items,
            "total": total,
            "status": "Confirmed",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        if save_order(order):
            send_order_notifications(order)
            session["cart"] = {}
            return render_template("order_success.html", order=order)
        flash("Order could not be saved. Please try again.", "error")
    return render_template("checkout.html", items=items, total=total)

@app.route("/health")
def health():
    return {"status": "ok", "application": "FurnishFusion"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
