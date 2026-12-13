from main import build_shop
from product_factory import SmartphoneFactory, LaptopFactory


def scenario_1():
    print("\n=== 1. Консоль, текст ===")
    shop, _ = build_shop()
    shop.set_logger("console")
    shop.set_format("text")
    phone = shop.add_product(SmartphoneFactory(), "Smartphone", 100, 2, 0.2)
    shop.add_customer(1, "Anna", "Москва")
    shop.create_order(1, [(phone.id, 1)])


def scenario_2():
    print("\n=== 2. Файл, JSON (вывод только в logs.json) ===")
    shop, _ = build_shop()
    laptop = shop.add_product(LaptopFactory(), "Laptop", 999, 3, 2.0)
    shop.set_logger("file", "logs.json")
    shop.set_format("json")
    shop.change_price(laptop.id, 850)
    with open("logs.json", encoding="utf-8") as f:
        print(f.read())


def scenario_3():
    print("\n=== 3. Ошибка и отключение логирования ===")
    shop, _ = build_shop()
    phone = shop.add_product(SmartphoneFactory(), "Smartphone", 100, 5, 0.2)
    shop.add_customer(1, "Anna", "Москва")
    order = shop.create_order(1, [(phone.id, 1)], "courier")
    try:
        shop.ship_order(order.id)            # не оплачен -> ERROR в журнале
    except Exception as e:
        print("Ошибка пользователю:", e)
    shop.set_logger("null")
    shop.cancel_order(order.id)              # отменён, но в журнал ничего не пишется
    shop.set_logger("console")
    shop.statistics()


def scenario_4():
    print("\n=== 4. Смена формата на лету ===")
    shop, _ = build_shop()
    shop.add_product(SmartphoneFactory(), "Smartphone", 100, 1, 0.2)
    shop.set_format("csv")
    shop.list_products()
    shop.set_format("text")
    shop.list_products()


if __name__ == "__main__":
    scenario_1()
    scenario_2()
    scenario_3()
    scenario_4()