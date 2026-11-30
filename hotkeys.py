from app_control import open_app
from volume_control import handle_volume_command
from device_control import handle_device_command

try:
    from pynput import keyboard
except Exception:
    keyboard = None

from speak import speak

_listener = None

def _say(result):
    if not result or not isinstance(result, tuple) or len(result) != 2:
        print("\nLiq: Action failed.\n")
        return

    success, message = result
    print(f"\nLiq: {message}\n")

    if message:
        try:
            speak(message)
        except Exception as e:
            print(f"\nLiq speak error: {e}\n")

    if not result:
        print("\nLiq: Action failed.\n")
        return

    success, message = result
    print(f"\nLiq: {message}\n")
    if message:
        try:
            speak(message)
        except Exception as e:
            print(f"\nLiq speak error: {e}\n")

def _safe_callback(callback):
    def wrapped():
        try:
            callback()
        except Exception as e:
            print(f"\nLiq hotkey error: {e}\n")
    return wrapped

def _screenshot():
    _say(handle_device_command("take screenshot"))

def _start_screen_recording():
    _say(handle_device_command("start screen recording"))

def _stop_screen_recording():
    _say(handle_device_command("stop screen recording"))

def _start_voice_recording():
    _say(handle_device_command("start voice recording"))

def _stop_voice_recording():
    _say(handle_device_command("stop voice recording"))

def _volume_up():
    _say(handle_volume_command("volume up"))

def _volume_down():
    _say(handle_volume_command("volume down"))

def _mute():
    _say(handle_volume_command("mute"))

def _unmute():
    _say(handle_volume_command("unmute"))

def _lock_screen():
    _say(handle_device_command("lock screen"))

def _open_browser():
    _say(open_app("browser"))

def _open_vscode():
    _say(open_app("vscode"))

def _open_file_manager():
    _say(open_app("file manager"))

def _open_terminal():
    _say(open_app("terminal"))

def start_hotkeys():
    global _listener

    if keyboard is None:
        return False, "Hotkeys are unavailable because pynput is not installed."

    if _listener is not None:
        if _listener.is_alive():
            return True, "Hotkeys are already running."
        _listener = None

    hotkeys = {
        "<ctrl>+<alt>+s": _screenshot,
        "<ctrl>+<alt>+r": _start_screen_recording,
        "<ctrl>+<alt>+<shift>+r": _stop_screen_recording,
        "<ctrl>+<alt>+v": _start_voice_recording,
        "<ctrl>+<alt>+<shift>+v": _stop_voice_recording,
        "<ctrl>+<alt>+up": _volume_up,
        "<ctrl>+<alt>+down": _volume_down,
        "<ctrl>+<alt>+m": _mute,
        "<ctrl>+<alt>+<shift>+m": _unmute,
        "<ctrl>+<alt>+l": _lock_screen,
        "<ctrl>+<alt>+b": _open_browser,
        "<ctrl>+<alt>+e": _open_vscode,
        "<ctrl>+<alt>+f": _open_file_manager,
        "<ctrl>+<alt>+t": _open_terminal,
    }

    safe_hotkeys = {
        key: _safe_callback(callback)
        for key, callback in hotkeys.items()
    }

    try:
        listener = keyboard.GlobalHotKeys(safe_hotkeys)
        listener.start()
        _listener = listener
        return True, "Hotkeys are ready."
    except Exception as e:
        _listener = None
        return False, f"Hotkeys could not start: {e}"


def stop_hotkeys():
    global _listener

    if _listener is None:
        return True, "Hotkeys are not running."

    try:
        _listener.stop()
        _listener = None
        return True, "Hotkeys stopped."
    except Exception as e:
        return False, f"Could not stop hotkeys: {e}"
    global _listener

    if keyboard is None:
        return False, "Hotkeys are unavailable because pynput is not installed."

    if _listener is not None:
        return True, "Hotkeys are already running."

    hotkeys = {
        "<ctrl>+<alt>+s": _screenshot,
        "<ctrl>+<alt>+r": _start_screen_recording,
        "<ctrl>+<alt>+<shift>+r": _stop_screen_recording,
        "<ctrl>+<alt>+v": _start_voice_recording,
        "<ctrl>+<alt>+<shift>+v": _stop_voice_recording,
        "<ctrl>+<alt>+up": _volume_up,
        "<ctrl>+<alt>+down": _volume_down,
        "<ctrl>+<alt>+m": _mute,
        "<ctrl>+<alt>+<shift>+m": _unmute,
        "<ctrl>+<alt>+l": _lock_screen,
        "<ctrl>+<alt>+b": _open_browser,
        "<ctrl>+<alt>+e": _open_vscode,
        "<ctrl>+<alt>+f": _open_file_manager,
        "<ctrl>+<alt>+t": _open_terminal,
    }

    try:
        _listener = keyboard.GlobalHotKeys(hotkeys)
        _listener.start()
        return True, "Hotkeys are ready."
    except Exception as e:
        return False, f"Hotkeys could not start: {e}"