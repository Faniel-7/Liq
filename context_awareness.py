import json
import os
from datetime import datetime, timezone

CONTEXT_FILE = os.path.expanduser("~/.cache/liq/context.json")


def get_active_context():
    """Read the latest desktop context snapshot."""

    if not os.path.exists(CONTEXT_FILE):
        return {
            "available": False,
            "message": "Desktop context is not available yet."
        }

    try:
        with open(CONTEXT_FILE, "r", encoding="utf-8") as file:
            context = json.load(file)

        return {
            "available": True,
            "active": context.get("active", False),
            "app": context.get("app", "Unknown application"),
            "title": context.get("title", ""),
            "wm_class": context.get("wm_class", ""),
            "pid": context.get("pid", 0),
            "updated_at": context.get("updated_at", "")
        }

    except (json.JSONDecodeError, OSError) as error:
        return {
            "available": False,
            "message": f"Unable to read desktop context: {error}"
        }


def format_context_response():
    """Generate a human-readable response about the active window."""

    context = get_active_context()

    if not context.get("available"):
        return context.get("message", "I can't access your desktop context right now.")

    if not context.get("active"):
        return "I can't detect an active window right now."

    app = context.get("app", "Unknown application")
    title = context.get("title", "").strip()

    if title:
        return f"You're currently using {app}. The active window is '{title}'."

    return f"You're currently using {app}."


def get_context_for_ai():
    """Provide desktop context as structured information for AI responses."""

    context = get_active_context()

    if not context.get("available"):
        return None

    if not context.get("active"):
        return "No active desktop window was detected."

    return (
        "CURRENT DESKTOP CONTEXT:\n"
        f"Application: {context.get('app', 'Unknown')}\n"
        f"Window title: {context.get('title', 'Unknown')}\n"
        f"Window class: {context.get('wm_class', 'Unknown')}\n"
        "\n"
        "This information describes the user's active window only. "
        "Do not assume what they are doing beyond the information provided."
    )


def is_context_request(text):
    """Identify requests to inspect the current desktop context."""

    text = text.lower().strip()

    triggers = [
        "check my context",
        "my current context",
        "what am i working on",
        "what am i doing",
        "what is on my screen",
        "what window is open",
        "which app am i using",
        "what app am i using",
        "what am i currently doing",
        "check what i'm doing",
        "check what i am doing",
        "check my desktop",
        "my active window",
        "current window",
        "desktop context",
    ]

    return any(trigger in text for trigger in triggers)


def handle_context_command(text):
    """Handle a direct desktop context question."""

    if not is_context_request(text):
        return None

    return format_context_response()
