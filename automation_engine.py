import re
from datetime import datetime

from app_control import open_app
from notes import add_note
from tasks import add_task
from reminders import add_reminder, _parse_due_datetime


MAX_STEPS = 8

SUPPORTED_APPS = {
    "vscode": "vscode",
    "vs code": "vscode",
    "visual studio code": "vscode",
    "browser": "browser",
    "web browser": "browser",
    "file manager": "file manager",
    "files": "file manager",
    "terminal": "terminal",
    "telegram": "telegram",
}


def _parse_workflow(user_input: str):
    text = user_input.strip()

    if not text.lower().startswith("automate:"):
        return None, None

    workflow_text = text[len("automate:"):].strip()

    if not workflow_text:
        return None, "Please provide steps after 'automate:'."

    raw_steps = re.split(r"\s+then\s+", workflow_text, flags=re.IGNORECASE)

    if len(raw_steps) > MAX_STEPS:
        return None, f"A workflow can contain a maximum of {MAX_STEPS} steps."

    actions = []

    for raw_step in raw_steps:
        step = raw_step.strip()

        if not step:
            return None, "I found an empty workflow step."

        # OPEN APP
        open_match = re.fullmatch(
            r"open\s+(.+)",
            step,
            flags=re.IGNORECASE
        )

        if open_match:
            app_name = open_match.group(1).strip().lower()

            if app_name not in SUPPORTED_APPS:
                supported = ", ".join(sorted({
                    "VS Code",
                    "browser",
                    "file manager",
                    "terminal",
                    "Telegram"
                }))
                return None, f"Unsupported app '{app_name}'. Supported apps: {supported}."

            actions.append({
                "type": "open_app",
                "app": SUPPORTED_APPS[app_name]
            })
            continue

        # SAVE NOTE
        note_match = re.fullmatch(
            r"note\s*:\s*(.+)",
            step,
            flags=re.IGNORECASE
        )

        if note_match:
            note_text = note_match.group(1).strip()

            if not note_text:
                return None, "A note step cannot be empty."

            actions.append({
                "type": "note",
                "text": note_text
            })
            continue

        # CREATE TASK
        task_match = re.fullmatch(
            r"task\s*:\s*(.+)",
            step,
            flags=re.IGNORECASE
        )

        if task_match:
            task_text = task_match.group(1).strip()

            if not task_text:
                return None, "A task step cannot be empty."

            actions.append({
                "type": "task",
                "text": task_text
            })
            continue

        # CREATE REMINDER
        reminder_match = re.fullmatch(
            r"reminder\s*:\s*(.+?)\s*\|\s*(.+)",
            step,
            flags=re.IGNORECASE
        )

        if reminder_match:
            reminder_text = reminder_match.group(1).strip()
            time_expression = reminder_match.group(2).strip()

            if not reminder_text or not time_expression:
                return None, (
                    "Reminder format: reminder: reminder text | time expression"
                )

            due_at = _parse_due_datetime(time_expression)

            if not isinstance(due_at, datetime):
                return None, (
                    f"I couldn't understand the reminder time: '{time_expression}'."
                )

            actions.append({
                "type": "reminder",
                "text": reminder_text,
                "due_at": due_at
            })
            continue

        return None, (
            f"I don't understand this workflow step: '{step}'."
        )

    return actions, None


def _execute_action(action):
    action_type = action["type"]

    if action_type == "open_app":
        success, message = open_app(action["app"])
        return success, message

    if action_type == "note":
        result = add_note(action["text"])

        if isinstance(result, tuple):
            return result

        return bool(result), "Note saved." if result else "Could not save note."

    if action_type == "task":
        return add_task(action["text"])

    if action_type == "reminder":
        return add_reminder(
            action["text"],
            action["due_at"]
        )

    return False, f"Unknown action type: {action_type}"


def handle_automation_command(user_input: str):
    if not user_input.strip().lower().startswith("automate:"):
        return None

    actions, error = _parse_workflow(user_input)

    if error:
        return False, f"Automation cancelled. {error}"

    if not actions:
        return False, "No automation steps were found."

    completed = []

    for index, action in enumerate(actions, start=1):
        try:
            success, message = _execute_action(action)

        except Exception as e:
            return False, (
                f"Automation stopped at step {index} due to an error: {e}\n"
                f"Completed steps: {len(completed)} of {len(actions)}."
            )

        if not success:
            return False, (
                f"Automation stopped at step {index}: {message}\n"
                f"Completed steps: {len(completed)} of {len(actions)}."
            )

        completed.append(message)

    summary = [
        f"Automation completed successfully ({len(completed)} steps):"
    ]

    for index, message in enumerate(completed, start=1):
        summary.append(f"{index}. {message}")

    return True, "\n".join(summary)
