import os

import psutil

SYSTEM_DRIVE = os.environ.get("SystemDrive", "C:") + "\\"


def get_system_stats(interval: float | None = 1) -> dict:
    """Возвращает текущую загрузку CPU, RAM и системного диска."""
    return {
        "cpu_percent": psutil.cpu_percent(interval=interval),
        "ram_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage(SYSTEM_DRIVE).percent,
    }


def get_top_processes(limit: int = 5) -> list[dict]:
    """Возвращает топ процессов по использованию памяти."""
    processes = []
    for proc in psutil.process_iter(["name", "memory_info"]):
        mem = proc.info["memory_info"]
        if mem is None:  # при отказе в доступе psutil кладёт None, а не бросает исключение
            continue
        processes.append({"name": proc.info["name"] or f"PID {proc.pid}",
                          "mem_mb": mem.rss / 1024 / 1024})
    processes.sort(key=lambda p: p["mem_mb"], reverse=True)
    return processes[:limit]
