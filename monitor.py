import psutil


def get_system_stats(interval: float | None = 1) -> dict:
    """Возвращает текущую загрузку CPU, RAM и диска C:."""
    return {
        "cpu_percent": psutil.cpu_percent(interval=interval),
        "ram_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage("C:\\").percent,
    }


def get_top_processes(limit: int = 5) -> list[dict]:
    """Возвращает топ процессов по использованию памяти."""
    processes = []
    for proc in psutil.process_iter(["name", "memory_info"]):
        try:
            mem_mb = proc.info["memory_info"].rss / 1024 / 1024
            processes.append({"name": proc.info["name"], "mem_mb": mem_mb})
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue  # процесс завершился или недоступен, пропускаем
    processes.sort(key=lambda p: p["mem_mb"], reverse=True)
    return processes[:limit]


def print_top_processes(limit: int = 5) -> None:
    print(f"\nТоп-{limit} процессов по памяти:")
    for p in get_top_processes(limit):
        print(f"  {p['name']:<30} {p['mem_mb']:.0f} МБ")


def print_stats() -> None:
    stats = get_system_stats()
    print(f"CPU:  {stats['cpu_percent']}%")
    print(f"RAM:  {stats['ram_percent']}%")
    print(f"Диск: {stats['disk_percent']}%")
    