# src/services/report_services.py
from collections import Counter
from datetime import datetime, timedelta

class ReportService:
    """
    Service class for generating various reports from orders and payments.
    """
    def __init__(self, db):
        self.db = db

    def top_selling_products(self):
        """
        Returns top 5 selling products based on quantity sold.
        """
        orders = self.db.table("orders").select("*").execute().data
        counter = Counter()
        for order in orders:
            for item in order.get("items", []):
                # Each item is expected to have 'prod_id' and 'qty'
                counter[item["prod_id"]] += item["qty"]

        top = counter.most_common(5)
        return [{"prod_id": pid, "total_sold": qty} for pid, qty in top]

    def total_revenue_last_month(self):
        """
        Returns total revenue from PAID payments in the last month.
        """
        today = datetime.utcnow()
        # Compute start and end of last month
        first_of_this_month = datetime(today.year, today.month, 1)
        last_month_end = first_of_this_month - timedelta(days=1)
        last_month_start = datetime(last_month_end.year, last_month_end.month, 1)

        payments = self.db.table("payments").select("*").execute().data
        total = sum(
            p["amount"]
            for p in payments
            if p["status"] == "PAID" and last_month_start <= datetime.fromisoformat(p["inserted_at"]) < first_of_this_month
        )
        return total

    def orders_per_customer(self):
        """
        Returns a list of customers and their total number of orders.
        """
        orders = self.db.table("orders").select("*").execute().data
        counter = Counter(o["cust_id"] for o in orders)
        return [{"cust_id": cid, "order_count": count} for cid, count in counter.items()]

    def customers_with_more_than_2_orders(self):
        """
        Returns customers who have more than 2 orders.
        """
        orders = self.db.table("orders").select("*").execute().data
        counter = Counter(o["cust_id"] for o in orders)
        return [{"cust_id": cid, "order_count": count} for cid, count in counter.items() if count > 2]
