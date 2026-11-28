import platform
import socket
import shutil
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
    q = question.lower().strip()

    try:
        if any(keyword in q for keyword in [
            "operating system", "what os", "which os"
        ]):
            return f"You are running {get_os_info()}."

        if any(keyword in q for keyword in [
            "hostname", "computer name"
        ]):
            return f"Your computer name is {get_hostname()}."

        if any(keyword in q for keyword in [
            "cpu", "processor"
        ]):
            return f"Your processor is {get_cpu_info()}."

        if any(keyword in q for keyword in [
            "ram", "memory"
        ]):
            ram = get_ram_info()
            return (
                f"You have {ram['total']} GB of RAM. "
                f"{ram['available']} GB is currently available."
            )

        if any(keyword in q for keyword in [
            "disk", "storage", "space"
        ]):
            disk = get_disk_info()
            return (
                f"Disk space:\n"
                f"Total: {disk['total']} GB\n"
                f"Used: {disk['used']} GB\n"
                f"Free: {disk['free']} GB"
            )

        if "time" in q:
            return f"The current time is {get_time_info()}."

        if any(keyword in q for keyword in [
            "date", "today", "day is it"
        ]):
            return f"Today is {get_date_info()}."

        if "weather" in q:
            return (
                "Weather support is not connected yet. "
                "We can add that later with a web source."
            )

    except Exception as e:
        return f"I couldn't retrieve that system information: {e}"

    return None