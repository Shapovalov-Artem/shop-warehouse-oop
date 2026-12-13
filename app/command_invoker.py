from command import Command

class CommandInvoker:
    def run(self, command: Command):
        return command.execute()