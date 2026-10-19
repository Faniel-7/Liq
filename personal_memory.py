
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


MEMORY_FILE = Path.home() / ".liq_memory.json"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _load_memories() -> list[dict]:
    """Load saved personal memories from local JSON storage."""
    if not MEMORY_FILE.exists():
        return []

    try:
        with MEMORY_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            return []

        return [
            item
            for item in data
            if isinstance(item, dict)
            and isinstance(item.get("id"), int)
            and isinstance(item.get("key"), str)
            and isinstance(item.get("value"), str)
        ]

    except (OSError, json.JSONDecodeError) as error:
        print(f"[Memory] Could not read memory file: {error}")
        return []


def _save_memories(memories: list[dict]) -> bool:
    """Save memories atomically to reduce the risk of partial writes."""
    temporary_path = None

    try:
        MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)

        file_descriptor, temporary_name = tempfile.mkstemp(
            prefix=".liq_memory_",
            suffix=".tmp",
            dir=str(MEMORY_FILE.parent),
        )
        temporary_path = Path(temporary_name)

        with os.fdopen(file_descriptor, "w", encoding="utf-8") as file:
            json.dump(memories, file, indent=2, ensure_ascii=False)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())

        os.chmod(temporary_path, 0o600)
        os.replace(temporary_path, MEMORY_FILE)
        return True

    except (OSError, TypeError, ValueError) as error:
        print(f"[Memory] Could not save memories: {error}")
        return False

    finally:
        if temporary_path is not None and temporary_path.exists():
            try:
                temporary_path.unlink()
            except OSError:
                pass


def remember(key: str, value: str) -> tuple[bool, str]:
    """Save a memory or update an existing memory with the same key."""
    key = key.strip()
    value = value.strip()

    if not key or not value:
        return False, "Please provide both a memory name and its information."

    if len(key) > 120 or len(value) > 4000:
        return False, "The memory name or information is too long."

    memories = _load_memories()
    normalized_key = key.casefold()

    for memory in memories:
        if memory["key"].casefold() == normalized_key:
            memory["value"] = value
            memory["updated_at"] = _now()

            if _save_memories(memories):
                return True, f"I updated my memory about {key}."

            return False, "I couldn't save that memory."

    next_id = max(
        (memory["id"] for memory in memories),
        default=0,
    ) + 1

    memories.append(
        {
            "id": next_id,
            "key": key,
            "value": value,
            "created_at": _now(),
            "updated_at": _now(),
        }
    )

    if _save_memories(memories):
        return True, f"I'll remember that {key}."

    return False, "I couldn't save that memory."


def get_memory(key: str) -> Optional[dict]:
    """Retrieve one memory by its name, ignoring capitalization."""
    normalized_key = key.strip().casefold()

    for memory in _load_memories():
        if memory["key"].casefold() == normalized_key:
            return memory

    return None


def list_memories() -> list[dict]:
    """Return all saved memories."""
    return _load_memories()


def search_memories(query: str) -> list[dict]:
    """Search memory names and values using case-insensitive text matching."""
    query = query.strip().casefold()

    if not query:
        return []

    results = []

    for memory in _load_memories():
        searchable_text = f"{memory['key']} {memory['value']}".casefold()

        if query in searchable_text:
            results.append(memory)

    return results


def forget_memory(key: str) -> tuple[bool, str]:
    """Delete one saved memory by its name."""
    normalized_key = key.strip().casefold()
    memories = _load_memories()

    remaining = [
        memory
        for memory in memories
        if memory["key"].casefold() != normalized_key
    ]

    if len(remaining) == len(memories):
        return False, f"I couldn't find a saved memory named {key}."

    if _save_memories(remaining):
        return True, f"I've forgotten the saved memory about {key}."

    return False, "I couldn't delete that memory."


def clear_memories() -> tuple[bool, str]:
    """Delete all saved personal memories."""
    if _save_memories([]):
        return True, "All saved personal memories have been cleared."

    return False, "I couldn't clear the saved memories."


def format_memories(memories: list[dict]) -> str:
    """Format memories for display or for inclusion in a conversation."""
    if not memories:
        return "I don't have any matching saved memories."

    return "\n".join(
        f"- {memory['key']}: {memory['value']}"
        for memory in memories
    )


def handle_memory_command(user_input: str) -> Optional[tuple[bool, str]]:
    """
    Handle explicit personal-memory commands.

    Return None when the input is not a memory command, allowing
    the command router to try other handlers or the AI conversation.
    """
    text = user_input.strip()
    normalized = text.casefold()

    if not text:
        return None

    remember_prefixes = (
        "remember that ",
        "remember ",
        "save to memory ",
        "save this memory ",
    )

    for prefix in remember_prefixes:
        if normalized.startswith(prefix):
            content = text[len(prefix):].strip()

            if not content:
                return False, "Tell me what you'd like me to remember."

            separators = (" is ", " = ", ": ")

            for separator in separators:
                if separator in content:
                    key, value = content.split(separator, 1)
                    return remember(key, value)

            return False, (
                "Please tell me what to remember in this format: "
                "'Remember that favorite language is Python.'"
            )

    if normalized in {
        "what do you remember",
        "show my memories",
        "list memories",
        "show saved memories",
        "what have you remembered",
    }:
        return True, format_memories(list_memories())

    search_prefixes = (
        "search memories for ",
        "search memory for ",
        "find memory about ",
        "search my memories for ",
    )

    for prefix in search_prefixes:
        if normalized.startswith(prefix):
            query = text[len(prefix):].strip()

            if not query:
                return False, "Tell me what you want to search for."

            return True, format_memories(search_memories(query))

    forget_prefixes = (
        "forget that ",
        "forget memory ",
        "delete memory ",
        "remove memory ",
    )

    for prefix in forget_prefixes:
        if normalized.startswith(prefix):
            key = text[len(prefix):].strip()

            if not key:
                return False, "Tell me which memory you want me to forget."

            return forget_memory(key)

    if normalized in {
        "clear all memories",
        "delete all memories",
        "forget everything you remember",
    }:
        return False, (
            "This will permanently delete all saved personal memories. "
            "Call clear_memories() directly after confirming the request."
        )

    return None
