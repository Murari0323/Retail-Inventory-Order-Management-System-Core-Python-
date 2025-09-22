from src.dao.payment_dao import PaymentDAO
from src.dao.order_dao import OrderDAO

class PaymentError(Exception):
    pass

class PaymentService:
    """
    Handles payment lifecycle (create, pay, refund).
    """
    def __init__(self, payment_dao: PaymentDAO, order_dao: OrderDAO):
        self.payment_dao = payment_dao
        self.order_dao = order_dao

    def create_pending_payment(self, order_id: int, amount: float):
        return self.payment_dao.create_pending_payment(order_id, amount)

    def process_payment(self, order_id: int, method: str):
        payment = self.payment_dao.get_payment_by_order(order_id)
        if not payment:
            raise PaymentError("Payment record not found.")

        if payment["status"] != "PENDING":
            raise PaymentError("Payment already processed.")

        # Update payment
        updated = self.payment_dao.update_payment(order_id, {"status": "PAID", "method": method})

        # Mark order as completed
        self.order_dao.update_order_status(order_id, "COMPLETED")

        return updated

    def refund_payment(self, order_id: int):
        payment = self.payment_dao.get_payment_by_order(order_id)
        if not payment:
            raise PaymentError("Payment record not found.")

        if payment["status"] != "PAID":
            raise PaymentError("Only PAID payments can be refunded.")

        return self.payment_dao.update_payment(order_id, {"status": "REFUNDED"})
