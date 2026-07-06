from typing import Callable, Optional

CommandResult = tuple[bool, str]

class CommandRouter:
    def __init__(self):
        self._handlers: list[Callable[[str], Optional[CommandResult]]] = []

    def register(self, handler: Callable[[str], Optional[CommandResult]]):
        self._handlers.append(handler)
        return handler

    def handle(self, user_input: str):
        for handler in self._handlers:
            try:
                result = handler(user_input)
            except Exception as e:
                return False, f"Command error in {handler.__name__}: {e}"

            if result is not None:
                return result

        return None