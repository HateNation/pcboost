import tempfile
import time
from pathlib import Path

MIN_AGE_HOURS = 24  # свежие файлы могут быть нужны работающим программам и установщикам


def find_temp_files(min_age_hours: float = MIN_AGE_HOURS) -> list[Path]:
    """Собирает файлы из временной папки пользователя старше min_age_hours (ничего не удаляя)."""
    temp_dir = Path(tempfile.gettempdir())
    cutoff = time.time() - min_age_hours * 3600
    files = []
    for p in temp_dir.rglob("*"):
        try:
            if p.is_file() and p.stat().st_mtime < cutoff:
                files.append(p)
        except OSError:
            continue  # файл исчез или недоступен
    return files


def clean_temp(dry_run: bool = True) -> tuple[int, int]:
    """Удаляет старые временные файлы. По умолчанию только считает (dry_run).
    Возвращает (удалено_файлов, освобождено_байт)."""
    count, freed = 0, 0
    for path in find_temp_files():
        try:
            size = path.stat().st_size
            if not dry_run:
                path.unlink()
            count += 1
            freed += size
        except OSError:
            continue  # файл занят системой или программой, пропускаем
    return count, freed
