from typing import Dict, List, Optional
from src.dao.product_dao import ProductDAO

class ProductError(Exception):
    pass

class ProductService:
    def __init__(self, product_dao: ProductDAO):
        self.product_dao = product_dao

    def add_product(self, name: str, sku: str, price: float, stock: int = 0, category: Optional[str] = None) -> Dict:
        if price <= 0:
            raise ProductError("Price must be positive")
        if self.product_dao.get_product_by_sku(sku):
            raise ProductError(f"SKU '{sku}' exists")
        return self.product_dao.create_product(name, sku, price, stock, category)

    def restock_product(self, prod_id: int, delta: int) -> Dict:
        product = self.product_dao.get_product(prod_id)
        if not product:
            raise ProductError("Product not found")
        if delta <= 0:
            raise ProductError("Restock delta must be positive")
        return self.product_dao.update_stock(prod_id, delta)

    def get_low_stock(self, threshold: int = 5) -> List[Dict]:
        products = self.product_dao.list_products(limit=1000)
        return [p for p in products if (p.get("stock") or 0) <= threshold]
