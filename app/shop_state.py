import itertools
from clothing import Jacket, TShirt
from customer import Customer
from electronics import Laptop, Smartphone
from food import Bread, Milk
from order import Order
from order_status import OrderStatus
from price import Price
from product import Product

PRODUCT_CLASSES = {cls.__name__: cls for cls in (Smartphone, Laptop, TShirt, Jacket, Milk, Bread)}
FINISHED = (OrderStatus.Delivered, OrderStatus.Cancelled)


# ---------- проверка типов ----------
def get_int(d: dict, key: str) -> int:
    value = d[key]
    if type(value) is not int:
        raise ValueError(f"Поле «{key}» должно быть целым числом")
    return value


def get_str(d: dict, key: str) -> str:
    value = d[key]
    if not isinstance(value, str):
        raise ValueError(f"Поле «{key}» должно быть строкой")
    return value


def get_number(d: dict, key: str) -> float:
    value = d[key]
    if type(value) not in (int, float):
        raise ValueError(f"Поле «{key}» должно быть числом")
    return float(value)


def get_status(d: dict) -> OrderStatus:
    name = get_str(d, "status")
    if name not in OrderStatus.__members__:
        raise ValueError(f"Неизвестный статус заказа «{name}»")
    return OrderStatus[name]


# ---------- сохранение ----------
def product_to_dict(p: Product) -> dict:
    """Полное описание товара (для позиций заказа: это снимки, их нет в каталоге)."""
    return {"id": p.id, "type": type(p).__name__, "name": p.name, "category": p.category,
            "price": p.price_value, "current_price": p.current_price,
            "quantity": p.quantity_value, "weight": p.weight_value}


def delivery_key(m, delivery):
    if delivery is None:
        return None
    for key, value in m._deliveries.items():
        if value is delivery:
            return key
    raise ValueError("Способ доставки заказа не найден среди настроенных")


def create_state(m) -> dict:
    """m - ShopMediator. Собирает всё состояние магазина в обычные словари и списки."""
    products, stock = [], []
    for warehouse_name, warehouse in m.warehouses():
        for p in warehouse:
            products.append({"id": p.id, "type": type(p).__name__, "name": p.name,
                             "category": p.category, "price": p.price_value,
                             "weight": p.weight_value})
            stock.append({"warehouse": warehouse_name, "product_id": p.id,
                          "quantity": p.quantity_value, "reserved": p.reserved})

    manager = m._manager
    customers = [{"id": c.id, "name": c.name, "region": c.region, "bonus": c.bonus}
                 for c in manager.get_customers()]
    orders = [{"id": o.id, "customer_id": o.customer.id, "status": o.status.name,
               "delivery": delivery_key(m, o.delivery), "discounts": list(o.discount_names),
               "discount_amount": o.discount_amount, "cashback": o.cashback,
               "free_delivery": o.is_free_delivery,
               "items": [product_to_dict(i) for i in o.items]}
              for o in m.orders()]
    discounts = [{"key": key, "name": d.get_name()} for key, d in m._discounts.items()]

    s = m.settings()
    settings = {"max_active_orders": s["max_active_orders"],
                "main_capacity": s["main_capacity"], "reserve_capacity": s["reserve_capacity"]}
    service = {"turnover": manager.get_turnover(),
               "paid": [{"order_id": oid, "amount": a, "bonus": b}
                        for oid, (a, b) in manager._paid.items()],
               "reservations": [{"order_id": oid, "lines": [[pid, qty] for pid, qty in lines]}
                                for oid, lines in m._reservations.items()],
               "next_product_id": Product._next_id}
    return {"products": products, "stock": stock, "customers": customers, "orders": orders,
            "discounts": discounts, "settings": settings, "service": service}


# ---------- восстановление ----------
def make_product(info: dict, quantity: int, reserved: int = 0, current_price: int | None = None):
    cls = PRODUCT_CLASSES.get(get_str(info, "type"))
    if cls is None:
        raise ValueError(f"Неизвестный тип товара «{info['type']}»")
    if not 0 <= reserved <= quantity:
        raise ValueError("Резерв товара не может быть больше остатка")
    p = cls.__new__(cls)                 # не вызываем cls(...), чтобы не тратить новый id
    Product.__init__(p, get_int(info, "id"), get_str(info, "name"), get_str(info, "category"),
                     get_int(info, "price"), quantity, get_number(info, "weight"))
    p._reserved = reserved
    if current_price is not None:
        p._current_price = Price(current_price)
    return p


