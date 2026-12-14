import os
from command import Command
from handler import Handler, Context, build_chain
from shop_loader import ShopLoader
from shop_saver import ShopSaver


class SaveShopHandler(Handler):
    """Проверяет команду save <filename>."""
    def _check(self, ctx: Context):
        name = ctx.data["filename"]
        if not name or not name.strip():
            raise ValueError("Укажите имя файла: save <filename>")


class LoadShopHandler(Handler):
    """Проверяет команду load <filename>."""
    def _check(self, ctx: Context):
        name = ctx.data["filename"]
        if not name or not name.strip():
            raise ValueError("Укажите имя файла: load <filename>")
        if not os.path.isfile(name):
            raise ValueError(f"Файл «{name}» не найден")


class SaveShopCommand(Command):
    def __init__(self, mediator, system, filename: str):
        self._mediator, self._system, self._filename = mediator, system, filename.strip()

    def execute(self):
        ctx = Context(self._mediator, filename=self._filename)
        build_chain(SaveShopHandler()).handle(ctx)
        ShopSaver.save(self._system, self._filename)


class LoadShopCommand(Command):
    def __init__(self, mediator, system, filename: str):
        self._mediator, self._system, self._filename = mediator, system, filename.strip()

    def execute(self):
        ctx = Context(self._mediator, filename=self._filename)
        build_chain(LoadShopHandler()).handle(ctx)
        memento = ShopLoader.load(self._filename)      # проверка файла внутри
        self._system.restore(memento)                  # замена состояния только если всё прошло