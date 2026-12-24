import json
from pathlib import Path
CATALOG = Path(__file__).resolve().parents[2] / "json" / "products.json"

def all_products():
    with CATALOG.open(encoding="utf-8") as file:
        return json.load(file)

def get_product(product_id):
    return next((p for p in all_products() if p["id"] == product_id), None)

def categories():
    return sorted({p["category"] for p in all_products()})