def build_state(m, data: dict) -> dict:
    """Строит НОВЫЕ объекты, не трогая рабочее состояние. При ошибке бросает исключение."""
    settings = data["settings"]
    max_active = get_int(settings, "max_active_orders")
    capacity = {"main": get_int(settings, "main_capacity"),
                "reserve": get_int(settings, "reserve_capacity")}
    if max_active <= 0 or min(capacity.values()) <= 0:
        raise ValueError("Настройки магазина должны быть положительными")

    for d in data["discounts"]:
        if get_str(d, "key") not in m._discounts:
            raise ValueError(f"Акция «{d['key']}» не поддерживается магазином")

    # каталог и остатки
    catalog = {}
    for item in data["products"]:
        pid = get_int(item, "id")
        if pid in catalog:
            raise ValueError(f"Товар #{pid} повторяется в каталоге")
        catalog[pid] = item
    warehouses = {"main": [], "reserve": []}
    placed = set()
    for rec in data["stock"]:
        name = get_str(rec, "warehouse")
        pid = get_int(rec, "product_id")
        if name not in warehouses:
            raise ValueError(f"Неизвестный склад «{name}»")
        if pid not in catalog or pid in placed:
            raise ValueError(f"Некорректная запись остатка для товара #{pid}")
        placed.add(pid)
        warehouses[name].append(make_product(catalog[pid], get_int(rec, "quantity"),
                                             get_int(rec, "reserved")))
    if len(placed) != len(catalog):
        raise ValueError("У некоторых товаров каталога нет записи об остатке")
    for name, items in warehouses.items():
        if len(items) > capacity[name]:
            raise ValueError(f"Склад «{name}» переполнен")

    # клиенты
    customers = {}
    for c in data["customers"]:
        cid = get_int(c, "id")
        if cid in customers:
            raise ValueError(f"Клиент #{cid} повторяется")
        customer = Customer(cid, get_str(c, "name"), get_str(c, "region"))
        customer.add_bonus(get_int(c, "bonus"))
        customers[cid] = customer

    # заказы
    orders = {}
    all_ids = set(catalog)
    for o in data["orders"]:
        oid = get_int(o, "id")
        customer = customers.get(get_int(o, "customer_id"))
        if oid in orders or customer is None:
            raise ValueError(f"Некорректный заказ #{oid}")
        order = Order(oid, customer)
        order._status = get_status(o)
        key = o["delivery"]
        if key is not None:
            if key not in m._deliveries:
                raise ValueError(f"Способ доставки «{key}» не найден")
            order._delivery = m._deliveries[key]       # напрямую, чтобы не применять скидки/проверки заново
        order._discounts = [n if isinstance(n, str) else get_str({"n": n}, "n")
                            for n in o["discounts"]]
        order._discount_amount = get_int(o, "discount_amount")
        order._cashback = get_int(o, "cashback")
        if type(o["free_delivery"]) is not bool:
            raise ValueError("Поле «free_delivery» должно быть true/false")
        order._free_delivery = o["free_delivery"]
        for item in o["items"]:
            order.add_item(make_product(item, get_int(item, "quantity"), 0,
                                        get_int(item, "current_price")))
            all_ids.add(get_int(item, "id"))
        orders[oid] = order

    # служебные данные
    service = data["service"]
    paid = {}
    for p in service["paid"]:
        oid = get_int(p, "order_id")
        if oid not in orders:
            raise ValueError(f"Оплата относится к неизвестному заказу #{oid}")
        paid[oid] = (get_int(p, "amount"), get_int(p, "bonus"))
    reservations = {}
    for r in service["reservations"]:
        oid = get_int(r, "order_id")
        if oid not in orders:
            raise ValueError(f"Резерв относится к неизвестному заказу #{oid}")
        lines = []
        for pair in r["lines"]:
            if not (isinstance(pair, list) and len(pair) == 2
                    and type(pair[0]) is int and type(pair[1]) is int):
                raise ValueError("Некорректная строка резерва")
            lines.append((pair[0], pair[1]))
        reservations[oid] = lines
    next_product_id = get_int(service, "next_product_id")
    if next_product_id <= max(all_ids, default=0):
        raise ValueError("Некорректный счётчик id товаров")

    return {"warehouses": warehouses, "capacity": capacity, "max_active": max_active,
            "customers": customers, "orders": orders, "turnover": get_int(service, "turnover"),
            "paid": paid, "reservations": reservations, "next_product_id": next_product_id}


def apply_state(m, s: dict):
    """Быстрая замена рабочего состояния на уже проверенное. Здесь ошибок быть не должно."""
    manager = m._manager
    manager.close()                                    # снимаем подписки со старых заказов

    m._main._products = s["warehouses"]["main"]
    m._main._max_size = s["capacity"]["main"]
    m._reserve._products = s["warehouses"]["reserve"]
    m._reserve._max_size = s["capacity"]["reserve"]

    manager._max_active_orders = s["max_active"]
    manager._customers = s["customers"]
    manager._orders = s["orders"]
    manager._turnover = s["turnover"]
    manager._paid = s["paid"]
    manager._order_ids = itertools.count(max(s["orders"], default=0) + 1)
    manager._active_ids = set()
    manager._active_orders = {}
    for order in s["orders"].values():
        if order.status not in FINISHED:               # активные заказы считаем заново
            manager._active_ids.add(order.id)
            cid = order.customer.id
            manager._active_orders[cid] = manager._active_orders.get(cid, 0) + 1
        order.subscribe(manager)                       # подписка один раз

    m._reservations = s["reservations"]
    Product._next_id = s["next_product_id"]


def restore_state(m, data: dict):
    try:
        state = build_state(m, data)
    except KeyError as e:
        raise ValueError(f"В сохранении нет поля {e}") from None
    except (TypeError, AttributeError) as e:
        raise ValueError(f"Некорректная структура сохранения: {e}") from None
    apply_state(m, state)