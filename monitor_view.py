from collections import deque
import threading
import tkinter as tk
import customtkinter as ctk
from theme import SURFACE, BORDER, TEXT, TEXT_DIM, ACCENT, PURPLE, FONT, mix

from monitor import get_system_stats, get_top_processes

HISTORY = 60  # сколько секунд истории показываем


class Graph(tk.Canvas):
    """Линейный график последних значений от 0 до 100% с заливкой под линией."""

    def __init__(self, parent, label, color, width=360, height=110):
        super().__init__(parent, width=width, height=height, bg=SURFACE, highlightthickness=0)
        self.gw, self.gh = width, height
        self.label, self.color = label, color
        self.fill = mix(color, SURFACE, 0.8)   # тёмный оттенок цвета линии для заливки
        self.values = deque([0] * HISTORY, maxlen=HISTORY)
        self.redraw()

    def push(self, value: float):
        self.values.append(value)
        self.redraw()

    def redraw(self):
        self.delete("all")
        for pct in (25, 50, 75):  # линии сетки
            y = self.gh - self.gh * pct / 100
            self.create_line(0, y, self.gw, y, fill=BORDER)

        step = self.gw / (HISTORY - 1)
        points = []
        for i, v in enumerate(self.values):
            points += [i * step, self.gh - (self.gh - 4) * v / 100 - 2]

        # заливка: контур графика + два нижних угла
        self.create_polygon(*points, self.gw, self.gh, 0, self.gh, fill=self.fill, outline="")
        self.create_line(*points, fill=self.color, width=2)
        self.create_text(12, 10, anchor="nw", text=self.label, fill=TEXT_DIM, font=(FONT, 11))
        self.create_text(self.gw - 12, 8, anchor="ne", text=f"{self.values[-1]:.0f}%",
                         fill=self.color, font=(FONT, 20, "bold"))


class LiveMonitor(ctk.CTkFrame):
    """Вкладка с живыми графиками и списком тяжёлых процессов."""

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.tick = 0
        self.procs_busy = False

        self.cpu = Graph(self, "Процессор", ACCENT)
        self.cpu.pack(pady=(10, 6))
        self.ram = Graph(self, "Память", PURPLE)
        self.ram.pack(pady=6)

        ctk.CTkLabel(self, text="Топ процессов по памяти", text_color=TEXT,
                     font=(FONT, 14, "bold")).pack(pady=(12, 4))
        self.procs = ctk.CTkTextbox(self, height=130, width=360, corner_radius=12,
                                    fg_color=SURFACE, text_color=TEXT,
                                    font=("Consolas", 12), state="disabled")
        self.procs.pack(pady=(4, 8))

        self.update_view()

    def update_view(self):
        try:
            stats = get_system_stats(interval=None)
            self.cpu.push(stats["cpu_percent"])
            self.ram.push(stats["ram_percent"])

            # список процессов обновляем реже и в фоне: обход процессов занимает заметное время
            if self.tick % 3 == 0 and not self.procs_busy:
                self.procs_busy = True
                threading.Thread(target=self.load_processes, daemon=True).start()
        except Exception:
            pass  # разовый сбой не должен останавливать обновление графиков
        finally:
            self.tick += 1
            self.after(1000, self.update_view)

    def load_processes(self):
        """Выполняется в фоновом потоке."""
        try:
            lines = [f"{p['name'][:26]:<26} {p['mem_mb']:>6.0f} МБ"
                     for p in get_top_processes(5)]
        except Exception:
            lines = None
        self.after(0, lambda: self.show_processes(lines))

    def show_processes(self, lines):
        self.procs_busy = False
        if lines is None:
            return
        self.procs.configure(state="normal")
        self.procs.delete("1.0", "end")
        self.procs.insert("1.0", "\n".join(lines))
        self.procs.configure(state="disabled")
