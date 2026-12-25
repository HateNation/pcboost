import threading
import customtkinter as ctk

from theme import SURFACE, TEXT, TEXT_DIM, GOOD, WARN, BAD, FONT
from errors import DEFAULT_DAYS, get_errors, group_errors

LEVEL_STYLE = {1: ("Критическая", BAD), 2: ("Ошибка", WARN)}


class ErrorsView(ctk.CTkFrame):
    """Вкладка с ошибками из журнала Windows."""

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.busy = False

        self.summary = ctk.CTkLabel(self, text="", wraplength=360, font=(FONT, 13))
        self.summary.pack(pady=(10, 6))
        self.btn = ctk.CTkButton(self, text="Проверить ошибки", height=36, width=240,
                                 command=self.scan)
        self.btn.pack(pady=4)
        self.list = ctk.CTkScrollableFrame(self, width=340)
        self.list.pack(fill="both", expand=True, pady=(8, 0))

        self.after(300, self.scan)  # первая проверка сама, чтобы вкладка не была пустой

    def scan(self):
        if self.busy:
            return
        self.busy = True
        self.btn.configure(state="disabled")
        self.summary.configure(text="Читаю журнал Windows...")

        def worker():
            try:
                events = get_errors()
                groups = group_errors(events)
                self.after(0, lambda: self.show(events, groups))
            except RuntimeError as exc:
                msg = str(exc)  # сохраняем текст: переменная exc исчезнет после блока except
                self.after(0, lambda: self.fail(msg))
            except Exception as exc:  # неожиданный сбой не должен оставить кнопку выключенной
                msg = f"Ошибка при чтении журнала: {exc}"
                self.after(0, lambda: self.fail(msg))

        threading.Thread(target=worker, daemon=True).start()

    def clear(self):
        for widget in self.list.winfo_children():
            widget.destroy()

    def show(self, events, groups):
        self.clear()
        critical = sum(1 for e in events if e["level"] == 1)
        if not events:
            self.summary.configure(text=f"За {DEFAULT_DAYS} дней ошибок не найдено", text_color=GOOD)
        else:
            self.summary.configure(
                text=f"Записей за {DEFAULT_DAYS} дней: {len(events)} (критических: {critical}). "
                     f"Разных проблем: {len(groups)}",
                text_color=TEXT)
            for g in groups[:30]:
                self.add_row(g)
        self.finish()

    def fail(self, message: str):
        self.clear()
        self.summary.configure(text=message, text_color=BAD)
        self.finish()

    def finish(self):
        self.busy = False
        self.btn.configure(state="normal")

    def add_row(self, g):
        name, color = LEVEL_STYLE.get(g["level"], LEVEL_STYLE[2])
        card = ctk.CTkFrame(self.list, fg_color=SURFACE, corner_radius=12)
        card.pack(fill="x", pady=5, padx=2)

        # цветная полоска слева показывает серьёзность с первого взгляда
        ctk.CTkFrame(card, width=5, fg_color=color, corner_radius=3).pack(
            side="left", fill="y", padx=(8, 0), pady=10)
        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(side="left", fill="both", expand=True, padx=8, pady=4)

        ctk.CTkLabel(body, text=f"{name}  ·  ×{g['count']}", text_color=color,
                     font=(FONT, 12, "bold")).pack(anchor="w", pady=(6, 0))
        ctk.CTkLabel(body, text=f"{g['source']} (код {g['id']})", wraplength=290,
                     justify="left", text_color=TEXT, font=(FONT, 13, "bold")).pack(anchor="w")
        if g["message"]:
            ctk.CTkLabel(body, text=g["message"][:140], wraplength=290, justify="left",
                         text_color=TEXT_DIM).pack(anchor="w")
        ctk.CTkLabel(body, text=f"Последний раз: {g['last']}", text_color=TEXT_DIM,
                     font=(FONT, 11)).pack(anchor="w", pady=(0, 6))