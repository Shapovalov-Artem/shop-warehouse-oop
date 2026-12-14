from command_invoker import CommandInvoker
from logging_system.log_event import LogEvent
from logging_commands import SetLoggerCommand, SetFormatCommand
from logging_system.logging_proxy import LoggingProxy
from order_manager import OrderManager
from product_factory import ProductFactory
from shop_mediator import ShopMediator
from warehouse import Warehouse
from warehouse_commands import *
from order_commands import *
from save_load_commands import SaveShopCommand, LoadShopCommand


class ShopFacade:
    def __init__(self, main: Warehouse, reserve: Warehouse, manager: OrderManager,
                 deliveries: dict, discounts: dict, logger: LoggingProxy | None = None):
        self._mediator = ShopMediator(main, reserve, manager, deliveries, discounts)
        self._invoker = CommandInvoker()
        self._logger = logger if logger is not None else LoggingProxy()
        self._observers = []


    def _log(self, level: str, source: str, message: str):
        self._logger.log(LogEvent.create(level, source, message))

    def _run(self, command, action: str):
        """Пишет действие пользователя, выполняет команду, при ошибке пишет ERROR и пробрасывает её."""
        self._log("INFO", "USER", action)
        try:
            return self._invoker.run(command)
        except Exception as e:
            self._log("ERROR", "ERROR", str(e))
            raise

    def _price_of(self, product_id: int):
        try:
            return self._mediator.find_product(product_id).price_value
        except (ValueError, AttributeError):
            return None

    def set_logger(self, logger_type: str, filename: str | None = None):
        command = SetLoggerCommand(self._mediator, self._logger, logger_type, filename)
        return self._run(command, f"set_logger {logger_type}")

    def set_format(self, format_type: str):
        command = SetFormatCommand(self._mediator, self._logger, format_type)
        return self._run(command, f"set_format {format_type}")



    def add_product(self, factory: ProductFactory, name: str, price: int, quantity: int, weight: float):
        command = AddProductCommand(self._mediator, factory, name, price, quantity, weight)
        product = self._run(command, f"add product {name} price={price} quantity={quantity}")
        self._log("INFO", "WAREHOUSE",
                  f"Product {product.name} added to warehouse, stock={product.quantity_value}")
        return product

    def change_price(self, product_id: int, new_price: int):
        old_price = self._price_of(product_id)
        command = ChangePriceCommand(self._mediator, product_id, new_price)
        product = self._run(command, f"change price of product #{product_id} to {new_price}")
        self._log("INFO", "PRICE", f"{product.name}: {old_price} -> {product.price_value}")
        return product

    def change_quantity(self, product_id: int, value: int):
        command = ChangeQuantityCommand(self._mediator, product_id, value)
        product = self._run(command, f"change quantity of product #{product_id} by {value}")
        self._log("INFO", "WAREHOUSE",
                  f"{product.name}: stock changed by {value}, now {product.quantity_value}")
        return product

    def move_product(self, product_id: int, to_reserve=True):
        command = MoveProductCommand(self._mediator, product_id, to_reserve)
        direction = "main -> reserve" if to_reserve else "reserve -> main"
        result = self._run(command, f"move product #{product_id} {direction}")
        self._log("INFO", "WAREHOUSE", f"Product #{product_id} moved {direction}")
        return result

    def remove_product(self, product_id: int):
        command = RemoveProductCommand(self._mediator, product_id)
        result = self._run(command, f"remove product #{product_id}")
        self._log("INFO", "WAREHOUSE", f"Product #{product_id} removed")
        return result



    def add_customer(self, customer_id, name, region):
        command = AddCustomerCommand(self._mediator, customer_id, name, region)
        return self._run(command, f"add customer #{customer_id} {name}")

    def create_order(self, customer_id, items, delivery=None, discounts=()):
        command = CreateOrderCommand(self._mediator, customer_id, items, delivery, discounts)
        return self._run(command, f"create order for customer #{customer_id}, items={items}")

    def confirm_payment(self, order_id):
        command = ConfirmPaymentCommand(self._mediator, order_id)
        return self._run(command, f"confirm payment order #{order_id}")

    def ship_order(self, order_id):
        command = ShipOrderCommand(self._mediator, order_id)
        return self._run(command, f"ship order #{order_id}")

    def cancel_order(self, order_id):
        command = CancelOrderCommand(self._mediator, order_id)
        return self._run(command, f"cancel order #{order_id}")

    def set_delivery(self, order_id, delivery):
        command = SetDeliveryCommand(self._mediator, order_id, delivery)
        return self._run(command, f"set delivery {delivery} for order #{order_id}")

    def apply_discount(self, order_id, discount):
        command = ApplyDiscountCommand(self._mediator, order_id, discount)
        return self._run(command, f"apply discount {discount} to order #{order_id}")

    def confirm_delivery(self, order_id):
        command = ConfirmDeliveryCommand(self._mediator, order_id)
        return self._run(command, f"confirm delivery order #{order_id}")



    def list_products(self):
        self._log("INFO", "USER", "show warehouse")
        for name, warehouse in self._mediator.warehouses():
            stock = ", ".join(f"{p.name}={p.quantity_value}" for p in warehouse)
            self._log("INFO", "WAREHOUSE", f"{name}: {stock or 'empty'}")
        return self._mediator.warehouses()

    def list_orders(self):
        self._log("INFO", "USER", "show orders")
        return self._mediator.orders()

    def statistics(self):
        self._log("INFO", "USER", "status")
        return self._mediator.statistics()

    def settings(self):
        self._log("INFO", "USER", "settings")
        return self._mediator.settings()

    # ---------- сохранение и загрузка ----------
    def create_memento(self):
        return self._mediator.create_memento()

    def restore(self, memento):
        self._mediator.restore(memento)
        self.notify_observers()

    def add_observer(self, callback):
        self._observers.append(callback)

    def notify_observers(self):
        for callback in self._observers:
            callback()

    def save_shop(self, filename: str):
        command = SaveShopCommand(self._mediator, self, filename)
        self._run(command, f"save {filename}")
        self._log("INFO", "SAVE", f"Состояние магазина сохранено в {filename}")

    def load_shop(self, filename: str):
        command = LoadShopCommand(self._mediator, self, filename)
        self._run(command, f"load {filename}")
        self._log("INFO", "LOAD", f"Состояние магазина загружено из {filename}")