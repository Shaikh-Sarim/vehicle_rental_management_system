from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable, Any


@dataclass
class CommandResult:
    successful: bool
    message: str
    value: Any = None


class Command(ABC):
    @abstractmethod
    def execute(self) -> CommandResult:
        pass


class ReceiverCommand(Command):
    def __init__(self, receiver: Callable[[], Any], message: str):
        self.receiver = receiver
        self.message = message

    def execute(self) -> CommandResult:
        try:
            value = self.receiver()
            return CommandResult(True, self.message, value)
        except Exception as exc:
            return CommandResult(False, str(exc))


class CreateBookingCommand(ReceiverCommand):
    pass


class CancelBookingCommand(ReceiverCommand):
    pass


class ProcessVehicleReturnCommand(ReceiverCommand):
    pass


class RegisterVehicleCommand(ReceiverCommand):
    pass


class CommandInvoker:
    def __init__(self):
        self.history: list[dict[str, str]] = []

    def execute(self, command: Command, actor: str) -> CommandResult:
        result = command.execute()
        self.history.append({"actor": actor, "successful": str(result.successful), "message": result.message})
        return result
