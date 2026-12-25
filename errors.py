import json
import subprocess

# Шаблон PowerShell-команды. Подставляются только числа, поэтому внедрить в неё чужой код нельзя.
# Если событий нет, Get-WinEvent бросает NoMatchingEventsFound: это не ошибка, а пустой результат.
PS_TEMPLATE = (
    "[Console]::OutputEncoding=[Text.Encoding]::UTF8;"
    "try { $ev = Get-WinEvent -FilterHashtable @{LogName='System','Application';Level=1,2;"
    "StartTime=(Get-Date).AddDays(-__DAYS__)} -MaxEvents __LIMIT__ -ErrorAction Stop } "
    "catch { if ($_.FullyQualifiedErrorId -like 'NoMatchingEventsFound*') { exit 0 }; exit 1 };"
    "$ev | Select-Object @{n='time';e={$_.TimeCreated.ToString('yyyy-MM-dd HH:mm')}},"
    "@{n='source';e={$_.ProviderName}},@{n='id';e={$_.Id}},"
    "@{n='level';e={$_.Level}},@{n='message';e={$_.Message}} | "
    "ConvertTo-Json -Compress"
)


DEFAULT_DAYS = 7


def get_errors(days: int = DEFAULT_DAYS, limit: int = 100) -> list[dict]:
    """Читает критические события и ошибки из журнала Windows."""
    script = PS_TEMPLATE.replace("__DAYS__", str(int(days))).replace("__LIMIT__", str(int(limit)))
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True, timeout=60,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except (OSError, subprocess.TimeoutExpired):
        raise RuntimeError("Не удалось запустить PowerShell или он завис")

    if result.returncode != 0:
        raise RuntimeError("PowerShell не смог прочитать журнал событий")

    text = result.stdout.decode("utf-8-sig", errors="replace").strip()
    if not text:
        return []  # ошибок за период нет

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise RuntimeError("Не удалось разобрать ответ журнала")

    if isinstance(data, dict):  # одна запись PowerShell отдаёт не списком
        data = [data]

    return [
        {
            "time": str(item.get("time") or ""),
            "source": str(item.get("source") or "Неизвестно"),
            "id": item.get("id"),
            "level": int(item.get("level") or 2),
            "message": str(item.get("message") or ""),
        }
        for item in data
    ]


def group_errors(events: list[dict]) -> list[dict]:
    """Склеивает повторяющиеся ошибки: критические выше, внутри уровня чаще встречающиеся выше."""
    groups: dict[tuple, dict] = {}
    for e in events:
        key = (e["source"], e["id"])
        g = groups.setdefault(key, {"source": e["source"], "id": e["id"], "count": 0,
                                    "last": "", "level": e["level"], "message": ""})
        g["count"] += 1
        g["level"] = min(g["level"], e["level"])  # 1 (критическая) важнее 2 (ошибка)
        if e["time"] >= g["last"]:
            g["last"] = e["time"]
            lines = e["message"].strip().splitlines()
            g["message"] = lines[0] if lines else ""
    return sorted(groups.values(), key=lambda g: (g["level"], -g["count"]))