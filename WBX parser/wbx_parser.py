import csv
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

# ═══════════════════════════════════════════════════════════════════
#  PALETTE  — deep navy / electric blue modern
# ═══════════════════════════════════════════════════════════════════
C = {
    "bg"        : "#0e1416",
    "surface"   : "#141d20",
    "surface2"  : "#1a2428",
    "surface3"  : "#202d32",
    "border"    : "#2a3d44",
    "border2"   : "#3a5560",
    "accent"    : "#4ecdc4",
    "accent2"   : "#38b2aa",
    "accent3"   : "#2a9d94",
    "ok"        : "#6fcf97",
    "danger"    : "#f87171",
    "warn"      : "#fcd34d",
    "text"      : "#dde8ea",
    "text2"     : "#7a9ea8",
    "text3"     : "#42606a",
    "sel_bg"    : "#1a3840",
    "sel_fg"    : "#7fe0d8",
    "chk_bg"    : "#152228",
    "row_a"     : "#111a1d",
    "row_b"     : "#141e22",
    "badge_bg"  : "#1a3038",
    "sort_asc"  : "#4ecdc4",
    "sort_desc" : "#f87171",
}

FONT_MONO   = ("Consolas", 12)
FONT_MONO_B = ("Consolas", 12, "bold")
FONT_TITLE  = ("Segoe UI", 13, "bold")
FONT_SMALL  = ("Segoe UI", 10)
FONT_SMALL_B= ("Segoe UI", 10, "bold")
FONT_LARGE  = ("Segoe UI", 26, "bold")
FONT_XLARGE = ("Segoe UI", 32, "bold")
FONT_LABEL  = ("Segoe UI", 9)
FONT_DETAIL = ("Consolas", 12)

FIELDS = ["group", "host", "login", "note", "pwd"]
FIELD_LABELS = {
    "group": "Група",
    "host" : "Хост",
    "login": "Логін",
    "note" : "Нотатка",
    "pwd"  : "Пароль",
}

SORTABLE_COLS = ("num", "group", "host", "login", "note", "pwd")


# ═══════════════════════════════════════════════════════════════════
#  CORE PARSER
# ═══════════════════════════════════════════════════════════════════

def read_binary_file(filepath):
    with open(filepath, "rb") as f:
        return f.read()


def parse_binary_data(data):
    result, current, i = [], {}, 0
    while i < len(data):
        if data[i:i+2] == b"\x00\x05":
            i += 2
            if data[i:i+5] == b"group":
                i += 5; s = i
                while i < len(data) and data[i+1:i+2] != b"\x00": i += 1
                current["group"] = data[s:i].decode("ascii", errors="replace")
            elif data[i:i+5] == b"login":
                i += 5; s = i
                while i < len(data) and data[i+1:i+2] != b"\x00": i += 1
                current["login"] = data[s:i].decode("ascii", errors="replace")
        elif data[i:i+2] == b"\x00\x04":
            i += 2
            if data[i:i+8] == b"typeaddr":
                while i < len(data) and data[i+1:i+2] != b"\x00": i += 1
            elif data[i:i+4] == b"host":
                i += 4; s = i
                while i < len(data) and data[i+1:i+2] != b"\x00": i += 1
                current["host"] = data[s:i].decode("ascii", errors="replace")
            elif data[i:i+4] == b"note":
                i += 4; s = i
                while i < len(data) and data[i+1:i+2] != b"\x00": i += 1
                current["note"] = data[s:i].decode("ascii", errors="replace")
        elif data[i:i+2] == b"\x00\x03" and data[i+2:i+5] == b"pwd":
            i += 5; s = i
            while i < len(data) and data[i+1:i+2] != b"\x00": i += 1
            current["pwd"] = data[s:i].decode("ascii", errors="replace")
        elif data[i:i+2] == b"\x00\x0b":
            result.append(current); current = {}; i += 2
        i += 1
    return result


def write_csv(rows, fields, filename):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fields})


def write_txt(rows, fields, filename):
    with open(filename, "w", encoding="utf-8") as f:
        for idx, entry in enumerate(rows, 1):
            f.write(f"{'─'*40}\n  Запис #{idx}\n{'─'*40}\n")
            for k in fields:
                v = entry.get(k, "")
                if v:
                    f.write(f"  {FIELD_LABELS.get(k,k):10}: {v}\n")
            f.write("\n")


# ═══════════════════════════════════════════════════════════════════
#  CUSTOM WIDGETS
# ═══════════════════════════════════════════════════════════════════


class FlatButton(tk.Frame):
    """
    Rounded-looking button: a Frame with coloured background acting as
    the pill shape, containing a Label that handles clicks.
    Works identically on Windows, macOS and Linux.
    """
    def __init__(self, parent, text, cmd, accent=False, danger=False,
                 small=False, ok=False, **kw):
        if accent:
            bg, fg, hbg = C["accent"], "#ffffff", C["accent2"]
        elif danger:
            bg, fg, hbg = "#2a1a28", C["danger"], "#3a1f30"
        elif ok:
            bg, fg, hbg = "#182e28", C["ok"], "#1e3830"
        else:
            bg, fg, hbg = C["surface3"], C["text2"], C["border"]

        self._bg  = bg
        self._hbg = hbg
        self._fg  = fg
        self._cmd = cmd

        px = 10 if small else 16
        py = 4  if small else 7
        font = FONT_SMALL_B if small else FONT_MONO_B

        # Strip kw keys that Frame doesn't accept (e.g. nothing special here)
        super().__init__(parent, bg=bg, padx=px, pady=py,
                         cursor="hand2", **kw)

        self._lbl = tk.Label(
            self, text=text, font=font,
            bg=bg, fg=fg,
            padx=0, pady=0,
            cursor="hand2",
        )
        self._lbl.pack()

        for w in (self, self._lbl):
            w.bind("<Enter>",          self._on_enter)
            w.bind("<Leave>",          self._on_leave)
            w.bind("<Button-1>",       self._on_press)
            w.bind("<ButtonRelease-1>",self._on_release)

    def _set_color(self, bg):
        self.config(bg=bg)
        self._lbl.config(bg=bg)

    def _on_enter(self, e):
        self._set_color(self._hbg)

    def _on_leave(self, e):
        self._set_color(self._bg)

    def _on_press(self, e):
        self._set_color(C["border2"])

    def _on_release(self, e):
        self._set_color(self._hbg)
        if self._cmd:
            self._cmd()

    def config(self, fg=None, **kw):
        if fg is not None:
            self._fg = fg
            self._lbl.config(fg=fg)
        super().config(**kw)








