from flask import session
from .catalog import get_product

def get_cart():
    return session.get("cart", {})

def get_cart_items():
    rows, total = [], 0
    for product_id, raw_qty in get_cart().items():
        product = get_product(product_id)
        if product:
            qty = max(1, min(int(raw_qty), 20))
            subtotal = product["price"] * qty
            rows.append({"product": product, "quantity": qty, "subtotal": subtotal})
            total += subtotal
    return rows, total

def get_cart_count():
    return sum(int(q) for q in get_cart().values())

def add_item(product_id):
    cart = dict(get_cart())
    cart[product_id] = min(int(cart.get(product_id, 0)) + 1, 20)
    session["cart"] = cart

def update_items(form):
    cart = dict(get_cart())
    for product_id in list(cart):
        try: qty = int(form.get(product_id, 0))
        except (TypeError, ValueError): qty = 0
        if qty <= 0: cart.pop(product_id, None)
        else: cart[product_id] = min(qty, 20)
    session["cart"] = cart

def clear_cart():
    session["cart"] = {}
