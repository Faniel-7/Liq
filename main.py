from chat import SYSTEM_PROMPT, get_reply
from coding_assistant import get_coding_reply, CODING_SYSTEM_PROMPT
from voice import listen
from speak import speak
from app_control import open_app, CURRENT_OS_LABEL
from automation_engine import handle_automation_command
from system_info import handle_system_question
from calculator import calculate
from volume_control import handle_volume_command
from notes import handle_note_command
from reminders import handle_reminder_command, start_reminder_watcher
from web_control import handle_web_command
from file_manager import handle_file_command
from media_control import handle_music_command, run_music_command
from tasks import handle_task_command
from calendar_manager import handle_calendar_command, start_event_watcher
from device_control import handle_device_command
from hotkeys import start_hotkeys
from personal_memory import handle_memory_command
from context_awareness import handle_context_command



def is_coding_request(user_input: str):
    text = user_input.strip().lower()

    coding_triggers = [
        "coding mode:",
        "code:",
        "debug:",
        "debug this",
        "debug my code",
        "fix this code",
        "fix my code",
        "explain this code",
        "explain my code",
        "review this code",
        "review my code",
        "write code",
        "write a program",
        "write a script",
        "generate code",
        "programming help",
        "coding help",
        "programming question",
        "code review",
        "refactor this code",
        "refactor my code",
        "python code",
        "javascript code",
        "typescript code",
        "java code",
        "c++ code",
        "c code",
        "html code",
        "css code",
        "react code",
        "sql query",
        "traceback",
        "syntaxerror",
        "typeerror",
        "importerror",
        "modulenotfounderror",
        "attributeerror",
        "indentationerror"
    ]

    return any(trigger in text for trigger in coding_triggers)

def handle_local_command(user_input: str):
    text = user_input.strip().lower()

    if (
        "open vscode" in text
        or "open vs code" in text
        or "launch vscode" in text
        or "launch vs code" in text
    ):
        return open_app("vscode")

    if "open browser" in text or "launch browser" in text:
        return open_app("browser")

    if (
        "open file manager" in text
        or "open files" in text
        or "launch file manager" in text
    ):
        return open_app("file manager")

    if "open terminal" in text or "launch terminal" in text:
        return open_app("terminal")

    if (
        "open telegram" in text
        or "launch telegram" in text
        or text == "telegram"
    ):
        return open_app("telegram")

    return None


def process_music_command(user_input: str):
    music_result = handle_music_command(user_input)

    if music_result is None:
        return False

    needs_player = music_result.get(
        "ask_player",
        music_result.get("needs_player", False)
    )

    if needs_player:
        players = music_result.get(
            "players",
            music_result.get("available_players", [])
        )

        if players:
            print("\nWhich player should I use?")

            for i, player in enumerate(players, start=1):
                print(f"{i}. {player}")

            print()

            choice = input(
                "Choose a player name or number: "
            ).strip().lower()

            if choice in ["back", "cancel", "exit", "quit", "bye"]:
                return True

            selected_player = None

            if choice.isdigit():
                index = int(choice) - 1

                if 0 <= index < len(players):
                    selected_player = players[index]
            else:
                selected_player = choice

            if not selected_player:
                print(
                    "\nLiq: I could not understand the player choice.\n"
                )
                return True

            success, message = run_music_command(
                music_result["action"],
                selected_player
            )
        else:
            print(
                "\nLiq: I could not find any active players right now.\n"
            )
            return True
    else:
        success, message = run_music_command(
            music_result["action"],
            music_result.get("player")
        )

    print(f"\nLiq: {message}\n")
    speak(message)

    return True


def process_memory_command(user_input: str):
    memory_result = handle_memory_command(user_input)

    if memory_result is None:
        return False

    success, message = memory_result

    print(f"\nLiq: {message}\n")
    speak(message)

    return True


