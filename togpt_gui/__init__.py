import sys
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tkinter import filedialog, messagebox

import pyperclip

from toGPT import format_output


BACKGROUND = "#151822"
SURFACE = "#1d2230"
TEXT = "#f3f4fb"
MUTED = "#aab4cc"
ACCENT = "#b6b2ff"
MODES = (
    ("Всё", "both"),
    ("Структура", "structure"),
)


class CopyWindow:
    def __init__(self, root, drop_type):
        self.root = root
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.pending = None
        self.dragging = False
        self.mode = tk.StringVar(value="both")
        self.scale = root.winfo_fpixels("1i") / 96
        self.status = "или нажмите для выбора"
        self.status_color = MUTED
        px = self.px

        root.title("toGPT")
        root.geometry(f"{px(330)}x{px(154)}")
        root.minsize(px(300), px(140))
        root.configure(background=BACKGROUND)
        if sys.platform == "win32":
            root.iconbitmap(str(Path(__file__).with_name("copy-files.ico")))
        root.protocol("WM_DELETE_WINDOW", self.close)

        modes = tk.Frame(root, background=BACKGROUND)
        modes.pack(anchor="w", padx=px(12), pady=(px(9), px(6)))
        for label, value in MODES:
            tk.Radiobutton(
                modes, text=label, value=value, variable=self.mode,
                font=("Segoe UI", 10), foreground=TEXT, background=BACKGROUND,
                selectcolor=SURFACE, activeforeground=TEXT, activebackground=BACKGROUND,
                highlightbackground=BACKGROUND, highlightcolor=ACCENT,
            ).pack(side="left", padx=(0, px(8)))

        self.zone = tk.Canvas(
            root, height=px(96), background=BACKGROUND, cursor="hand2", takefocus=True,
            highlightthickness=1, highlightbackground=BACKGROUND, highlightcolor=ACCENT,
        )
        self.zone.pack(fill="both", expand=True, padx=px(12), pady=(0, px(12)))
        self.zone.bind("<Configure>", self.draw_zone)
        self.zone.bind("<ButtonRelease-1>", self.open_picker)
        self.zone.bind("<Return>", self.open_picker)
        self.zone.bind("<space>", self.open_picker)
        self.zone.drop_target_register(drop_type)
        self.zone.dnd_bind("<<DropEnter>>", self.on_enter)
        self.zone.dnd_bind("<<DropLeave>>", self.on_leave)
        self.zone.dnd_bind("<<Drop>>", self.on_drop)

        self.picker = tk.Menu(root, tearoff=False)
        self.picker.add_command(label="Выбрать файлы…", command=self.choose_files)
        self.picker.add_command(label="Выбрать папку…", command=self.choose_folder)

    def px(self, value):
        return round(value * self.scale)

    def open_picker(self, event):
        self.zone.focus_set()
        x = self.zone.winfo_rootx() + self.px(8)
        y = self.zone.winfo_rooty() + self.zone.winfo_height()
        try:
            self.picker.tk_popup(x, y)
        finally:
            self.picker.grab_release()

    def choose_files(self):
        paths = filedialog.askopenfilenames(parent=self.root, title="Выбрать файлы")
        if paths:
            self.copy_paths(paths)

    def choose_folder(self):
        path = filedialog.askdirectory(parent=self.root, title="Выбрать папку", mustexist=True)
        if path:
            self.copy_paths((path,))

    def draw_zone(self, event=None):
        zone = self.zone
        px = self.px
        width, height = zone.winfo_width(), zone.winfo_height()
        x, y = width // 2, height // 2
        surface = "#292b47" if self.dragging else SURFACE
        zone.delete("all")
        zone.create_rectangle(
            2, 2, width - 2, height - 2,
            fill=surface, outline=ACCENT if self.dragging else "#4b556f", width=1,
        )
        zone.create_rectangle(
            x - px(10), y - px(34), x + px(3), y - px(19),
            fill=ACCENT, width=0,
        )
        zone.create_rectangle(
            x - px(3), y - px(29), x + px(10), y - px(14),
            fill=TEXT, outline=surface, width=px(2),
        )
        zone.create_text(
            x, y + px(2), text="Отпустите файлы" if self.dragging else "Перетащите файлы или папку",
            font=("Segoe UI", 11, "bold"), fill=TEXT,
        )
        if not self.dragging:
            zone.create_text(x, y + px(22), text=self.status, font=("Segoe UI", 9), fill=self.status_color)

    def show_status(self, text, color=MUTED):
        self.status = text
        self.status_color = color
        self.draw_zone()

    def on_enter(self, event):
        self.dragging = True
        self.draw_zone()
        return "copy"

    def on_leave(self, event):
        self.dragging = False
        self.draw_zone()

    def on_drop(self, event):
        self.on_leave(event)
        paths = self.root.tk.splitlist(event.data)
        if not paths:
            return "refuse_drop"
        self.copy_paths(paths)
        return "copy"

    def copy_paths(self, paths):
        if self.pending is None:
            self.root.after(25, self.finish_copy)
        else:
            self.pending.cancel()
        self.pending = self.executor.submit(format_output, paths, self.mode.get())
        self.show_status("Читаю файлы…")

    def finish_copy(self):
        if not self.pending.done():
            self.root.after(25, self.finish_copy)
            return

        finished, self.pending = self.pending, None
        try:
            output = finished.result()
            if not output:
                self.show_status("Нет доступных файлов или папок.")
                return
            pyperclip.copy(output)
        except (OSError, ValueError, pyperclip.PyperclipException):
            self.show_status("Не удалось скопировать", "#ffb0ad")
        else:
            self.show_status("В буфере обмена", "#a0dfbd")

    def close(self):
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()


def main():
    if sys.platform == "win32":
        from ctypes import windll

        windll.user32.SetProcessDPIAware()

    try:
        from tkinterdnd2 import DND_FILES, TkinterDnD
    except ImportError:
        messagebox.showerror("toGPT", "Установите приложение с дополнительным набором зависимостей [gui].")
        return 1

    root = TkinterDnD.Tk()
    CopyWindow(root, DND_FILES)
    root.mainloop()
    return 0
