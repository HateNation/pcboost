import math
import threading
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from monitor import get_system_stats
from cleaner import clean_temp
from health import calculate_score, describe
from monitor_view import LiveMonitor
from errors_view import ErrorsView
from theme import BG, SURFACE, SURFACE_2, BORDER, TEXT, TEXT_DIM, ACCENT, GOOD, BAD, FONT, mix

CX, CY, R = 140, 140, 120   # центр и радиус кольца на холсте 280x280
RING_WIDTH = 18


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PCBoost")
        self.geometry("420x720")
        self.resizable(False, False)
        self.configure(fg_color=BG)

        self.shown = 0          # число, которое сейчас нарисовано
        self.target = 0         # число, к которому анимируем
        self.animating = False
        self.busy = False

        ctk.CTkLabel(self, text="PCBoost", font=(FONT, 24, "bold"),
                     text_color=TEXT).pack(pady=(15, 0))

        # --- Вкладки ---
        tabs = ctk.CTkTabview(
            self, fg_color=BG, text_color=TEXT,
            segmented_button_fg_color=SURFACE,
            segmented_button_selected_color=ACCENT,
            segmented_button_selected_hover_color=ACCENT,
            segmented_button_unselected_color=SURFACE,
            segmented_button_unselected_hover_color=SURFACE_2,
        )
        tabs.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        errors = tabs.add("Ошибки")
        live = tabs.add("Мониторинг")
        home = tabs.add("Ускорение")
        ErrorsView(errors).pack(fill="both", expand=True)
        LiveMonitor(live).pack(fill="both", expand=True)
        tabs.set("Ускорение")

        # --- Экран ускорения ---
        self.build_ring(home)
        self.build_tiles(home)

        self.result = ctk.CTkLabel(home, text="", font=(FONT, 14, "bold"), text_color=GOOD)
        self.result.pack(pady=5)

        self.boost_btn = ctk.CTkButton(
            home, text="Ускорить", height=50, width=260, corner_radius=25,
            font=(FONT, 18, "bold"), fg_color=ACCENT,
            hover_color=mix(ACCENT, "#ffffff", 0.15), command=self.boost)
        self.boost_btn.pack(pady=(12, 8))
        self.rescan_btn = ctk.CTkButton(
            home, text="Обновить анализ", height=34, width=260, corner_radius=17,
            fg_color="transparent", border_width=1, border_color=BORDER,
            text_color=TEXT_DIM, hover_color=SURFACE, command=self.analyze)
        self.rescan_btn.pack()

        self.analyze()

    # ---------- Построение интерфейса ----------
    def build_ring(self, parent):
        c = tk.Canvas(parent, width=280, height=280, bg=BG, highlightthickness=0)
        c.pack(pady=10)
        box = (CX - R, CY - R, CX + R, CY + R)

        c.create_oval(*box, outline=SURFACE_2, width=RING_WIDTH)  # дорожка
        # два более широких слоя позади основной дуги дают эффект свечения
        self.glow_outer = c.create_arc(*box, start=90, extent=0, style="arc",
                                       outline=BG, width=RING_WIDTH + 14)
        self.glow_inner = c.create_arc(*box, start=90, extent=0, style="arc",
                                       outline=BG, width=RING_WIDTH + 7)
        self.arc = c.create_arc(*box, start=90, extent=0, style="arc",
                                outline=GOOD, width=RING_WIDTH)

        # кружки на концах дуги делают её скруглённой
        cap = RING_WIDTH / 2
        self.cap_start = c.create_oval(CX - cap, CY - R - cap, CX + cap, CY - R + cap,
                                       fill=GOOD, outline="", state="hidden")
        self.cap_end = c.create_oval(0, 0, 0, 0, fill=GOOD, outline="", state="hidden")

        self.score_text = c.create_text(CX, CY - 15, text="…", fill=TEXT,
                                        font=(FONT, 56, "bold"))
        self.caption = c.create_text(CX, CY + 45, text="Анализ...", fill=TEXT_DIM,
                                     font=(FONT, 14))
        self.canvas = c

    def build_tiles(self, parent):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(pady=(0, 8))
        self.tiles = {}
        for key, title in (("ram", "Память"), ("disk", "Диск C:"), ("junk", "Мусор")):
            tile = ctk.CTkFrame(row, fg_color=SURFACE, corner_radius=12, width=104, height=64)
            tile.pack(side="left", padx=5)
            tile.pack_propagate(False)
            value = ctk.CTkLabel(tile, text="–", font=(FONT, 18, "bold"), text_color=TEXT)
            value.pack(pady=(11, 0))
            ctk.CTkLabel(tile, text=title, font=(FONT, 11), text_color=TEXT_DIM).pack()
            self.tiles[key] = value

    # ---------- Рисование и анимация кольца ----------
    def draw(self, value: int):
        _, color = describe(value)
        extent = -min(value / 100 * 360, 359.9)

        self.canvas.itemconfigure(self.glow_outer, extent=extent, outline=mix(color, BG, 0.85))
        self.canvas.itemconfigure(self.glow_inner, extent=extent, outline=mix(color, BG, 0.7))
        self.canvas.itemconfigure(self.arc, extent=extent, outline=color)

        # положение кружка на конце дуги: угол отсчитываем от верхней точки по часовой стрелке
        angle = math.radians(90 - value / 100 * 360)
        x, y = CX + R * math.cos(angle), CY - R * math.sin(angle)
        cap = RING_WIDTH / 2
        self.canvas.coords(self.cap_end, x - cap, y - cap, x + cap, y + cap)

        state = "normal" if value > 0 else "hidden"
        for item in (self.cap_start, self.cap_end):
            self.canvas.itemconfigure(item, fill=color, state=state)
        self.canvas.itemconfigure(self.score_text, text=str(value))

    def set_score(self, score: int):
        self.target = score
        if not self.animating:
            self.animating = True
            self.animate()

    def animate(self):
        if self.shown == self.target:
            label, color = describe(self.target)
            self.canvas.itemconfigure(self.caption, text=label, fill=color)
            self.animating = False
            return
        self.shown += 1 if self.target > self.shown else -1
        self.draw(self.shown)
        self.after(15, self.animate)

    # ---------- Анализ ----------
    def analyze(self):
        if self.busy:
            return
        self.set_busy(True)
        self.canvas.itemconfigure(self.caption, text="Анализ...", fill=TEXT_DIM)
        self.result.configure(text="", text_color=GOOD)

        def worker():
            try:
                score, stats, junk = self.measure()
            except Exception as exc:
                msg = f"Не удалось выполнить анализ: {exc}"
                self.after(0, lambda: self.show_error(msg))
                return
            self.after(0, lambda: self.show_result(score, stats, junk))

        threading.Thread(target=worker, daemon=True).start()

    def measure(self):
        """Собирает показатели и считает оценку. Вызывается из фонового потока."""
        stats = get_system_stats(interval=None)
        _, junk = clean_temp(dry_run=True)
        score = calculate_score(stats["ram_percent"], stats["disk_percent"], junk)
        return score, stats, junk

    # ---------- Ускорение ----------
    def boost(self):
        if self.busy:
            return
        if not messagebox.askyesno("Подтверждение",
                                   "Удалить временные файлы старше суток? Это действие нельзя отменить."):
            return
        self.set_busy(True)
        self.canvas.itemconfigure(self.caption, text="Ускоряю...", fill=TEXT_DIM)
        before = self.target

        def worker():
            try:
                _, freed = clean_temp(dry_run=False)
                score, stats, junk = self.measure()
            except Exception as exc:
                msg = f"Не удалось выполнить очистку: {exc}"
                self.after(0, lambda: self.show_error(msg))
                return
            self.after(0, lambda: self.show_result(score, stats, junk,
                                                   before=before, freed=freed))

        threading.Thread(target=worker, daemon=True).start()

    # ---------- Показ результата ----------
    def show_result(self, score, stats, junk, before=None, freed=0):
        self.tiles["ram"].configure(text=f"{stats['ram_percent']:.0f}%")
        self.tiles["disk"].configure(text=f"{stats['disk_percent']:.0f}%")
        self.tiles["junk"].configure(text=f"{junk / 1024 / 1024:.0f} МБ")
        if before is not None:
            self.result.configure(
                text=f"Было {before} → стало {score}  ·  освобождено {freed / 1024 / 1024:.0f} МБ",
                text_color=GOOD)
        self.set_score(score)
        self.set_busy(False)

    def show_error(self, message: str):
        label, color = describe(self.shown)
        self.canvas.itemconfigure(self.caption, text=label, fill=color)
        self.result.configure(text=message, text_color=BAD)
        self.set_busy(False)

    def set_busy(self, busy: bool):
        self.busy = busy
        state = "disabled" if busy else "normal"
        self.boost_btn.configure(state=state)
        self.rescan_btn.configure(state=state)