def main():
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    coding_messages = [
        {
            "role": "system",
            "content": CODING_SYSTEM_PROMPT
        }
    ]

    ok, message = start_hotkeys()
    print(message)

    def announce_reminder(reminder):
        text = reminder["text"].strip().rstrip(".!?")

        if text.lower().startswith("to "):
            text = text[3:].strip()

        message = f"Hey, time to {text}."

        print(f"\nLiq: {message}\n")
        speak(message)

    def announce_event(event):
        message = f"Hey, it is time for {event['title']}."

        print(f"\nLiq: {message}\n")
        speak(message)

    start_reminder_watcher(announce_reminder)
    start_event_watcher(announce_event)

    print("\n=========================")
    print("        LIQ ASSISTANT")
    print("=========================")
    print(f"Current OS: {CURRENT_OS_LABEL}")
    print()
    print("1. Type mode")
    print("2. Manual voice mode")
    print("3. Exit\n")

    while True:
        try:
            choice = input("Choose (1/2/3): ").strip()

            if choice == "1":
                print("\nType mode started.")
                print("Type 'back' to return to the menu.")
                print("Type 'exit', 'quit', or 'bye' to stop Liq.\n")

                while True:
                    user_input = input("You: ").strip()

                    if user_input.lower() == "back":
                        print()
                        break

                    if user_input.lower() in ["exit", "quit", "bye"]:
                        print("Goodbye.")
                        return

                    if not user_input:
                        continue

                        automation_result = handle_automation_command(user_input)

                    if automation_result is not None:
                         success, message = automation_result
                         print(f"\nLiq: {message}\n")
                         speak(message)
                         continue
                    if process_memory_command(user_input):
                        continue

                    device_result = handle_device_command(user_input)

                    if device_result is not None:
                        success, message = device_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    volume_result = handle_volume_command(user_input)

                    if volume_result is not None:
                        success, message = volume_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    if process_music_command(user_input):
                        continue

                    note_result = handle_note_command(user_input)

                    if note_result is not None:
                        success, message = note_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    task_result = handle_task_command(user_input)

                    if task_result is not None:
                        success, message = task_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    reminder_result = handle_reminder_command(user_input)

                    if reminder_result is not None:
                        success, message = reminder_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    web_result = handle_web_command(user_input)

                    if web_result is not None:
                        success, message = web_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    file_result = handle_file_command(user_input)

                    if file_result is not None:
                        success, message = file_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    local_result = handle_local_command(user_input)

                    if local_result is not None:
                        success, message = local_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    calendar_result = handle_calendar_command(user_input)

                    if calendar_result is not None:
                        success, message = calendar_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    calc_reply = calculate(user_input)

                    if calc_reply:
                        print(f"\nLiq: {calc_reply}\n")
                        speak(calc_reply)
                        continue

                    system_reply = handle_system_question(user_input)

                    if system_reply:
                        print(f"\nLiq: {system_reply}\n")
                        speak(system_reply)
                        continue

                    try:
                        print("\nLiq is thinking...\n")

                        # Context Awareness
                        context_result = handle_context_command(user_input)

                        if context_result is not None:
                            print(f"\nLiq: {context_result}\n")
                            speak(context_result)
                            continue
                        if is_coding_request(user_input):
                            reply = get_coding_reply(
                                coding_messages,
                                user_input
                            )
                        else:
                            reply = get_reply(
                                messages,
                                user_input
                            )

                        print(f"Liq: {reply}\n")
                        speak(reply)

                    except Exception as e:
                        print(f"\nLiq Error: {e}\n")

            elif choice == "2":
                print("\nManual voice mode started.")
                print("Press Enter to start recording.")
                print("Press Enter again to stop recording.")
                print(
                    "Type 'exit', 'quit', or 'bye' "
                    "at the start prompt to stop.\n"
                )

                while True:
                    start = input(
                        "Press Enter to start recording..."
                    ).strip()

                    if start.lower() in ["exit", "quit", "bye"]:
                        print("Goodbye.")
                        return

                    user_input = listen()

                    if not user_input:
                        print(
                            "I could not hear anything clearly.\n"
                        )
                        continue

                    print(f"\nYou: {user_input}\n")

                    # Context Awareness
                    context_result = handle_context_command(user_input)

                    if context_result is not None:
                        print(f"\nLiq: {context_result}\n")
                        speak(context_result)
                        continue

                    if user_input.lower() in ["exit", "quit", "bye"]:
                        print("Goodbye.")
                        return
                    automation_result = handle_automation_command(user_input)

                    if automation_result is not None:
                        success, message = automation_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue
                    
                    if process_memory_command(user_input):
                        continue

                    device_result = handle_device_command(user_input)

                    if device_result is not None:
                        success, message = device_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    volume_result = handle_volume_command(user_input)

                    if volume_result is not None:
                        success, message = volume_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    if process_music_command(user_input):
                        continue

                    note_result = handle_note_command(user_input)

                    if note_result is not None:
                        success, message = note_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    task_result = handle_task_command(user_input)

                    if task_result is not None:
                        success, message = task_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    reminder_result = handle_reminder_command(user_input)

                    if reminder_result is not None:
                        success, message = reminder_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    web_result = handle_web_command(user_input)

                    if web_result is not None:
                        success, message = web_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    file_result = handle_file_command(user_input)

                    if file_result is not None:
                        success, message = file_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    local_result = handle_local_command(user_input)

                    if local_result is not None:
                        success, message = local_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    calendar_result = handle_calendar_command(user_input)

                    if calendar_result is not None:
                        success, message = calendar_result
                        print(f"\nLiq: {message}\n")
                        speak(message)
                        continue

                    calc_reply = calculate(user_input)

                    if calc_reply:
                        print(f"\nLiq: {calc_reply}\n")
                        speak(calc_reply)
                        continue

                    system_reply = handle_system_question(user_input)

                    if system_reply:
                        print(f"\nLiq: {system_reply}\n")
                        speak(system_reply)
                        continue

                    try:
                        print("Liq is thinking...\n")

                        if is_coding_request(user_input):
                            reply = get_coding_reply(
                                coding_messages,
                                user_input
                            )
                        else:
                            reply = get_reply(
                                messages,
                                user_input
                            )

                        print(f"Liq: {reply}\n")
                        speak(reply)

                    except Exception as e:
                        print(f"\nVoice Error: {e}\n")

            elif choice == "3":
                print("Goodbye.")
                return

            else:
                print("Please choose 1, 2, or 3.\n")

        except KeyboardInterrupt:
            print("\nGoodbye.")
            return

        except EOFError:
            print("\nGoodbye.")
            return


if __name__ == "__main__":
    main()