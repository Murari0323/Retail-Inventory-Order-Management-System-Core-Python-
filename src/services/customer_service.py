from typing import Dict, List, Optional
from src.dao.customer_dao import CustomerDAO
from supabase import Client

class CustomerError(Exception):
    """Custom exception for customer-related business logic errors."""
    pass

class CustomerService:
    """
    Service class containing business logic for managing customers.
    """
    def __init__(self, customer_dao: CustomerDAO, db_client: Client):
        self.customer_dao = customer_dao
        self.db = db_client  # needed to check orders table

    def add_customer(self, name: str, email: str, phone: str, city: Optional[str] = None) -> Dict:
        if self.customer_dao.get_customer_by_email(email):
            raise CustomerError(f"Customer with email '{email}' already exists.")
        return self.customer_dao.create_customer(name, email, phone, city)

    def update_customer(self, cust_id: int, phone: Optional[str] = None, city: Optional[str] = None) -> Dict:
        if not phone and not city:
            raise CustomerError("At least one field (phone or city) must be provided to update.")

        customer = self.customer_dao.get_customer_by_id(cust_id)
        if not customer:
            raise CustomerError(f"Customer with ID {cust_id} not found.")

        fields = {}
        if phone:
            fields["phone"] = phone
        if city:
            fields["city"] = city

        return self.customer_dao.update_customer(cust_id, fields)

    def delete_customer(self, cust_id: int) -> Dict:
        # Check if customer has orders
        orders = self.db.table("orders").select("*").eq("cust_id", cust_id).limit(1).execute()
        if orders.data:
            raise CustomerError("Customer cannot be deleted because they have existing orders.")

        customer = self.customer_dao.get_customer_by_id(cust_id)
        if not customer:
            raise CustomerError(f"Customer with ID {cust_id} not found.")

        return self.customer_dao.delete_customer(cust_id)

    def list_customers(self, limit: int = 100) -> List[Dict]:
        return self.customer_dao.list_customers(limit)

    def search_customers(self, email: Optional[str] = None, city: Optional[str] = None) -> List[Dict]:
        if not email and not city:
            raise CustomerError("You must provide either email or city to search.")
        return self.customer_dao.search_customers(email, city)
