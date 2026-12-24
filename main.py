from flask import Blueprint, render_template, request
from ..services.catalog import all_products, categories
main_bp = Blueprint("main", __name__)

@main_bp.get("/")
def home():
    products = all_products()
    query = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    sort = request.args.get("sort", "featured")
    if query:
        q = query.casefold()
        products = [p for p in products if q in p["name"].casefold() or q in p["description"].casefold()]
    if category:
        products = [p for p in products if p["category"] == category]
    if sort == "price_low": products.sort(key=lambda p: p["price"])
    if sort == "price_high": products.sort(key=lambda p: p["price"], reverse=True)
    return render_template("index.html", products=products, categories=categories(), query=query, selected_category=category, selected_sort=sort)
