import os
from file_validator import SIGNATURE


class ShopSaver:
    @staticmethod
    def save(system, filename: str):
        memento = system.create_memento()
        text = f"{SIGNATURE}\n{memento.version}\n{memento.checksum}\n{memento.body}\n"
        tmp = filename + ".tmp"      # пишем во временный файл, чтобы не испортить старое сохранение
        try:
            with open(tmp, "w", encoding="utf-8", newline="\n") as file:
                file.write(text)
            os.replace(tmp, filename)
        except OSError as e:
            raise ValueError(f"Не удалось сохранить файл: {e}") from None