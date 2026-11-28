from pathlib import Path
import json
import re

try:
    from context_manager import remember_note, get_last_note
except Exception:
    def remember_note(text):
        pass

    def get_last_note():
        return None


NOTES_FILE = Path.home() / ".liq_notes.json"


def _load_notes():
    if not NOTES_FILE.exists():
        return []

    try:
        data = json.loads(NOTES_FILE.read_text(encoding="utf-8"))

        if isinstance(data, list):
            return [note for note in data if isinstance(note, str)]

        return []

    except (json.JSONDecodeError, OSError):
        return []


def _save_notes(notes):
    temp_file = NOTES_FILE.with_suffix(".tmp")

    try:
        temp_file.write_text(
            json.dumps(notes, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )
        temp_file.replace(NOTES_FILE)

    finally:
        if temp_file.exists():
            temp_file.unlink()


def add_note(text: str):
    text = text.strip()

    if not text:
        return False, "Note text cannot be empty."

    notes = _load_notes()
    notes.append(text)

    try:
        _save_notes(notes)
        remember_note(text)
        return True, "Note saved."

    except Exception as e:
        return False, f"I couldn't save your note: {e}"


def list_notes():
    notes = _load_notes()

    if not notes:
        return True, "You have no notes."

    result = ["Your notes:"]

    for i, note in enumerate(notes, start=1):
        result.append(f"{i}. {note}")

    return True, "\n".join(result)


def delete_note(index: int):
    notes = _load_notes()

    if index < 1 or index > len(notes):
        return False, "That note number does not exist."

    removed = notes[index - 1]
    del notes[index - 1]

    try:
        _save_notes(notes)
        return True, f"Deleted note {index}: {removed}"

    except Exception as e:
        return False, f"I couldn't delete the note: {e}"


def handle_note_command(user_input: str):
    text = user_input.strip().lower()

    add_match = re.match(
        r"^(?:take a note|note|remember that|remember)\s+(.+)$",
        text
    )

    if text in [
        "show last note",
        "open last note",
        "view last note",
        "what was my last note"
    ]:
        last_note = get_last_note()

        if last_note:
            return True, f"Your last note was: {last_note}"

        return False, "I couldn't find a last note."

    if add_match:
        original = user_input.strip()

        cleaned = re.sub(
            r"^(take a note|note|remember that|remember)\s+",
            "",
            original,
            flags=re.I
        ).strip()

        return add_note(cleaned)

    if text in ["show notes", "list notes", "my notes", "notes"]:
        return list_notes()

    delete_match = re.match(
        r"^(?:delete note|remove note)\s+(\d+)$",
        text
    )

    if delete_match:
        return delete_note(int(delete_match.group(1)))

    return None