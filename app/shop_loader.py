import json
from file_validator import FileValidator
from shop_memento import ShopMemento


class ShopLoader:
    @staticmethod
    def load(filename: str) -> ShopMemento:
        FileValidator.validate(filename)              # сначала проверка, потом разбор
        lines = FileValidator.read_lines(filename)
        body = lines[3]
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            raise ValueError("Тело файла не является корректным JSON") from None
        if not isinstance(data, dict):
            raise ValueError("Тело файла должно быть JSON-объектом")
        return ShopMemento(body, int(lines[1]), int(lines[2]))