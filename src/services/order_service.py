from src.dao.order_dao import OrderDAO
from src.dao.product_dao import ProductDAO
from src.dao.customer_dao import CustomerDAO
from src.dao.payment_dao import PaymentDAO

class OrderError(Exception):
    pass

class OrderService:
    def __init__(self, order_dao: OrderDAO, product_dao: ProductDAO, customer_dao: CustomerDAO, payment_dao: PaymentDAO):
        self.order_dao = order_dao
        self.product_dao = product_dao
        self.customer_dao = customer_dao
        self.payment_dao = payment_dao

    def create_order(self, customer_id, items):
        # Check customer exists
        customer = self.customer_dao.get_customer(customer_id)
        if not customer:
            raise OrderError("Customer not found")

        # Check product stock
        for item in items:
            prod = self.product_dao.get_product(item["prod_id"])
            if not prod:
                raise OrderError(f"Product {item['prod_id']} not found")
            if prod["stock"] < item["qty"]:
                raise OrderError(f"Insufficient stock for product {prod['name']}")

        # Create order
        order = self.order_dao.create_order(customer_id, items)

        # Deduct stock
        for item in items:
            self.product_dao.update_stock(item["prod_id"], -item["qty"])

        # Create pending payment
        total_amount = sum([self.product_dao.get_product(it["prod_id"])["price"] * it["qty"] for it in items])
        self.payment_dao.create_pending_payment(order["id"], total_amount)

        return order

    def get_order_details(self, order_id):
        order = self.order_dao.get_order(order_id)
        if not order:
            raise OrderError("Order not found")
        return order

    def list_orders_by_customer(self, customer_id):
        return self.order_dao.list_orders_by_customer(customer_id)

    def cancel_order(self, order_id):
        order = self.get_order_details(order_id)
        if order["status"] != "PENDING":
            raise OrderError("Only pending orders can be cancelled")
        self.order_dao.update_status(order_id, "CANCELLED")

        # Refund payment if exists
        self.payment_dao.refund_payment(order_id)
        return self.get_order_details(order_id)

    def complete_order(self, order_id):
        order = self.get_order_details(order_id)
        self.order_dao.update_status(order_id, "COMPLETED")
        return self.get_order_details(order_id)
