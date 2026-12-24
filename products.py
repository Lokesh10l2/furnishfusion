from flask import Blueprint, abort, render_template
from ..services.catalog import get_product
products_bp = Blueprint("products", __name__, url_prefix="/products")

@products_bp.get("/<product_id>")
def detail(product_id):
    product = get_product(product_id)
    if not product: abort(404)
    return render_template("product_detail.html", product=product)
