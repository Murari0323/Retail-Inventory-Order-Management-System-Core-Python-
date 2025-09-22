from typing import Optional, List, Dict
from supabase import Client

class CustomerDAO:
    """
    Data Access Object for handling customer-related database operations.
    """
    def __init__(self, db_client: Client):
        self.db = db_client
        self.table = "customers"

    def create_customer(self, name: str, email: str, phone: str, city: Optional[str] = None) -> Optional[Dict]:
        payload = {"name": name, "email": email, "phone": phone}
        if city:
            payload["city"] = city

        self.db.table(self.table).insert(payload).execute()
        resp = self.db.table(self.table).select("*").eq("email", email).limit(1).execute()
        return resp.data[0] if resp.data else None

    def get_customer_by_id(self, cust_id: int) -> Optional[Dict]:
        resp = self.db.table(self.table).select("*").eq("cust_id", cust_id).limit(1).execute()
        return resp.data[0] if resp.data else None

    def get_customer_by_email(self, email: str) -> Optional[Dict]:
        resp = self.db.table(self.table).select("*").eq("email", email).limit(1).execute()
        return resp.data[0] if resp.data else None

    def update_customer(self, cust_id: int, fields: Dict) -> Optional[Dict]:
        self.db.table(self.table).update(fields).eq("cust_id", cust_id).execute()
        return self.get_customer_by_id(cust_id)

    def delete_customer(self, cust_id: int) -> Optional[Dict]:
        row = self.get_customer_by_id(cust_id)
        if row:
            self.db.table(self.table).delete().eq("cust_id", cust_id).execute()
        return row

    def list_customers(self, limit: int = 100) -> List[Dict]:
        resp = self.db.table(self.table).select("*").order("cust_id", desc=False).limit(limit).execute()
        return resp.data or []

    def search_customers(self, email: Optional[str] = None, city: Optional[str] = None) -> List[Dict]:
        query = self.db.table(self.table).select("*")
        if email:
            query = query.eq("email", email)
        if city:
            query = query.eq("city", city)
        resp = query.execute()
        return resp.data or []
