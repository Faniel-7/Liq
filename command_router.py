
from typing import Callable, Optional

CommandResult = tuple[bool, str]
CommandHandler = Callable[[str], Optional[CommandResult]]


class CommandRouter:
    def __init__(self):
        self._handlers: list[CommandHandler] = []

    def register(self, handler: CommandHandler):
        if handler not in self._handlers:
            self._handlers.append(handler)
        return handler

    def handle(self, user_input: str) -> Optional[CommandResult]:
        errors = []

        for handler in self._handlers:
            handler_name = getattr(handler, "__name__", type(handler).__name__)

            try:
                result = handler(user_input)

                if result is None:
                    continue

                # Validate handler response format
                if (
                    isinstance(result, tuple)
                    and len(result) == 2
                    and isinstance(result[0], bool)
                    and isinstance(result[1], str)
                ):
                    return result

                errors.append(
                    f"{handler_name}: invalid handler response format"
                )

            except Exception as e:
                errors.append(f"{handler_name}: {e}")
                continue

        if errors:
            print("[CommandRouter] Handler errors:")
            for error in errors:
                print(f"  - {error}")

        # No handler successfully processed the command
        return None
