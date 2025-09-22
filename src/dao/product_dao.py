from typing import Optional, List, Dict
from supabase import Client

class ProductDAO:
    """
    Data Access Object for handling product-related database operations.
    """
    def __init__(self, db_client: Client):  # FIXED
        self.db = db_client
        self.table = "products"

    def create_product(self, name: str, sku: str, price: float, stock: int = 0, category: Optional[str] = None) -> Optional[Dict]:
        """
        Inserts a product and returns the inserted row by its unique SKU.
        """
        payload = {"name": name, "sku": sku, "price": price, "stock": stock}
        if category:
            payload["category"] = category

        # Insert and then fetch the new row
        self.db.table(self.table).insert(payload).execute()
        resp = self.db.table(self.table).select("*").eq("sku", sku).limit(1).execute()
        return resp.data[0] if resp.data else None

    def get_product_by_id(self, prod_id: int) -> Optional[Dict]:
        resp = self.db.table(self.table).select("*").eq("prod_id", prod_id).limit(1).execute()
        return resp.data[0] if resp.data else None

    def get_product_by_sku(self, sku: str) -> Optional[Dict]:
        resp = self.db.table(self.table).select("*").eq("sku", sku).limit(1).execute()
        return resp.data[0] if resp.data else None

    def update_product(self, prod_id: int, fields: Dict) -> Optional[Dict]:
        """
        Updates a product and returns the complete updated row.
        """
        self.db.table(self.table).update(fields).eq("prod_id", prod_id).execute()
        return self.get_product_by_id(prod_id)

    def delete_product(self, prod_id: int) -> Optional[Dict]:
        row = self.get_product_by_id(prod_id)
        if row:
            self.db.table(self.table).delete().eq("prod_id", prod_id).execute()
        return row

    def list_products(self, limit: int = 100, category: Optional[str] = None) -> List[Dict]:
        query = self.db.table(self.table).select("*").order("prod_id", desc=False).limit(limit)
        if category:
            query = query.eq("category", category)
        resp = query.execute()
        return resp.data or []
