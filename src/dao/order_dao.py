from typing import List, Dict, Optional
from supabase import Client

class OrderDAO:
    """
    DAO for orders and order items.
    """
    def __init__(self, db_client: Client):
        self.db = db_client
        self.orders_table = "orders"
        self.items_table = "order_items"

    def create_order(self, cust_id: int, total_amount: float) -> Optional[Dict]:
        payload = {"cust_id": cust_id, "total_amount": total_amount, "status": "PLACED"}
        self.db.table(self.orders_table).insert(payload).execute()
        resp = self.db.table(self.orders_table).select("*").order("order_id", desc=True).limit(1).execute()
        return resp.data[0] if resp.data else None

    def add_order_item(self, order_id: int, prod_id: int, qty: int, price: float) -> Optional[Dict]:
        payload = {"order_id": order_id, "prod_id": prod_id, "quantity": qty, "price": price}
        self.db.table(self.items_table).insert(payload).execute()
        resp = self.db.table(self.items_table).select("*").order("item_id", desc=True).limit(1).execute()
        return resp.data[0] if resp.data else None

    def get_order(self, order_id: int) -> Optional[Dict]:
        resp = self.db.table(self.orders_table).select("*").eq("order_id", order_id).limit(1).execute()
        return resp.data[0] if resp.data else None

    def get_order_items(self, order_id: int) -> List[Dict]:
        resp = self.db.table(self.items_table).select("*").eq("order_id", order_id).execute()
        return resp.data or []

    def list_orders_by_customer(self, cust_id: int) -> List[Dict]:
        resp = self.db.table(self.orders_table).select("*").eq("cust_id", cust_id).order("order_date", desc=True).execute()
        return resp.data or []

    def update_order_status(self, order_id: int, status: str) -> Optional[Dict]:
        self.db.table(self.orders_table).update({"status": status}).eq("order_id", order_id).execute()
        return self.get_order(order_id)
