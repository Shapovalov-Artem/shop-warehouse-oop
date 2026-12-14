import json
import zlib

VERSION = 1


def calc_checksum(body: str) -> int:
    return zlib.crc32(body.encode("utf-8"))


class ShopMemento:
    def __init__(self, body: str, version: int = VERSION, checksum: int | None = None):
        self._body = body
        self._version = version
        self._checksum = checksum if checksum is not None else calc_checksum(body)

    @classmethod
    def from_data(cls, data: dict) -> "ShopMemento":
        body = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        return cls(body)

    @property
    def body(self) -> str: return self._body
    @property
    def version(self) -> int: return self._version
    @property
    def checksum(self) -> int: return self._checksum

    @property
    def data(self) -> dict:
        return json.loads(self._body)      # каждый раз новая копия данных

    @property
    def products_data(self): return self.data["products"]
    @property
    def warehouse_stock(self): return self.data["stock"]
    @property
    def orders_data(self): return self.data["orders"]
    @property
    def active_discounts(self): return self.data["discounts"]
    @property
    def shop_settings(self): return self.data["settings"]