class HSep(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, bg=C["border"], height=1, **kw)

class VSep(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, bg=C["border"], width=1, **kw)


class StatusBadge(tk.Frame):
    """Small colored badge with icon and text."""
    def __init__(self, parent, icon, text_var, label, color, **kw):
        super().__init__(parent, bg=C["surface2"], padx=16, pady=0, **kw)
        tk.Label(self, text=label, bg=C["surface2"],
                 fg=C["text3"], font=FONT_LABEL).pack(anchor="w")
        row = tk.Frame(self, bg=C["surface2"])
        row.pack(anchor="w")
        tk.Label(row, text=icon, bg=C["surface2"],
                 fg=color, font=("Segoe UI Emoji", 11)).pack(side="left")
        tk.Label(row, textvariable=text_var, bg=C["surface2"],
                 fg=color, font=("Consolas", 24, "bold")).pack(side="left", padx=(4,0))


# ═══════════════════════════════════════════════════════════════════
#  SAVE DIALOG
# ═══════════════════════════════════════════════════════════════════

class SaveDialog(tk.Toplevel):
    def __init__(self, parent, data, fmt, selected_indices, pwd_hidden=False):
        super().__init__(parent)
        self.title("Параметри збереження")
        self.configure(bg=C["bg"])
        self.resizable(False, False)
        self.grab_set()
        self.result = None

        self._data       = data
        self._fmt        = fmt
        self._sel_idx    = selected_indices
        self._pwd_hidden = pwd_hidden

        self._build(len(data), len(selected_indices))
        self.update_idletasks()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        pw, ph = parent.winfo_width(),  parent.winfo_height()
        w, h   = self.winfo_width(),    self.winfo_height()
        self.geometry(f"+{px+(pw-w)//2}+{py+(ph-h)//2}")

    def _build(self, total, n_sel):
        # ── Header ───────────────────────────────────────────────
        hdr = tk.Frame(self, bg=C["surface"], padx=20, pady=16)
        hdr.pack(fill="x")
        left_h = tk.Frame(hdr, bg=C["surface"])
        left_h.pack(side="left")
        tk.Label(left_h, text="💾", bg=C["surface"],
                 fg=C["accent"], font=("Segoe UI Emoji", 18)).pack(side="left", padx=(0,10))
        tk.Label(left_h, text="Параметри збереження",
                 bg=C["surface"], fg=C["text"], font=FONT_TITLE).pack(side="left")

        fmt_badge = tk.Frame(hdr, bg=C["badge_bg"], padx=10, pady=4)
        fmt_badge.pack(side="right")
        tk.Label(fmt_badge, text=f".{self._fmt.upper()}",
                 bg=C["badge_bg"], fg=C["accent"], font=FONT_MONO_B).pack()

        HSep(self).pack(fill="x")

        body = tk.Frame(self, bg=C["bg"], padx=24, pady=20)
        body.pack(fill="both", expand=True)

        # ── Поля ─────────────────────────────────────────────────
        sec_label = tk.Frame(body, bg=C["bg"])
        sec_label.pack(anchor="w", fill="x", pady=(0,8))
        tk.Label(sec_label, text="ПОЛЯ ДЛЯ ЗБЕРЕЖЕННЯ",
                 bg=C["bg"], fg=C["text3"], font=FONT_LABEL).pack(side="left")
        tk.Frame(sec_label, bg=C["border"], height=1).pack(
            side="left", fill="x", expand=True, padx=(10,0))

        col_box = tk.Frame(body, bg=C["surface2"],
                           highlightthickness=1, highlightbackground=C["border"])
        col_box.pack(fill="x")

        self._field_vars = {}
        quick = tk.Frame(col_box, bg=C["surface2"], padx=14, pady=8)
        quick.pack(anchor="w")
        tk.Label(quick, text="Вибрати:", bg=C["surface2"],
                 fg=C["text3"], font=FONT_SMALL).pack(side="left", padx=(0,8))
        for txt, val in [("Всі", True), ("Жодного", False)]:
            FlatButton(quick, txt, lambda v=val: [var.set(v) for var in self._field_vars.values()],
                       small=True).pack(side="left", padx=2)

        HSep(col_box).pack(fill="x")

        fields_row = tk.Frame(col_box, bg=C["surface2"], padx=14, pady=10)
        fields_row.pack(fill="x")

        for i, f in enumerate(FIELDS):
            default = False if (f == "pwd" and self._pwd_hidden) else True
            var = tk.BooleanVar(value=default)
            self._field_vars[f] = var
            locked = f == "pwd" and self._pwd_hidden

            cell = tk.Frame(fields_row, bg=C["surface3"], padx=10, pady=6)
            cell.grid(row=0, column=i, padx=4, sticky="ew")

            cb = tk.Checkbutton(
                cell,
                text=FIELD_LABELS[f],
                variable=var,
                bg=C["surface3"], fg=C["text3"] if locked else C["text"],
                selectcolor=C["chk_bg"],
                activebackground=C["surface3"],
                activeforeground=C["accent"],
                font=FONT_MONO_B,
                relief="flat", bd=0,
                state="disabled" if locked else "normal",
            )
            cb.pack()
            if locked:
                tk.Label(cell, text="🔒", bg=C["surface3"],
                         fg=C["danger"], font=("Segoe UI Emoji", 9)).pack()

        if self._pwd_hidden:
            warn = tk.Frame(col_box, bg="#1a1010", padx=14, pady=8)
            warn.pack(fill="x")
            tk.Label(warn,
                     text="⚠  Паролі скриті — не будуть збережені",
                     bg="#1a1010", fg=C["danger"], font=FONT_SMALL_B).pack(anchor="w")

        tk.Frame(body, bg=C["bg"], height=16).pack()

        # ── Записи ───────────────────────────────────────────────
        sec2 = tk.Frame(body, bg=C["bg"])
        sec2.pack(anchor="w", fill="x", pady=(0,8))
        tk.Label(sec2, text="ЗАПИСИ ДЛЯ ЗБЕРЕЖЕННЯ",
                 bg=C["bg"], fg=C["text3"], font=FONT_LABEL).pack(side="left")
        tk.Frame(sec2, bg=C["border"], height=1).pack(
            side="left", fill="x", expand=True, padx=(10,0))

        mode_box = tk.Frame(body, bg=C["surface2"],
                            highlightthickness=1, highlightbackground=C["border"])
        mode_box.pack(fill="x")

        self._mode = tk.StringVar(value="all")
        options = [
            ("all",      f"Всі записи",          str(total),  C["accent"]),
            ("selected", f"Лише позначені",       str(n_sel),  C["ok"]),
            ("range",    f"Діапазон рядків",      "...",       C["warn"]),
        ]
        for val, label, count, color in options:
            row = tk.Frame(mode_box, bg=C["surface2"])
            row.pack(fill="x", padx=14, pady=4)
            rb = tk.Radiobutton(
                row, text=label, value=val,
                variable=self._mode,
                command=self._toggle_range,
                bg=C["surface2"], fg=C["text"],
                selectcolor=C["chk_bg"],
                activebackground=C["surface2"],
                activeforeground=C["accent"],
                font=FONT_MONO, relief="flat",
            )
            rb.pack(side="left")
            badge = tk.Label(row, text=f" {count} ",
                             bg=C["badge_bg"], fg=color,
                             font=FONT_SMALL_B, padx=6, pady=1)
            badge.pack(side="left", padx=6)

        # range row
        self._range_row = tk.Frame(body, bg=C["bg"])

        def mke(var):
            e = tk.Entry(self._range_row, textvariable=var, width=6,
                         bg=C["surface2"], fg=C["text"],
                         insertbackground=C["accent"],
                         relief="flat", bd=0, font=FONT_MONO,
                         justify="center",
                         highlightthickness=1,
                         highlightbackground=C["border"],
                         highlightcolor=C["accent"])
            return e

        self._from_var = tk.StringVar(value="1")
        self._to_var   = tk.StringVar(value=str(total))

        tk.Label(self._range_row, text="З рядка:", bg=C["bg"], fg=C["text2"],
                 font=FONT_SMALL).pack(side="left", padx=(0,6))
        mke(self._from_var).pack(side="left", ipady=5, padx=(0,12))
        tk.Label(self._range_row, text="по:", bg=C["bg"], fg=C["text2"],
                 font=FONT_SMALL).pack(side="left", padx=(0,6))
        mke(self._to_var).pack(side="left", ipady=5)
        tk.Label(self._range_row, text=f"  (1 – {total})",
                 bg=C["bg"], fg=C["text3"], font=FONT_SMALL).pack(side="left", padx=8)

        self._toggle_range()

        # footer
        HSep(self).pack(fill="x")
        foot = tk.Frame(self, bg=C["surface"], padx=16, pady=12)
        foot.pack(fill="x")
        FlatButton(foot, "✕  Скасувати", self.destroy,
                   small=True).pack(side="right", padx=(6,0))
        FlatButton(foot, "✔  Зберегти",  self._confirm,
                   accent=True, small=True).pack(side="right")

    def _toggle_range(self):
        if self._mode.get() == "range":
            self._range_row.pack(fill="x", pady=(10,0))
        else:
            self._range_row.pack_forget()

    def _confirm(self):
        sel_fields = [f for f in FIELDS if self._field_vars[f].get()]
        if not sel_fields:
            messagebox.showwarning("Увага", "Оберіть хоча б одне поле.", parent=self)
            return

        mode = self._mode.get()
        if mode == "all":
            rows = self._data
        elif mode == "selected":
            rows = [r for i, r in enumerate(self._data) if i in self._sel_idx]
            if not rows:
                messagebox.showwarning("Увага",
                    "Жодний запис не позначено.\nОберіть записи клікнувши ✔ у таблиці.",
                    parent=self)
                return
        else:
            try:
                fr = max(1, int(self._from_var.get()))
                to = min(len(self._data), int(self._to_var.get()))
            except ValueError:
                messagebox.showerror("Помилка", "Введіть коректні числа.", parent=self)
                return
            if fr > to:
                messagebox.showerror("Помилка", "Початковий рядок більший за кінцевий.")
                return
            rows = self._data[fr-1:to]

        self.result = ([{k: r.get(k,"") for k in sel_fields} for r in rows], sel_fields)
        self.destroy()


