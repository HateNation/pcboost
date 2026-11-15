import os
import tempfile
from pathlib import Path


def find_temp_files() -> list[Path]:
    """Собирает файлы из временной папки пользователя (ничего не удаляя)."""
    temp_dir = Path(tempfile.gettempdir())
    return [p for p in temp_dir.rglob("*") if p.is_file()]


def clean_temp(dry_run: bool = True) -> tuple[int, int]:
    """Удаляет временные файлы. По умолчанию только считает (dry_run).
    Возвращает (удалено_файлов, освобождено_байт)."""
    count, freed = 0, 0
    for path in find_temp_files():
        try:
            size = path.stat().st_size
            if not dry_run:
                path.unlink()
            count += 1
            freed += size
        except (PermissionError, OSError):
            continue  # файл занят системой или программой, пропускаем
    return count, freed