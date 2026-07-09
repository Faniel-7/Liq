from pathlib import Path
import json
import re

STATE_FILE = Path.home() / ".liq_context.json"

DEFAULT_STATE = {
    "current_folder": None,
    "last_folder": None,
    "last_app": None,
    "last_file": None,
    "last_screenshot": None,
    "last_screen_recording": None,
    "last_voice_recording": None,
    "last_project": None,
    "last_event": None,
    "last_task": None,
    "last_note": None,
}

def _load_state():
    if not STATE_FILE.exists():
        return DEFAULT_STATE.copy()
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        state = DEFAULT_STATE.copy()
        state.update({k: data.get(k) for k in DEFAULT_STATE})
        return state
    except Exception:
        return DEFAULT_STATE.copy()

def _save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

def _clean(value: str):
    return re.sub(r"\s+", " ", value.strip().lower())

def set_current_folder(path):
    state = _load_state()
    text = str(Path(path).expanduser())
    state["current_folder"] = text
    state["last_folder"] = text
    _save_state(state)

def get_current_folder():
    state = _load_state()
    value = state.get("current_folder")
    if not value:
        return None
    return Path(value)

def remember_folder(path):
    state = _load_state()
    text = str(Path(path).expanduser())
    state["current_folder"] = text
    state["last_folder"] = text
    _save_state(state)

def remember_app(name: str):
    state = _load_state()
    state["last_app"] = _clean(name)
    _save_state(state)

def remember_file(path):
    state = _load_state()
    state["last_file"] = str(Path(path).expanduser())
    _save_state(state)

def remember_note(text):
    state = _load_state()
    state["last_note"] = str(text).strip()
    _save_state(state)

def remember_event(title):
    state = _load_state()
    state["last_event"] = str(title).strip()
    _save_state(state)

def remember_screenshot(path):
    state = _load_state()
    state["last_screenshot"] = str(Path(path).expanduser())
    _save_state(state)

def remember_screen_recording(path):
    state = _load_state()
    state["last_screen_recording"] = str(Path(path).expanduser())
    _save_state(state)

def remember_voice_recording(path):
    state = _load_state()
    state["last_voice_recording"] = str(Path(path).expanduser())
    _save_state(state)

def remember_task(text):
    state = _load_state()
    state["last_task"] = str(text).strip()
    _save_state(state)

def resolve_location(text=None, default=None):
    state = _load_state()
    current_folder = state.get("current_folder")
    last_folder = state.get("last_folder")

    if text is None:
        return Path(current_folder) if current_folder else Path(default) if default else Path.home()

    clean = _clean(str(text))

    if clean in ["here", "there", "this folder", "that folder", "current folder", "current directory"]:
        if current_folder:
            return Path(current_folder)
        if last_folder:
            return Path(last_folder)
        return Path(default) if default else Path.home()

    if clean in ["home", "home folder"]:
        return Path.home()

    path = Path(text).expanduser()
    if path.is_absolute():
        return path

    base = Path(current_folder) if current_folder else Path(default) if default else Path.home()
    return base / path

def get_last_folder():
    state = _load_state()
    value = state.get("last_folder")
    if value:
        return Path(value)
    return None

def remember_project(path):
    state = _load_state()
    state["last_project"] = str(Path(path).expanduser())
    state["current_folder"] = str(Path(path).expanduser())
    state["last_folder"] = str(Path(path).expanduser())
    _save_state(state)

def get_last_project():
    state = _load_state()
    value = state.get("last_project")
    if value:
        return Path(value)
    return None

def get_last_file():
    state = _load_state()
    value = state.get("last_file")
    if value:
        return Path(value)
    return None

def get_last_note():
    state = _load_state()
    value = state.get("last_note")
    return value if value else None

def get_last_task():
    state = _load_state()
    value = state.get("last_task")
    return value if value else None

def get_last_event():
    state = _load_state()
    value = state.get("last_event")
    return value if value else None