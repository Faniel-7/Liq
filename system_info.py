import platform
import socket
import shutil
import re
from datetime import datetime

import psutil


def get_os_info():
    return platform.platform()


def get_hostname():
    return socket.gethostname()


def get_cpu_info():
    cpu = platform.processor() or platform.machine()
    return cpu if cpu else "Unknown CPU"


def get_ram_info():
    mem = psutil.virtual_memory()

    total = mem.total / (1024 ** 3)
    available = mem.available / (1024 ** 3)

    return {
        "total": round(total, 2),
        "available": round(available, 2)
    }


def get_disk_info():
    disk = shutil.disk_usage("/")

    return {
        "total": round(disk.total / (1024 ** 3), 2),
        "used": round(disk.used / (1024 ** 3), 2),
        "free": round(disk.free / (1024 ** 3), 2)
    }


def get_time_info():
    now = datetime.now()
    return now.strftime("%I:%M %p").lstrip("0")


def get_date_info():
    now = datetime.now()
    return now.strftime("%A, %B %d, %Y")


def handle_system_question(question: str):
    q = re.sub(r"\s+", " ", question.lower().strip())
    q = re.sub(r"[?.!]+$", "", q).strip()

    try:
        if re.search(r"\b(?:operating system|what os|which os|os info)\b", q):
            return f"You are running {get_os_info()}."

        if re.search(r"\b(?:hostname|computer name)\b", q):
            return f"Your computer name is {get_hostname()}."

        if q in {"cpu", "processor"} or re.search(
            r"\b(?:cpu info|processor info|cpu details|processor details|what cpu|which cpu|what processor|which processor|what is my cpu|what's my cpu|what is my processor|what's my processor|my cpu|my processor)\b",
            q,
        ):
            return f"Your processor is {get_cpu_info()}."

        if q in {"ram", "memory"} or re.search(
            r"\b(?:ram info|ram usage|memory usage|memory info|how much ram|how much memory|my ram|system memory)\b",
            q,
        ):
            ram = get_ram_info()
            return (
                f"You have {ram['total']} GB of RAM. "
                f"{ram['available']} GB is currently available."
            )

        if q in {"disk", "storage", "space"} or re.search(
            r"\b(?:disk info|disk space|storage info|storage space|free disk|free storage|available disk|how much storage|how much disk space)\b",
            q,
        ):
            disk = get_disk_info()
            return (
                f"Disk space:\n"
                f"Total: {disk['total']} GB\n"
                f"Used: {disk['used']} GB\n"
                f"Free: {disk['free']} GB"
            )

        if q in {
            "time", "what time", "what time is it", "what time is it now",
            "time now", "current time", "what is the time", "what's the time",
            "what is the time now", "what's the time now", "tell me the time",
        }:
            return f"The current time is {get_time_info()}."

        if q in {"date", "today", "today's date", "what day is it", "what is today's date", "what's today's date", "current date"}:
            return f"Today is {get_date_info()}."

        if re.search(r"\bweather\b", q):
            return (
                "Weather support is not connected yet. "
                "We can add that later with a web source."
            )

    except Exception as e:
        return f"I couldn't retrieve that system information: {e}"

    return None
