from theme import GOOD, WARN, BAD

def calculate_score(ram_percent: float, disk_percent: float, junk_bytes: int) -> int:
    """Оценка здоровья ПК от 0 до 100: чем меньше проблем, тем выше."""
    score = 100.0
    score -= min(max(ram_percent - 60, 0) * 0.8, 32)           # память занята больше 60%
    score -= min(max(disk_percent - 70, 0) * 0.6, 18)          # диск заполнен больше 70%
    score -= min(junk_bytes / 1024 / 1024 / 40, 25)            # каждые 40 МБ мусора = -1 балл
    return round(max(score, 0))


def describe(score: int) -> tuple[str, str]:
    """Возвращает (подпись, цвет) для оценки."""
    if score >= 85:
        return "Отлично", GOOD
    if score >= 60:
        return "Нормально", WARN
    return "Нужна очистка", BAD