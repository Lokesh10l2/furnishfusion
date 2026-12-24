import json
import uuid
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from ..db import get_db
from ..services.cart_service import clear_cart, get_cart_items
from ..services.notifications import publish_order
orders_bp = Blueprint("orders", __name__)

@orders_bp.route("/checkout", methods=["GET", "POST"])
def checkout():
    user = session.get("user")
    if not user:
        flash("Please sign in before checkout.", "error")
        return redirect(url_for("auth.login"))
    items, total = get_cart_items()
    if not items:
        flash("Your bag is empty.", "error")
        return redirect(url_for("main.home"))
    if request.method == "POST":
        address = request.form.get("address", "").strip()
        if len(address) < 12:
            flash("Please enter your complete delivery address.", "error")
            return render_template("checkout.html", items=items, total=total)
        code = "FF-" + uuid.uuid4().hex[:10].upper()
        detail = [{"product_id":r["product"]["id"],"name":r["product"]["name"],"quantity":r["quantity"],"price":r["product"]["price"]} for r in items]
        order = {"order_code":code,"customer_name":user["name"],"customer_email":user["email"],"address":address,"total":total,"items_json":json.dumps(detail)}
        db = get_db()
        db.execute("INSERT INTO orders(order_code,user_id,customer_name,customer_email,address,total,items_json) VALUES(?,?,?,?,?,?,?)",
                   (code,user["id"],user["name"],user["email"],address,total,order["items_json"]))
        db.commit()
        notification = publish_order(order)
        clear_cart()
        return render_template("order_success.html", order=order, notification=notification)
    return render_template("checkout.html", items=items, total=total)

@orders_bp.get("/my-orders")
def my_orders():
    user = session.get("user")
    if not user:
        flash("Please sign in to view your orders.", "error")
        return redirect(url_for("auth.login"))
    rows = get_db().execute("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC",(user["id"],)).fetchall()
    orders = []
    for row in rows:
        item = dict(row)
        item["items"] = json.loads(item.pop("items_json"))
        orders.append(item)
    return render_template("orders.html", orders=orders)
