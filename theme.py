BG = "#14161c"         # фон окна
SURFACE = "#1c1f27"    # карточки и графики
SURFACE_2 = "#252935"  # дорожка кольца, вложенные элементы
BORDER = "#2e3340"     # линии и рамки
TEXT = "#e8eaf0"       # основной текст
TEXT_DIM = "#8a90a2"   # второстепенный текст
ACCENT = "#5b8cff"     # главный акцентный цвет
PURPLE = "#b36bff"
GOOD = "#3ecf8e"
WARN = "#f0b429"
BAD = "#ef5b5b"
FONT = "Segoe UI"


def mix(color: str, other: str, ratio: float) -> str:
    """Смешивает два цвета #rrggbb: ratio=0 даёт color, ratio=1 даёт other."""
    c = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    o = [int(other[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(a + (b - a) * ratio):02x}" for a, b in zip(c, o))