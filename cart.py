from flask import Blueprint, flash, redirect, render_template, request, url_for
from ..services.cart_service import add_item, get_cart_items, update_items
from ..services.catalog import get_product
cart_bp = Blueprint("cart", __name__, url_prefix="/cart")

@cart_bp.get("/")
def view():
    items, total = get_cart_items()
    return render_template("cart.html", items=items, total=total)

@cart_bp.post("/add/<product_id>")
def add(product_id):
    if not get_product(product_id): flash("That product could not be found.", "error")
    else:
        add_item(product_id)
        flash("Added to your bag.", "success")
    return redirect(request.referrer or url_for("main.home"))

@cart_bp.post("/update")
def update():
    update_items(request.form)
    flash("Your bag has been updated.", "success")
    return redirect(url_for("cart.view"))
