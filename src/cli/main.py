import argparse
import json
from src.config import config
from src.dao.product_dao import ProductDAO
from src.dao.customer_dao import CustomerDAO
from src.dao.order_dao import OrderDAO
from src.dao.payment_dao import PaymentDAO
from src.services.product_service import ProductService, ProductError
from src.services.customer_service import CustomerService, CustomerError
from src.services.order_service import OrderService, OrderError
from src.services.payment_service import PaymentService, PaymentError
from src.services.report_services import ReportService


class RetailCLI:
    """CLI for Retail Management."""

    def __init__(self):
        db_client = config.get_supabase_client()

        # DAOs
        product_dao = ProductDAO(db_client)
        customer_dao = CustomerDAO(db_client)
        order_dao = OrderDAO(db_client)
        payment_dao = PaymentDAO(db_client)

        # Services
        self.product_service = ProductService(product_dao)
        self.customer_service = CustomerService(customer_dao, db_client)
        self.order_service = OrderService(order_dao, product_dao, customer_dao, payment_dao)
        self.payment_service = PaymentService(payment_dao, self.order_service)
        self.report_service = ReportService(db_client)

    def run(self):
        parser = self._build_parser()
        args = parser.parse_args()
        if not hasattr(args, "func"):
            parser.print_help()
            return
        args.func(args)

    # --- Product Handlers ---
    def _cmd_product_add(self, args):
        try:
            p = self.product_service.add_product(args.name, args.sku, args.price, args.stock, args.category)
            print("✅ Product created successfully:")
            print(json.dumps(p, indent=2, default=str))
        except ProductError as e:
            print(f"❌ Error: {e}")

    def _cmd_product_list(self, args):
        products = self.product_service.product_dao.list_products(limit=100)
        print(json.dumps(products, indent=2, default=str))

    # --- Customer Handlers ---
    def _cmd_customer_add(self, args):
        try:
            c = self.customer_service.add_customer(args.name, args.email, args.phone, args.city)
            print("✅ Customer created successfully:")
            print(json.dumps(c, indent=2, default=str))
        except CustomerError as e:
            print(f"❌ Error: {e}")

    def _cmd_customer_update(self, args):
        try:
            c = self.customer_service.update_customer(args.id, args.phone, args.city)
            print("✅ Customer updated successfully:")
            print(json.dumps(c, indent=2, default=str))
        except CustomerError as e:
            print(f"❌ Error: {e}")

    def _cmd_customer_delete(self, args):
        try:
            c = self.customer_service.delete_customer(args.id)
            print("✅ Customer deleted successfully:")
            print(json.dumps(c, indent=2, default=str))
        except CustomerError as e:
            print(f"❌ Error: {e}")

    def _cmd_customer_list(self, args):
        customers = self.customer_service.list_customers(limit=100)
        print(json.dumps(customers, indent=2, default=str))

    def _cmd_customer_search(self, args):
        try:
            customers = self.customer_service.search_customers(args.email, args.city)
            print(json.dumps(customers, indent=2, default=str))
        except CustomerError as e:
            print(f"❌ Error: {e}")

    # --- Order Handlers ---
    def _cmd_order_create(self, args):
        try:
            items = [{"prod_id": int(it.split(":")[0]), "qty": int(it.split(":")[1])} for it in args.item]
            order = self.order_service.create_order(args.customer, items)
            print("✅ Order created successfully:")
            print(json.dumps(order, indent=2, default=str))
        except OrderError as e:
            print(f"❌ Error: {e}")

    def _cmd_order_get(self, args):
        try:
            order = self.order_service.get_order_details(args.id)
            print(json.dumps(order, indent=2, default=str))
        except OrderError as e:
            print(f"❌ Error: {e}")

    def _cmd_order_list(self, args):
        orders = self.order_service.list_orders_by_customer(args.customer)
        print(json.dumps(orders, indent=2, default=str))

    def _cmd_order_cancel(self, args):
        try:
            o = self.order_service.cancel_order(args.id)
            print("✅ Order cancelled successfully:")
            print(json.dumps(o, indent=2, default=str))
        except OrderError as e:
            print(f"❌ Error: {e}")

    def _cmd_order_complete(self, args):
        try:
            o = self.order_service.complete_order(args.id)
            print("✅ Order completed successfully:")
            print(json.dumps(o, indent=2, default=str))
        except OrderError as e:
            print(f"❌ Error: {e}")

    # --- Payment Handlers ---
    def _cmd_payment_process(self, args):
        try:
            p = self.payment_service.process_payment(args.order, args.method)
            print("✅ Payment processed successfully:")
            print(json.dumps(p, indent=2, default=str))
        except PaymentError as e:
            print(f"❌ Error: {e}")

    def _cmd_payment_refund(self, args):
        try:
            p = self.payment_service.refund_payment(args.order)
            print("✅ Payment refunded successfully:")
            print(json.dumps(p, indent=2, default=str))
        except PaymentError as e:
            print(f"❌ Error: {e}")

    # --- Report Handlers ---
    def _cmd_report_top_products(self, args):
        data = self.report_service.top_selling_products()
        print(json.dumps(data, indent=2, default=str))

    def _cmd_report_revenue(self, args):
        revenue = self.report_service.total_revenue_last_month()
        print(f"💰 Total revenue last month: {revenue}")

    def _cmd_report_orders_per_customer(self, args):
        data = self.report_service.orders_per_customer()
        print(json.dumps(data, indent=2, default=str))

    def _cmd_report_frequent_customers(self, args):
        data = self.report_service.customers_with_more_than_2_orders()
        print(json.dumps(data, indent=2, default=str))

    # --- Argument Parser ---
    def _build_parser(self):
        parser = argparse.ArgumentParser(prog="retail-cli", description="Retail CLI")
        sub = parser.add_subparsers(dest="cmd", help="Available commands")

        # Product
        p_prod = sub.add_parser("product", help="Manage products")
        pprod_sub = p_prod.add_subparsers(dest="action", required=True)
        addp = pprod_sub.add_parser("add", help="Add product")
        addp.add_argument("--name", required=True)
        addp.add_argument("--sku", required=True)
        addp.add_argument("--price", type=float, required=True)
        addp.add_argument("--stock", type=int, default=0)
        addp.add_argument("--category")
        addp.set_defaults(func=self._cmd_product_add)
        listp = pprod_sub.add_parser("list", help="List products")
        listp.set_defaults(func=self._cmd_product_list)

        # Customer
        p_cust = sub.add_parser("customer", help="Manage customers")
        pcust_sub = p_cust.add_subparsers(dest="action", required=True)
        addc = pcust_sub.add_parser("add", help="Add customer")
        addc.add_argument("--name", required=True)
        addc.add_argument("--email", required=True)
        addc.add_argument("--phone", required=True)
        addc.add_argument("--city")
        addc.set_defaults(func=self._cmd_customer_add)
        updatec = pcust_sub.add_parser("update", help="Update customer")
        updatec.add_argument("--id", type=int, required=True)
        updatec.add_argument("--phone")
        updatec.add_argument("--city")
        updatec.set_defaults(func=self._cmd_customer_update)
        deletec = pcust_sub.add_parser("delete", help="Delete customer")
        deletec.add_argument("--id", type=int, required=True)
        deletec.set_defaults(func=self._cmd_customer_delete)
        listc = pcust_sub.add_parser("list", help="List customers")
        listc.set_defaults(func=self._cmd_customer_list)
        searchc = pcust_sub.add_parser("search", help="Search customers")
        searchc.add_argument("--email")
        searchc.add_argument("--city")
        searchc.set_defaults(func=self._cmd_customer_search)

        # Order
        p_order = sub.add_parser("order", help="Manage orders")
        porder_sub = p_order.add_subparsers(dest="action", required=True)
        createo = porder_sub.add_parser("create", help="Create order")
        createo.add_argument("--customer", type=int, required=True)
        createo.add_argument("--item", required=True, nargs="+", help="prod_id:qty")
        createo.set_defaults(func=self._cmd_order_create)
        geto = porder_sub.add_parser("get", help="Get order")
        geto.add_argument("--id", type=int, required=True)
        geto.set_defaults(func=self._cmd_order_get)
        listo = porder_sub.add_parser("list", help="List orders")
        listo.add_argument("--customer", type=int, required=True)
        listo.set_defaults(func=self._cmd_order_list)
        cancelo = porder_sub.add_parser("cancel", help="Cancel order")
        cancelo.add_argument("--id", type=int, required=True)
        cancelo.set_defaults(func=self._cmd_order_cancel)
        completeo = porder_sub.add_parser("complete", help="Complete order")
        completeo.add_argument("--id", type=int, required=True)
        completeo.set_defaults(func=self._cmd_order_complete)

        # Payment
        p_pay = sub.add_parser("payment", help="Payments")
        ppay_sub = p_pay.add_subparsers(dest="action", required=True)
        payproc = ppay_sub.add_parser("process", help="Process payment")
        payproc.add_argument("--order", type=int, required=True)
        payproc.add_argument("--method", required=True, choices=["Cash", "Card", "UPI"])
        payproc.set_defaults(func=self._cmd_payment_process)
        payref = ppay_sub.add_parser("refund", help="Refund payment")
        payref.add_argument("--order", type=int, required=True)
        payref.set_defaults(func=self._cmd_payment_refund)

        # Report
        p_rep = sub.add_parser("report", help="Reports")
        prep_sub = p_rep.add_subparsers(dest="action", required=True)
        top = prep_sub.add_parser("top-products")
        top.set_defaults(func=self._cmd_report_top_products)
        rev = prep_sub.add_parser("revenue")
        rev.set_defaults(func=self._cmd_report_revenue)
        opc = prep_sub.add_parser("orders-per-customer")
        opc.set_defaults(func=self._cmd_report_orders_per_customer)
        freq = prep_sub.add_parser("frequent-customers")
        freq.set_defaults(func=self._cmd_report_frequent_customers)

        return parser


def main():
    cli = RetailCLI()
    cli.run()


if __name__ == "__main__":
    main()