# ═══════════════════════════════════════════════════════════════════
#  MAIN APPLICATION
# ═══════════════════════════════════════════════════════════════════

class WBXApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("WBX Parser")
        self.geometry("1200x760")
        self.minsize(900, 580)
        self.configure(bg=C["bg"])

        self._data     = []
        self._iid_map  = {}
        self._selected = set()

        # Sort state: col → "asc" | "desc" | None
        self._sort_col = None
        self._sort_dir = None
        # Maps display iid → original data index
        self._display_order = []  # list of original indices in current display order

        self._input_path = tk.StringVar()
        self._status_var = tk.StringVar(value="Готовий  ·  Оберіть .wbx файл")
        self._count_var  = tk.StringVar(value="—")
        self._sel_var    = tk.StringVar(value="0")
        self._hide_pwd   = tk.BooleanVar(value=False)
        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", lambda *a: self._apply_filter())

        self._build_styles()
        self._build_ui()

    # ── styles ─────────────────────────────────────────────────────

    def _build_styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("TFrame", background=C["bg"])
        s.configure("Treeview",
            background=C["row_a"], foreground=C["text"],
            fieldbackground=C["row_a"], rowheight=34,
            font=FONT_MONO, borderwidth=0)
        s.configure("Treeview.Heading",
            background=C["surface2"], foreground=C["text2"],
            font=FONT_SMALL_B, relief="flat", padding=(6, 8))
        s.map("Treeview.Heading",
            background=[("active", C["surface3"])],
            foreground=[("active", C["accent"])])
        s.map("Treeview",
            background=[("selected", C["sel_bg"])],
            foreground=[("selected", C["sel_fg"])])
        for o in ("Vertical", "Horizontal"):
            s.configure(f"{o}.TScrollbar",
                background=C["surface2"], troughcolor=C["bg"],
                arrowcolor=C["text3"], borderwidth=0, arrowsize=12)

    # ── layout ─────────────────────────────────────────────────────

    def _build_ui(self):
        self.rowconfigure(0, weight=0)  # topbar
        self.rowconfigure(1, weight=0)  # filepicker
        self.rowconfigure(2, weight=0)  # sep
        self.rowconfigure(3, weight=0)  # pwd bar
        self.rowconfigure(4, weight=0)  # sep
        self.rowconfigure(5, weight=1)  # main
        self.rowconfigure(6, weight=0)  # footer
        self.columnconfigure(0, weight=1)

        self._build_topbar()
        self._build_filepicker()
        HSep(self).grid(row=2, column=0, sticky="ew")
        self._build_control_bar()
        HSep(self).grid(row=4, column=0, sticky="ew")
        self._build_main()
        self._build_footer()

    def _build_topbar(self):
        bar = tk.Frame(self, bg=C["surface"])
        bar.grid(row=0, column=0, sticky="ew")

        # Left: logo
        left = tk.Frame(bar, bg=C["surface"])
        left.pack(side="left", padx=20, pady=10)

        logo_frame = tk.Frame(left, bg=C["accent3"], padx=10, pady=6)
        logo_frame.pack(side="left", padx=(0, 14))
        tk.Label(logo_frame, text="WBX", bg=C["accent3"],
                 fg="#ffffff", font=("Segoe UI", 14, "bold")).pack()

        tk.Label(left, text="PARSER",
                 bg=C["surface"], fg=C["text"],
                 font=("Segoe UI", 14, "bold")).pack(side="left")

        # Right: counters
        right = tk.Frame(bar, bg=C["surface"])
        right.pack(side="right", padx=20, pady=8)

        # Selected badge
        sel_frame = tk.Frame(right, bg=C["surface2"], padx=16, pady=8)
        sel_frame.pack(side="right", padx=(8,0))
        tk.Label(sel_frame, text="ПОЗНАЧЕНО",
                 bg=C["surface2"], fg=C["text3"],
                 font=FONT_LABEL).pack(anchor="e")
        sel_row = tk.Frame(sel_frame, bg=C["surface2"])
        sel_row.pack(anchor="e")
        tk.Label(sel_row, text="✔ ",
                 bg=C["surface2"], fg=C["ok"],
                 font=("Segoe UI Emoji", 14)).pack(side="left")
        tk.Label(sel_row, textvariable=self._sel_var,
                 bg=C["surface2"], fg=C["ok"],
                 font=("Consolas", 26, "bold")).pack(side="left")

        VSep(right).pack(side="right", fill="y", padx=10, pady=6)

        # Records badge
        rec_frame = tk.Frame(right, bg=C["surface2"], padx=16, pady=8)
        rec_frame.pack(side="right")
        tk.Label(rec_frame, text="ЗАПИСІВ",
                 bg=C["surface2"], fg=C["text3"],
                 font=FONT_LABEL).pack(anchor="e")
        rec_row = tk.Frame(rec_frame, bg=C["surface2"])
        rec_row.pack(anchor="e")
        tk.Label(rec_row, text="≡ ",
                 bg=C["surface2"], fg=C["accent"],
                 font=("Consolas", 16, "bold")).pack(side="left")
        tk.Label(rec_row, textvariable=self._count_var,
                 bg=C["surface2"], fg=C["accent"],
                 font=("Consolas", 26, "bold")).pack(side="left")

    def _build_filepicker(self):
        bar = tk.Frame(self, bg=C["surface"], padx=16, pady=10)
        bar.grid(row=1, column=0, sticky="ew")
        bar.columnconfigure(1, weight=1)

        tk.Label(bar, text="ФАЙЛ",
                 bg=C["surface"], fg=C["text3"],
                 font=FONT_LABEL).grid(row=0, column=0, padx=(0,10), sticky="w")

        entry_frame = tk.Frame(bar, bg=C["surface2"],
                               highlightthickness=1, highlightbackground=C["border"])
        entry_frame.grid(row=0, column=1, sticky="ew", padx=(0,10))
        entry_frame.columnconfigure(0, weight=1)

        e = tk.Entry(entry_frame, textvariable=self._input_path,
                     bg=C["surface2"], fg=C["text"],
                     insertbackground=C["accent"],
                     relief="flat", bd=0, font=FONT_MONO)
        e.grid(row=0, column=0, sticky="ew", padx=10, ipady=8)
        entry_frame.bind("<FocusIn>", lambda ev:
            entry_frame.config(highlightbackground=C["accent"]))
        entry_frame.bind("<FocusOut>", lambda ev:
            entry_frame.config(highlightbackground=C["border"]))

        FlatButton(bar, "📂  Вибрати файл", self._choose_file,
                   accent=True).grid(row=0, column=2)

    def _build_control_bar(self):
        """Рядок з паролем, пошуком і кнопками вибору."""
        bar = tk.Frame(self, bg=C["surface2"], padx=16, pady=0)
        bar.grid(row=3, column=0, sticky="ew")

        # Pwd toggle
        pwd_frame = tk.Frame(bar, bg=C["surface2"])
        pwd_frame.pack(side="left", pady=8)

        self._pwd_cb = tk.Checkbutton(
            pwd_frame,
            text="🔒  Скрити паролі",
            variable=self._hide_pwd,
            command=self._on_hide_pwd_toggle,
            bg=C["surface2"], fg=C["text"],
            selectcolor=C["chk_bg"],
            activebackground=C["surface2"],
            activeforeground=C["danger"],
            font=FONT_MONO_B,
            relief="flat", bd=0, cursor="hand2",
            padx=0, pady=8,
        )
        self._pwd_cb.pack(side="left")

        self._pwd_status_lbl = tk.Label(
            pwd_frame, text="",
            bg=C["surface2"], fg=C["danger"],
            font=FONT_SMALL_B,
        )
        self._pwd_status_lbl.pack(side="left", padx=(8, 0))

        VSep(bar).pack(side="left", fill="y", padx=16, pady=6)

        # Search
        search_frame = tk.Frame(bar, bg=C["surface2"])
        search_frame.pack(side="left", pady=8)
        tk.Label(search_frame, text="🔍",
                 bg=C["surface2"], fg=C["text2"],
                 font=("Segoe UI Emoji", 11)).pack(side="left", padx=(0,6))
        search_entry_wrap = tk.Frame(search_frame, bg=C["surface3"],
                                     highlightthickness=1, highlightbackground=C["border"])
        search_entry_wrap.pack(side="left")
        self._search_entry = tk.Entry(
            search_entry_wrap,
            textvariable=self._search_var,
            bg=C["surface3"], fg=C["text"],
            insertbackground=C["accent"],
            relief="flat", bd=0, font=FONT_MONO,
            width=22,
        )
        self._search_entry.pack(padx=8, ipady=6)
        search_entry_wrap.bind("<FocusIn>", lambda e:
            search_entry_wrap.config(highlightbackground=C["accent"]))

        FlatButton(search_frame, "✕", lambda: self._search_var.set(""),
                   small=True).pack(side="left", padx=(4,0))

        VSep(bar).pack(side="left", fill="y", padx=16, pady=6)

        # Selection buttons
        sel_frame = tk.Frame(bar, bg=C["surface2"])
        sel_frame.pack(side="left", pady=8)
        tk.Label(sel_frame, text="ВИБІР:",
                 bg=C["surface2"], fg=C["text3"],
                 font=FONT_LABEL).pack(side="left", padx=(0,8))
        for txt, cmd in [
            ("☑ Всі",         self._select_all),
            ("☐ Жодного",     self._deselect_all),
            ("⇄ Інвертувати", self._invert_sel),
        ]:
            FlatButton(sel_frame, txt, cmd, small=True).pack(side="left", padx=3)

        # Clear on right
        FlatButton(bar, "🗑  Очистити", self._clear,
                   danger=True, small=True).pack(side="right", pady=8)

    def _build_main(self):
        main = tk.Frame(self, bg=C["bg"])
        main.grid(row=5, column=0, sticky="nsew", padx=12, pady=10)
        main.columnconfigure(0, weight=3)
        main.columnconfigure(1, weight=0)
        main.columnconfigure(2, weight=2)
        main.rowconfigure(0, weight=1)

        self._build_tree_panel(main)
        VSep(main).grid(row=0, column=1, sticky="ns", padx=8)
        self._build_detail_panel(main)

    # ── table panel ────────────────────────────────────────────────

    def _build_tree_panel(self, parent):
        frame = tk.Frame(parent, bg=C["bg"])
        frame.grid(row=0, column=0, sticky="nsew")
        frame.rowconfigure(1, weight=1)
        frame.columnconfigure(0, weight=1)

        # Table header label
        hdr = tk.Frame(frame, bg=C["bg"], pady=4)
        hdr.grid(row=0, column=0, columnspan=2, sticky="ew")
        tk.Label(hdr, text="ТАБЛИЦЯ РЕЗУЛЬТАТІВ",
                 bg=C["bg"], fg=C["text3"], font=FONT_LABEL).pack(side="left")
        sort_hint = tk.Label(hdr, text="  ↕ клік на заголовок для сортування",
                             bg=C["bg"], fg=C["text3"], font=FONT_LABEL)
        sort_hint.pack(side="left")

        # Sort indicator
        self._sort_indicator = tk.Label(hdr, text="",
                                        bg=C["bg"], fg=C["accent"], font=FONT_SMALL_B)
        self._sort_indicator.pack(side="left", padx=6)

        # Reset sort button
        self._reset_sort_btn = FlatButton(
            hdr, "↺ скинути", self._reset_sort, small=True)
        # (hidden initially)

        cols = ("mark", "num", "group", "host", "login", "note", "pwd")
        self._tree = ttk.Treeview(frame, columns=cols, show="headings",
                                  selectmode="extended")

        col_cfg = {
            "mark" : ("✔",       36,  "center", False),
            "num"  : ("#",       46,  "center", True),
            "group": ("Група",   90,  "w",      True),
            "host" : ("Хост",   150,  "w",      True),
            "login": ("Логін",  120,  "w",      True),
            "note" : ("Нотатка",90,  "w",      True),
            "pwd"  : ("Пароль", 120,  "w",      True),
        }
        for c, (lbl, w, anch, sortable) in col_cfg.items():
            self._tree.heading(c, text=lbl,
                               command=lambda cc=c, s=sortable: self._on_heading(cc, s))
            self._tree.column(c, width=w, minwidth=w, anchor=anch,
                              stretch=(c not in ("mark","num")))

        vsb = ttk.Scrollbar(frame, orient="vertical",   command=self._tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=self._tree.xview)
        self._tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self._tree.grid(row=1, column=0, sticky="nsew")
        vsb.grid(row=1, column=1, sticky="ns")
        hsb.grid(row=2, column=0, columnspan=2, sticky="ew")

        self._tree.tag_configure("marked",     background=C["chk_bg"], foreground=C["ok"])
        self._tree.tag_configure("unmarked_a", background=C["row_a"])
        self._tree.tag_configure("unmarked_b", background=C["row_b"])

        self._tree.bind("<ButtonRelease-1>",  self._on_click)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)
        self._tree.bind("<Double-Button-1>",  self._on_dbl_click)

    # ── detail panel ───────────────────────────────────────────────

    def _build_detail_panel(self, parent):
        frame = tk.Frame(parent, bg=C["bg"])
        frame.grid(row=0, column=2, sticky="nsew")
        frame.rowconfigure(1, weight=1)
        frame.columnconfigure(0, weight=1)

        hdr = tk.Frame(frame, bg=C["bg"], pady=4)
        hdr.grid(row=0, column=0, sticky="ew")
        tk.Label(hdr, text="ДЕТАЛІ ЗАПИСУ",
                 bg=C["bg"], fg=C["text3"], font=FONT_LABEL).pack(side="left")

        wrap = tk.Frame(frame, bg=C["surface"],
                        highlightthickness=1, highlightbackground=C["border"])
        wrap.grid(row=1, column=0, sticky="nsew")
        wrap.rowconfigure(0, weight=1)
        wrap.columnconfigure(0, weight=1)

        self._detail = ScrolledText(
            wrap, bg=C["surface"], fg=C["text"],
            insertbackground=C["accent"],
            relief="flat", bd=0, font=FONT_DETAIL,
            padx=16, pady=14, wrap="word", state="disabled")
        self._detail.grid(row=0, column=0, sticky="nsew")

        self._detail.tag_configure("title",   foreground=C["accent"], font=("Segoe UI", 12, "bold"))
        self._detail.tag_configure("num",     foreground=C["text3"],  font=("Consolas", 9))
        self._detail.tag_configure("marked",  foreground=C["ok"],     font=("Consolas", 10, "bold"))
        self._detail.tag_configure("key",     foreground=C["accent2"],font=("Consolas", 9, "bold"))
        self._detail.tag_configure("val",     foreground=C["text"],   font=FONT_DETAIL)
        self._detail.tag_configure("masked",  foreground=C["danger"], font=("Consolas", 11, "bold"))
        self._detail.tag_configure("empty",   foreground=C["text3"])
        self._detail.tag_configure("divider", foreground=C["border2"])

        # Action buttons row
        act_row = tk.Frame(frame, bg=C["bg"], pady=6)
        act_row.grid(row=2, column=0, sticky="ew")
        self._detail_mark_btn = FlatButton(
            act_row, "✔  Позначити / зняти", self._toggle_current_mark, small=True)
        self._detail_mark_btn.pack(side="left", padx=(0,6))

        # Save buttons
        save_row = tk.Frame(frame, bg=C["bg"], pady=4)
        save_row.grid(row=3, column=0, sticky="ew")
        tk.Label(save_row, text="ЗБЕРЕГТИ:",
                 bg=C["bg"], fg=C["text3"], font=FONT_LABEL).pack(side="left", padx=(0,8))
        FlatButton(save_row, "💾 CSV…",
                   lambda: self._save("csv"), accent=True, small=True).pack(side="left", padx=(0,6))
        FlatButton(save_row, "📄 TXT…",
                   lambda: self._save("txt"), small=True).pack(side="left")

    def _build_footer(self):
        foot = tk.Frame(self, bg=C["surface"], padx=16, pady=8)
        foot.grid(row=6, column=0, sticky="ew")

        # Left: status
        status_frame = tk.Frame(foot, bg=C["surface"])
        status_frame.pack(side="left")
        tk.Label(status_frame, text="●",
                 bg=C["surface"], fg=C["accent"],
                 font=("Consolas", 8)).pack(side="left", padx=(0,6))
        tk.Label(status_frame, textvariable=self._status_var,
                 bg=C["surface"], fg=C["text2"], font=FONT_SMALL).pack(side="left")

        # Right: quick save
        right = tk.Frame(foot, bg=C["surface"])
        right.pack(side="right")
        tk.Label(right, text="Швидке збереження →",
                 bg=C["surface"], fg=C["text3"], font=FONT_SMALL).pack(side="left", padx=(0,10))
        FlatButton(right, "💾 CSV — всі", lambda: self._quick_save("csv"),
                   accent=True, small=True).pack(side="left", padx=(0,6))
        FlatButton(right, "📄 TXT — всі", lambda: self._quick_save("txt"),
                   small=True).pack(side="left")

    # ── column sorting ─────────────────────────────────────────────

    def _on_heading(self, col, sortable):
        if col == "mark":
            # Toggle select-all via mark column
            if len(self._selected) == len(self._data) and self._data:
                self._deselect_all()
            else:
                self._select_all()
            return

        if not sortable or not self._data:
            return

        # Cycle: None → asc → desc → None
        if self._sort_col != col:
            self._sort_col = col
            self._sort_dir = "asc"
        elif self._sort_dir == "asc":
            self._sort_dir = "desc"
        elif self._sort_dir == "desc":
            self._sort_col = None
            self._sort_dir = None
        else:
            self._sort_col = col
            self._sort_dir = "asc"

        self._apply_sort_and_refresh()

    def _apply_sort_and_refresh(self):
        self._update_heading_arrows()
        self._rebuild_tree()

    def _update_heading_arrows(self):
        col_cfg_labels = {
            "mark" : "✔",
            "num"  : "#",
            "group": "Група",
            "host" : "Хост",
            "login": "Логін",
            "note" : "Нотатка",
            "pwd"  : "Пароль",
        }
        for c, lbl in col_cfg_labels.items():
            if c == self._sort_col:
                arrow = " ↑" if self._sort_dir == "asc" else " ↓"
                self._tree.heading(c, text=lbl + arrow)
            else:
                self._tree.heading(c, text=lbl)

        if self._sort_col:
            dir_label = "↑ за зростанням" if self._sort_dir == "asc" else "↓ за спаданням"
            col_name = {
                "num":"#", "group":"Група", "host":"Хост",
                "login":"Логін", "note":"Нотатка", "pwd":"Пароль"
            }.get(self._sort_col, self._sort_col)
            self._sort_indicator.config(
                text=f"  Сортування: {col_name} {dir_label}",
                fg=C["sort_asc"] if self._sort_dir == "asc" else C["sort_desc"])
            self._reset_sort_btn.pack(side="left", padx=4)
        else:
            self._sort_indicator.config(text="")
            self._reset_sort_btn.pack_forget()

    def _reset_sort(self):
        self._sort_col = None
        self._sort_dir = None
        self._apply_sort_and_refresh()

    def _get_sort_key(self, original_idx):
        """Return sort key for a data row."""
        row = self._data[original_idx]
        col = self._sort_col
        if col == "num":
            return original_idx
        val = row.get(col, "") if col else ""
        return val.lower()

    def _sorted_indices(self, indices):
        """Return indices sorted per current sort state."""
        if not self._sort_col:
            return indices
        reverse = (self._sort_dir == "desc")
        return sorted(indices, key=self._get_sort_key, reverse=reverse)

    # ── filter / search ────────────────────────────────────────────

    def _apply_filter(self):
        if not self._data:
            return
        self._rebuild_tree()

    def _matches_filter(self, row):
        q = self._search_var.get().strip().lower()
        if not q:
            return True
        for k in FIELDS:
            if q in row.get(k, "").lower():
                return True
        return False

    # ── tree rebuild ───────────────────────────────────────────────

    def _rebuild_tree(self):
        """Redraw tree respecting current sort & filter."""
        self._tree.delete(*self._tree.get_children())
        self._iid_map = {}
        self._display_order = []

        # Filter
        visible = [i for i, row in enumerate(self._data) if self._matches_filter(row)]
        # Sort
        visible = self._sorted_indices(visible)

        for display_pos, orig_idx in enumerate(visible):
            row = self._data[orig_idx]
            iid = str(orig_idx)
            marked = orig_idx in self._selected
            tag = "marked" if marked else ("unmarked_a" if display_pos % 2 == 0 else "unmarked_b")
            self._tree.insert("", "end", iid=iid, tags=(tag,),
                values=("✔" if marked else "·",
                        orig_idx + 1,
                        row.get("group",""), row.get("host",""),
                        row.get("login",""), row.get("note",""),
                        self._pwd_display(row.get("pwd",""))))
            self._iid_map[iid] = orig_idx
            self._display_order.append(orig_idx)

    # ── tree interactions ───────────────────────────────────────────

    def _on_click(self, event):
        col = self._tree.identify_column(event.x)
        iid = self._tree.identify_row(event.y)
        if iid and col == "#1":
            self._toggle_mark(self._iid_map[iid])

    def _on_dbl_click(self, event):
        col = self._tree.identify_column(event.x)
        iid = self._tree.identify_row(event.y)
        if iid and col != "#1":
            self._toggle_mark(self._iid_map[iid])

    def _on_select(self, _e=None):
        sel = self._tree.selection()
        if sel:
            self._show_detail(self._iid_map[sel[-1]])

    # ── mark helpers ───────────────────────────────────────────────

    def _toggle_mark(self, idx):
        if idx in self._selected:
            self._selected.discard(idx)
        else:
            self._selected.add(idx)
        self._refresh_row(idx)
        self._sel_var.set(str(len(self._selected)))

    def _toggle_current_mark(self):
        sel = self._tree.selection()
        if not sel:
            return
        # Визначаємо: якщо хоча б один не позначений — позначаємо всіх,
        # інакше знімаємо позначку з усіх
        indices = [self._iid_map[iid] for iid in sel]
        all_marked = all(i in self._selected for i in indices)
        for i in indices:
            if all_marked:
                self._selected.discard(i)
            else:
                self._selected.add(i)
            self._refresh_row(i)
        self._sel_var.set(str(len(self._selected)))
        self._on_select()

    def _select_all(self):
        for i in range(len(self._data)):
            self._selected.add(i)
        self._rebuild_tree()
        self._sel_var.set(str(len(self._selected)))

    def _deselect_all(self):
        self._selected.clear()
        self._rebuild_tree()
        self._sel_var.set("0")

    def _invert_sel(self):
        self._selected = set(range(len(self._data))) - self._selected
        self._rebuild_tree()
        self._sel_var.set(str(len(self._selected)))

    # ── password helpers ────────────────────────────────────────────

    def _pwd_display(self, raw: str) -> str:
        if not raw:
            return ""
        return "●●●●●●" if self._hide_pwd.get() else raw

    def _on_hide_pwd_toggle(self):
        hidden = self._hide_pwd.get()
        self._pwd_cb.config(fg=C["danger"] if hidden else C["text"])
        self._pwd_status_lbl.config(
            text="● ПАРОЛІ ПРИХОВАНІ" if hidden else "")
        self._rebuild_tree()
        sel = self._tree.selection()
        if sel:
            self._show_detail(self._iid_map[sel[-1]])

    def _refresh_row(self, idx):
        iid = str(idx)
        if not self._tree.exists(iid):
            return
        # Find display position for alternating colors
        try:
            disp_pos = self._display_order.index(idx)
        except ValueError:
            disp_pos = idx
        marked = idx in self._selected
        tag = "marked" if marked else ("unmarked_a" if disp_pos % 2 == 0 else "unmarked_b")
        r = self._data[idx]
        self._tree.item(iid, tags=(tag,),
            values=("✔" if marked else "·", idx+1,
                    r.get("group",""), r.get("host",""),
                    r.get("login",""), r.get("note",""),
                    self._pwd_display(r.get("pwd",""))))

    # ── detail view ────────────────────────────────────────────────

    def _show_detail(self, idx):
        entry  = self._data[idx]
        marked = idx in self._selected

        self._detail.configure(state="normal")
        self._detail.delete("1.0", "end")
        self._detail.insert("end", f"\n  Запис  ", "title")
        self._detail.insert("end", f"#{idx+1}\n", "num")
        if marked:
            self._detail.insert("end", "  ✔  ПОЗНАЧЕНО ДЛЯ ЗБЕРЕЖЕННЯ\n", "marked")
        else:
            self._detail.insert("end", "  ·  не позначено\n", "empty")
        self._detail.insert("end", "\n  " + "─"*28 + "\n\n", "divider")

        for k in FIELDS:
            v = entry.get(k, "")
            label = FIELD_LABELS[k].upper()
            self._detail.insert("end", f"  {label}\n", "key")
            if k == "pwd":
                display = self._pwd_display(v)
                if not display:
                    self._detail.insert("end", "  —\n\n", "empty")
                elif self._hide_pwd.get():
                    self._detail.insert("end", f"  {display}\n\n", "masked")
                else:
                    self._detail.insert("end", f"  {display}\n\n", "val")
            else:
                self._detail.insert("end",
                    f"  {v}\n\n" if v else "  —\n\n",
                    "val" if v else "empty")

        self._detail.insert("end", "  " + "─"*28 + "\n", "divider")
        self._detail.configure(state="disabled")

    # ── file / data actions ─────────────────────────────────────────

    def _choose_file(self):
        path = filedialog.askopenfilename(
            title="Вибрати WBX файл",
            filetypes=[("WBX файли", "*.wbx"), ("Всі файли", "*.*")])
        if path:
            self._input_path.set(path)
            self._status_var.set(f"Обрано: {os.path.basename(path)}")
            self._run_parse()

    def _run_parse(self):
        path = self._input_path.get().strip()
        if not path:
            messagebox.showwarning("Немає файлу", "Вкажіть вхідний .wbx файл.")
            return
        if not os.path.exists(path):
            messagebox.showerror("Помилка", f"Файл не знайдено:\n{path}")
            return
        try:
            data = parse_binary_data(read_binary_file(path))
            self._load_data(data)
            self._status_var.set(
                f"✔  {os.path.basename(path)}  →  {len(data)} записів")
        except Exception as e:
            messagebox.showerror("Помилка парсингу", str(e))

    def _load_data(self, data):
        self._data     = data
        self._selected = set()
        self._iid_map  = {}
        self._display_order = []
        self._sort_col = None
        self._sort_dir = None
        self._search_var.set("")

        self._detail.configure(state="normal")
        self._detail.delete("1.0", "end")
        self._detail.configure(state="disabled")

        self._update_heading_arrows()
        self._rebuild_tree()
        self._count_var.set(str(len(data)))
        self._sel_var.set("0")

    def _clear(self):
        self._load_data([])
        self._input_path.set("")
        self._count_var.set("—")
        self._status_var.set("Очищено  ·  Оберіть новий файл")

    # ── save ────────────────────────────────────────────────────────

    def _quick_save(self, fmt):
        if not self._data:
            messagebox.showinfo("Немає даних", "Спочатку виконайте парсинг.")
            return

        fields = [f for f in FIELDS if not (f == "pwd" and self._hide_pwd.get())]
        if self._hide_pwd.get():
            messagebox.showinfo(
                "Паролі скриті",
                "Паролі не будуть включені у файл,\n"
                "оскільки увімкнено режим «Скрити паролі».")

        path = filedialog.asksaveasfilename(
            defaultextension=f".{fmt}",
            filetypes=[(f"{fmt.upper()} файли", f"*.{fmt}"), ("Всі файли", "*.*")],
            title=f"Зберегти всі записи як {fmt.upper()}")
        if not path:
            return
        try:
            fn = write_csv if fmt == "csv" else write_txt
            fn(self._data, fields, path)
            n = len(self._data)
            self._status_var.set(f"✔  {n} записів → {os.path.basename(path)}")
            messagebox.showinfo("Готово", f"Збережено {n} записів:\n{path}")
        except Exception as e:
            messagebox.showerror("Помилка", str(e))

    def _save(self, fmt):
        if not self._data:
            messagebox.showinfo("Немає даних", "Спочатку виконайте парсинг.")
            return

        dlg = SaveDialog(self, self._data, fmt, self._selected,
                         pwd_hidden=self._hide_pwd.get())
        self.wait_window(dlg)
        if dlg.result is None:
            return

        rows, fields = dlg.result
        path = filedialog.asksaveasfilename(
            defaultextension=f".{fmt}",
            filetypes=[(f"{fmt.upper()} файли", f"*.{fmt}"), ("Всі файли", "*.*")],
            title=f"Зберегти вибрані записи як {fmt.upper()}")
        if not path:
            return

        try:
            fn = write_csv if fmt == "csv" else write_txt
            fn(rows, fields, path)
            self._status_var.set(
                f"✔  {len(rows)} записів / {len(fields)} полів → {os.path.basename(path)}")
            messagebox.showinfo("Готово",
                f"Збережено {len(rows)} записів  ({', '.join(fields)}):\n{path}")
        except Exception as e:
            messagebox.showerror("Помилка", str(e))


# ═══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = WBXApp()
    app.mainloop()
