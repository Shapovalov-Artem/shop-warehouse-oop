from shop_memento import VERSION, calc_checksum

SIGNATURE = "SHOP_SAVE_V1"


class FileValidator:
    @staticmethod
    def read_lines(filename: str) -> list:
        try:
            with open(filename, "r", encoding="utf-8") as file:
                return file.read().split("\n")
        except (OSError, UnicodeDecodeError) as e:
            raise ValueError(f"Не удалось прочитать файл «{filename}»: {e}") from None

    @staticmethod
    def validate_signature(lines: list):
        if lines[0] != SIGNATURE:
            raise ValueError("Неверная сигнатура файла")

    @staticmethod
    def validate_version(lines: list):
        if len(lines) < 2:
            raise ValueError("Файл обрезан: нет версии")
        try:
            version = int(lines[1])
        except ValueError:
            raise ValueError("Версия формата не является числом") from None
        if version != VERSION:
            raise ValueError(f"Неподдерживаемая версия формата: {version}")

    @staticmethod
    def validate_checksum(lines: list):
        if len(lines) < 4:
            raise ValueError("Файл обрезан: нет данных")
        try:
            expected = int(lines[2])
        except ValueError:
            raise ValueError("Контрольная сумма не является числом") from None
        if calc_checksum(lines[3]) != expected:
            raise ValueError("Контрольная сумма не совпала: файл повреждён")

    @staticmethod
    def validate(filename: str) -> bool:
        """Если с файлом что-то не так, бросает ValueError с причиной."""
        lines = FileValidator.read_lines(filename)
        FileValidator.validate_signature(lines)
        FileValidator.validate_version(lines)
        FileValidator.validate_checksum(lines)
        return True