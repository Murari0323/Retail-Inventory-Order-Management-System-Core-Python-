from typing import Optional, Dict
from supabase import Client

class PaymentDAO:
    """
    DAO for payments.
    """
    def __init__(self, db_client: Client):
        self.db = db_client
        self.table = "payments"

    def create_pending_payment(self, order_id: int, amount: float) -> Optional[Dict]:
        payload = {"order_id": order_id, "amount": amount, "status": "PENDING"}
        self.db.table(self.table).insert(payload).execute()
        resp = self.db.table(self.table).select("*").eq("order_id", order_id).limit(1).execute()
        return resp.data[0] if resp.data else None

    def update_payment(self, order_id: int, fields: Dict) -> Optional[Dict]:
        self.db.table(self.table).update(fields).eq("order_id", order_id).execute()
        resp = self.db.table(self.table).select("*").eq("order_id", order_id).limit(1).execute()
        return resp.data[0] if resp.data else None

    def get_payment_by_order(self, order_id: int) -> Optional[Dict]:
        resp = self.db.table(self.table).select("*").eq("order_id", order_id).limit(1).execute()
        return resp.data[0] if resp.data else None
