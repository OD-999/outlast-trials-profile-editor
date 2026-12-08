#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
THE OUTLAST TRIALS - LOCAL PROFILE EDITOR  v2.0
================================================
Editiert die LOKALE Profil-Datei (Profile-<SteamID>.sav, UE4 GVAS).

WICHTIG:
  Waehrung, Inventar, Freischaltungen und echtes Level/XP liegen
  serverseitig (prod.rbg-services.com). Diese Datei enthaelt nur:
  Tutorials, "gesehen"-Marker, gecachte Charakterdaten, Statistiken,
  Task-Seeds und Zeitstempel.

  Das Spiel nutzt EasyAntiCheat. Nutzung auf eigenes Risiko.
  Dieses Tool ist kein Cheat und injiziert nichts in den Spielprozess.
"""

import os
import sys
import json
import shutil
import zipfile
import subprocess
import tempfile
import datetime
import traceback
import urllib.request
import webbrowser
from pathlib import Path

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

import i18n

APP_NAME = "The Outlast Trials - Local Profile Editor"
APP_VERSION = "2.1"
FROZEN = bool(getattr(sys, "frozen", False))
RES_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) if FROZEN else Path(__file__).resolve().parent
DATA_DIR = Path(sys.executable).resolve().parent if FROZEN else RES_DIR
BASE_DIR = RES_DIR
UESAVE = RES_DIR / "tools" / "uesave.exe"
UESAVE_URL = "https://github.com/trumank/uesave/releases/download/v0.7.1/uesave_cli-x86_64-pc-windows-msvc.zip"
BACKUP_DIR = DATA_DIR / "Backups"
ASSETS = RES_DIR / "assets"
LOG_PATH = DATA_DIR / "editor.log"
SETTINGS_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / "OutlastTrialsSaveEditor"
SETTINGS_PATH = SETTINGS_DIR / "settings.json"
SAVE_DIR = Path(os.environ.get("LOCALAPPDATA", "")) / "OPP" / "Saved" / "SaveGames"

GAME_PROCESS_HINTS = ("totclient", "theoutlasttrials")
MAX_BACKUPS = 120

SKILL_VALUES = [
    "EActiveSkillType::None",
    "EActiveSkillType::Pharma",
    "EActiveSkillType::Engineer",
    "EActiveSkillType::Spec",
    "EActiveSkillType::Amp",
    "EActiveSkillType::Hacking",
    "EActiveSkillType::DoorBlocker",
    "EActiveSkillType::Chem",
]

SEEN_LIST_KEYS = [
    "ItemsSeenInMenu",
    "ItemsDisplayedInMenu",
    "ProgramsSeenInMenu",
    "TrialSeenInMenu",
    "CatalogsSeenInMenu",
    "NewsRecentlySeen",
    "TaskGroupIdsSeen",
]

# ----------------------------------------------------------------------------
# Theme
# ----------------------------------------------------------------------------
class T:
    BG        = "#0a0a0c"
    SURFACE   = "#121216"
    SURFACE2  = "#1a1a20"
    SURFACE3  = "#232329"
    BORDER    = "#2c2c34"
    TEXT      = "#d8d2c4"
    MUTED     = "#8b857a"
    RED       = "#c1121f"
    RED_HI    = "#e63946"
    RED_DARK  = "#6e0b12"
    AMBER     = "#e0a83c"
    GREEN     = "#7fb069"
    WHITE     = "#f4f1e8"

FONT_HEAD = ("Bahnschrift SemiCondensed", 20, "bold")
FONT_SUB  = ("Bahnschrift SemiCondensed", 12)
FONT_BODY = ("Segoe UI", 10)
FONT_SMALL= ("Segoe UI", 9)
FONT_MONO = ("Consolas", 9)
FONT_MONO_L = ("Consolas", 10)
FONT_BIG  = ("Bahnschrift SemiCondensed", 30, "bold")


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def key_of(d, base):
    if not isinstance(d, dict):
        return None
    if base in d:
        return base
    if base + "_0" in d:
        return base + "_0"
    return None


def getp(d, base, default=None):
    k = key_of(d, base)
    return d[k] if k is not None else default


def setp(d, base, value):
    k = key_of(d, base)
    if k is None:
        k = base
    d[k] = value


def find_profiles():
    if not SAVE_DIR.is_dir():
        return []
    return sorted(SAVE_DIR.glob("Profile-*.sav"), key=lambda p: p.stat().st_mtime, reverse=True)


def game_running():
    try:
        out = subprocess.run(
            ["tasklist", "/FO", "CSV", "/NH"],
            capture_output=True, text=True, timeout=10,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).stdout.lower()
    except Exception:
        return False
    return any(h in out for h in GAME_PROCESS_HINTS)


def human_ts(value):
    try:
        return datetime.datetime.fromtimestamp(int(value)).strftime("%d.%m.%Y %H:%M:%S")
    except Exception:
        return "-"


def ticks_to_str(value):
    """UE DateTime: .NET ticks (100ns seit 0001-01-01)."""
    try:
        dt = datetime.datetime(1, 1, 1) + datetime.timedelta(microseconds=int(value) // 10)
        return dt.strftime("%d.%m.%Y %H:%M")
    except Exception:
        return str(value)


def short_skill(v):
    return str(v).split("::")[-1] if v else "None"


def fmt_bytes(n):
    try:
        n = int(n)
    except Exception:
        return "-"
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n / 1024 / 1024:.2f} MB"


def truncate(s, n=120):
    s = str(s)
    return s if len(s) <= n else s[: n - 1] + "…"


def load_settings():
    try:
        return json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_settings(data):
    try:
        SETTINGS_DIR.mkdir(parents=True, exist_ok=True)
        SETTINGS_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass


def ensure_uesave():
    """Laedt uesave.exe bei Bedarf von GitHub (offizielles Release)."""
    if UESAVE.is_file():
        return True
    try:
        import tkinter.messagebox as mb
        if not mb.askyesno(APP_NAME, i18n.t("uesave.exe fehlt (wird zum Lesen/Schreiben der .sav benoetigt).\n\nJetzt automatisch von GitHub herunterladen?")):
            return False
        UESAVE.parent.mkdir(parents=True, exist_ok=True)
        tmp = Path(tempfile.mkdtemp(prefix="uesave_dl_"))
        z = tmp / "uesave.zip"
        urllib.request.urlretrieve(UESAVE_URL, z)
        with zipfile.ZipFile(z) as zf:
            for name in zf.namelist():
                if name.lower().endswith("uesave.exe"):
                    with zf.open(name) as src, open(UESAVE, "wb") as dst:
                        shutil.copyfileobj(src, dst)
                    break
        shutil.rmtree(tmp, ignore_errors=True)
        if UESAVE.is_file():
            mb.showinfo(APP_NAME, i18n.t("uesave.exe wurde installiert."))
            return True
    except Exception as e:
        messagebox.showerror(APP_NAME, i18n.t("Download fehlgeschlagen:\n\n{err}", err=e))
    return False


# ----------------------------------------------------------------------------
# Main window
# ----------------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1220x820")
        self.minsize(1040, 680)
        self.configure(bg=T.BG)

        self.save_path = None
        self.data = None
        self.props = None
        self.chars = []
        self.stats = []
        self.dirty = False
        self.char_index = None
        self.page_key = "dashboard"
        self.nav_items = {}
        self.pages = {}
        self.card_vars = {}
        self.check_labels = {}

        self.settings = load_settings()
        geo = self.settings.get("geometry")
        if isinstance(geo, str) and "x" in geo:
            try:
                self.geometry(geo)
            except Exception:
                pass

        self._init_style()
        self._build_ui("dashboard")

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        if ASSETS.is_dir():
            ico = ASSETS / "icon.ico"
            if ico.is_file():
                try:
                    self.iconbitmap(str(ico))
                except Exception:
                    pass
        self.after(300, self._apply_dark_titlebar)
        self.after(120, self.auto_load)

    def t(self, text, **kwargs):
        return i18n.t(text, **kwargs)

    def _build_ui(self, page="dashboard"):
        self.nav_items = {}
        self.pages = {}
        self.card_vars = {}
        self.check_labels = {}
        self._build_header()
        self._build_toolbar()
        self._build_body()
        self._build_statusbar()
        self.translate_widgets()
        self.show_page(page if page in self.pages else "dashboard")

    def translate_widgets(self, root=None):
        """Translate static widget texts and tree headings for the active language."""
        def walk(w):
            try:
                txt = w.cget("text")
                if isinstance(txt, str) and txt:
                    nt = self.t(txt)
                    if nt != txt:
                        w.configure(text=nt)
            except Exception:
                pass
            if isinstance(w, ttk.Treeview):
                try:
                    for col in w["columns"]:
                        h = w.heading(col, "text")
                        if h:
                            nh = self.t(h)
                            if nh != h:
                                w.heading(col, text=nh)
                except Exception:
                    pass
            for c in w.winfo_children():
                walk(c)
        walk(root or self)

    def rebuild_ui(self, page=None):
        page = page or self.page_key
        for w in list(self.winfo_children()):
            w.destroy()
        self._build_ui(page)
        self.refresh_profiles(auto_load=False)
        self.show_page(page if page in self.pages else "dashboard")
        self.refresh_all()
        self.set_dirty(self.dirty)
        self.after(200, self._apply_dark_titlebar)

    def _apply_dark_titlebar(self):
        """Dunkle Windows-Titelleiste (Win10 1809+ / Win11)."""
        try:
            import ctypes
            self.update_idletasks()
            hwnd = ctypes.windll.user32.GetAncestor(self.winfo_id(), 2)  # GA_ROOT
            if not hwnd:
                hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            dwm = ctypes.windll.dwmapi
            one = ctypes.c_int(1)
            dwm.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(one), ctypes.sizeof(one))
            dwm.DwmSetWindowAttribute(hwnd, 19, ctypes.byref(one), ctypes.sizeof(one))
            # Win11: Caption / Text / Border (COLORREF = 0x00BBGGRR)
            for attr, color in ((35, 0x00161212), (36, 0x00C4D2D8), (34, 0x00342C2C)):
                c = ctypes.c_int(color)
                dwm.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(c), ctypes.sizeof(c))
        except Exception:
            pass

    # ------------------------------------------------------------------ style --
    def _init_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", background=T.BG, foreground=T.TEXT, font=FONT_BODY,
                        fieldbackground=T.SURFACE2, bordercolor=T.BORDER,
                        lightcolor=T.BORDER, darkcolor=T.BORDER)
        style.configure("TFrame", background=T.BG)
        style.configure("Card.TFrame", background=T.SURFACE)
        style.configure("TLabel", background=T.BG, foreground=T.TEXT, font=FONT_BODY)
        style.configure("Card.TLabel", background=T.SURFACE, foreground=T.TEXT)
        style.configure("Muted.TLabel", background=T.BG, foreground=T.MUTED, font=FONT_SMALL)
        style.configure("CardMuted.TLabel", background=T.SURFACE, foreground=T.MUTED, font=FONT_SMALL)
        style.configure("Head.TLabel", background=T.BG, foreground=T.AMBER, font=FONT_HEAD)
        style.configure("Sub.TLabel", background=T.BG, foreground=T.MUTED, font=FONT_SUB)
        style.configure("Section.TLabel", background=T.BG, foreground=T.AMBER,
                        font=("Bahnschrift SemiCondensed", 12, "bold"))
        style.configure("TButton", background=T.SURFACE2, foreground=T.TEXT,
                        bordercolor=T.BORDER, focusthickness=0, padding=(10, 6))
        style.map("TButton",
                  background=[("active", T.SURFACE3), ("pressed", T.RED_DARK)],
                  foreground=[("active", T.WHITE)])
        style.configure("Accent.TButton", background=T.RED, foreground=T.WHITE,
                        font=("Segoe UI", 10, "bold"), padding=(14, 8))
        style.map("Accent.TButton",
                  background=[("active", T.RED_HI), ("pressed", T.RED_DARK)],
                  foreground=[("active", T.WHITE)])
        style.configure("Ghost.TButton", background=T.SURFACE, foreground=T.MUTED,
                        bordercolor=T.BORDER, padding=(8, 4))
        style.map("Ghost.TButton", background=[("active", T.SURFACE2)],
                  foreground=[("active", T.AMBER)])
        style.configure("Danger.TButton", background=T.SURFACE2, foreground="#e08a8a")
        style.map("Danger.TButton", background=[("active", T.RED_DARK)],
                  foreground=[("active", T.WHITE)])
        style.configure("Treeview", background=T.SURFACE, fieldbackground=T.SURFACE,
                        foreground=T.TEXT, rowheight=24, bordercolor=T.BORDER,
                        font=FONT_MONO)
        style.map("Treeview",
                  background=[("selected", T.RED_DARK)],
                  foreground=[("selected", T.WHITE)])
        style.configure("Treeview.Heading", background=T.SURFACE2, foreground=T.AMBER,
                        font=("Bahnschrift SemiCondensed", 10, "bold"), relief="flat")
        style.map("Treeview.Heading", background=[("active", T.SURFACE3)])
        style.configure("TEntry", fieldbackground=T.SURFACE2, foreground=T.TEXT,
                        insertcolor=T.TEXT, bordercolor=T.BORDER)
        style.configure("TCombobox", fieldbackground=T.SURFACE2, background=T.SURFACE2,
                        foreground=T.TEXT, arrowcolor=T.MUTED, bordercolor=T.BORDER)
        style.map("TCombobox", fieldbackground=[("readonly", T.SURFACE2)],
                  foreground=[("readonly", T.TEXT)])
        style.configure("TCheckbutton", background=T.BG, foreground=T.TEXT)
        style.map("TCheckbutton", background=[("active", T.BG)])
        style.configure("Card.TCheckbutton", background=T.SURFACE, foreground=T.TEXT)
        style.map("Card.TCheckbutton",
                  background=[("active", T.SURFACE), ("pressed", T.SURFACE)],
                  foreground=[("active", T.AMBER)])
        style.configure("TSpinbox", fieldbackground=T.SURFACE2, foreground=T.TEXT,
                        arrowcolor=T.MUTED, bordercolor=T.BORDER)
        style.configure("Vertical.TScrollbar", background=T.SURFACE2, troughcolor=T.BG,
                        arrowcolor=T.MUTED, bordercolor=T.BG)
        style.configure("Horizontal.TScrollbar", background=T.SURFACE2, troughcolor=T.BG,
                        arrowcolor=T.MUTED, bordercolor=T.BG)
        style.configure("TSeparator", background=T.BORDER)

    # ----------------------------------------------------------------- header --
    def _build_header(self):
        self.header = tk.Canvas(self, height=98, bg=T.SURFACE, highlightthickness=0)
        self.header.pack(fill="x")
        self.header.bind("<Configure>", self._draw_header)

    def _draw_header(self, _evt=None):
        c = self.header
        c.delete("all")
        w = max(c.winfo_width(), 900)
        # background panels
        c.create_rectangle(0, 0, w, 98, fill=T.SURFACE, outline="")
        c.create_rectangle(0, 0, 10, 98, fill=T.RED, outline="")
        c.create_rectangle(10, 0, w, 98, fill=T.SURFACE, outline="")
        # hazard strip
        c.create_rectangle(0, 86, w, 98, fill=T.AMBER, outline="")
        x = -30
        while x < w + 30:
            c.create_polygon(x, 98, x + 14, 98, x + 28, 86, x + 14, 86,
                             fill=T.SURFACE, outline="")
            x += 28
        # titles
        c.create_text(32, 26, anchor="w", text="THE OUTLAST TRIALS",
                      fill=T.MUTED, font=("Bahnschrift SemiCondensed", 11, "bold"))
        c.create_text(32, 53, anchor="w", text="PROFILE EDITOR",
                      fill=T.WHITE, font=("Bahnschrift SemiCondensed", 26, "bold"))
        c.create_text(33, 76, anchor="w",
                      text="LOCAL SAVE DATA  //  NO INJECTION  //  " + "v" + APP_VERSION,
                      fill=T.AMBER, font=("Consolas", 9))
        # right side
        c.create_text(w - 24, 30, anchor="e", text="RED BARRELS FAN TOOL",
                      fill=T.MUTED, font=("Bahnschrift SemiCondensed", 10))
        c.create_text(w - 24, 52, anchor="e", text="UE4  /  GVAS",
                      fill=T.SURFACE3, font=("Consolas", 10, "bold"))
        c.create_text(w - 24, 72, anchor="e", text="UNOFFICIAL - USE AT YOUR OWN RISK",
                      fill=T.RED_HI, font=("Consolas", 8))

    # ---------------------------------------------------------------- toolbar --
    def _build_toolbar(self):
        bar = tk.Frame(self, bg=T.BG, padx=14, pady=8)
        bar.pack(fill="x")
        tk.Label(bar, text="PROFIL", bg=T.BG, fg=T.MUTED,
                 font=("Bahnschrift SemiCondensed", 10, "bold")).pack(side="left", padx=(0, 8))
        self.profile_var = tk.StringVar()
        self.profile_combo = ttk.Combobox(bar, textvariable=self.profile_var,
                                          state="readonly", width=62, font=FONT_MONO)
        self.profile_combo.pack(side="left")
        self.profile_combo.bind("<<ComboboxSelected>>", self._on_profile_selected)
        ttk.Button(bar, text="Aktualisieren", style="Ghost.TButton",
                   command=self.refresh_profiles).pack(side="left", padx=(8, 0))
        ttk.Button(bar, text="Datei oeffnen...", style="Ghost.TButton",
                   command=self.open_file_dialog).pack(side="left", padx=(6, 0))

        self.status_var = tk.StringVar(value="Bereit.")
        self.status_lbl = tk.Label(bar, textvariable=self.status_var, bg=T.BG,
                                   fg=T.MUTED, font=FONT_SMALL, anchor="e")
        self.status_lbl.pack(side="right")

    # ------------------------------------------------------------------- body --
    def _build_body(self):
        body = tk.Frame(self, bg=T.BG)
        body.pack(fill="both", expand=True, padx=10, pady=(0, 4))

        # sidebar
        self.sidebar = tk.Frame(body, bg=T.SURFACE, width=210)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._build_sidebar()

        # content
        self.content = tk.Frame(body, bg=T.BG)
        self.content.pack(side="left", fill="both", expand=True, padx=(10, 0))

        self.pages["dashboard"] = self._page_dashboard()
        self.pages["subjects"] = self._page_subjects()
        self.pages["tutorials"] = self._page_tutorials()
        self.pages["database"] = self._page_database()
        self.pages["stats"] = self._page_stats()
        self.pages["backups"] = self._page_backups()
        self.pages["raw"] = self._page_raw()
        self.pages["settings"] = self._page_settings()

    def _build_sidebar(self):
        head = tk.Frame(self.sidebar, bg=T.SURFACE, padx=14, pady=16)
        head.pack(fill="x")
        tk.Label(head, text="TRIALS", bg=T.SURFACE, fg=T.RED_HI,
                 font=("Bahnschrift SemiCondensed", 10, "bold"), anchor="w").pack(fill="x")
        tk.Label(head, text="PROFILE TOOL", bg=T.SURFACE, fg=T.WHITE,
                 font=("Bahnschrift SemiCondensed", 16, "bold"), anchor="w").pack(fill="x")
        tk.Frame(self.sidebar, bg=T.BORDER, height=1).pack(fill="x", padx=12, pady=(0, 8))

        items = [
            ("dashboard", "UEBERSICHT", "▣"),
            ("subjects", "SUBJEKTE", "☠"),
            ("tutorials", "TUTORIALS", "▶"),
            ("database", "DATENBANK", "▤"),
            ("stats", "STATISTIK", "≡"),
            ("backups", "BACKUPS", "⟲"),
            ("raw", "ROHES JSON", "{ }"),
            ("settings", "EINSTELLUNGEN", "⚙"),
        ]
        for key, label, glyph in items:
            row = tk.Frame(self.sidebar, bg=T.SURFACE)
            row.pack(fill="x", padx=8, pady=1)
            bar = tk.Frame(row, bg=T.SURFACE, width=3)
            bar.pack(side="left", fill="y")
            btn = tk.Button(row, text=f"  {glyph}   {self.t(label)}", anchor="w",
                            bg=T.SURFACE, fg=T.MUTED, activebackground=T.SURFACE2,
                            activeforeground=T.WHITE, relief="flat", bd=0,
                            font=("Bahnschrift SemiCondensed", 11, "bold"),
                            padx=8, pady=9, cursor="hand2",
                            command=lambda k=key: self.show_page(k))
            btn.pack(side="left", fill="x", expand=True)
            self.nav_items[key] = (bar, btn)

        tk.Frame(self.sidebar, bg=T.SURFACE).pack(fill="both", expand=True)
        foot = tk.Frame(self.sidebar, bg=T.SURFACE, padx=12, pady=12)
        foot.pack(fill="x", side="bottom")
        tk.Label(foot, text="Lokal. Kein Server-Cheat.\nKein DLL-Inject.", bg=T.SURFACE,
                 fg=T.MUTED, font=("Consolas", 8), justify="left", anchor="w").pack(fill="x")
        ttk.Button(foot, text="Backup-Ordner", style="Ghost.TButton",
                   command=self.open_backup_dir).pack(fill="x", pady=(8, 0))

    def show_page(self, key):
        if key not in self.pages:
            return
        for k, f in self.pages.items():
            if k == key:
                f.pack(fill="both", expand=True)
            else:
                f.pack_forget()
        for k, (bar, btn) in self.nav_items.items():
            if k == key:
                bar.configure(bg=T.RED)
                btn.configure(bg=T.SURFACE2, fg=T.WHITE)
            else:
                bar.configure(bg=T.SURFACE)
                btn.configure(bg=T.SURFACE, fg=T.MUTED)
        self.page_key = key

    # ------------------------------------------------------------- status bar --
    def _build_statusbar(self):
        bar = tk.Frame(self, bg=T.SURFACE, height=52)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)
        self.dirty_lbl = tk.Label(bar, text="", bg=T.SURFACE, fg=T.AMBER, font=FONT_SMALL)
        self.dirty_lbl.pack(side="left", padx=14)
        ttk.Button(bar, text="Sichern (Backup)", style="Accent.TButton",
                   command=self.save).pack(side="right", padx=(8, 12), pady=8)
        ttk.Button(bar, text="Verwerfen / Neu laden", style="Ghost.TButton",
                   command=self.reload_current).pack(side="right", padx=(0, 6), pady=10)

    # =================================================================== pages ==
    # ---------------------------------------------------------------- dashboard --
    def _page_dashboard(self):
        f = ttk.Frame(self.content, padding=14)
        head = ttk.Frame(f)
        head.pack(fill="x", pady=(0, 10))
        ttk.Label(head, text="UEBERSICHT", style="Head.TLabel").pack(side="left")
        ttk.Label(head, text="  //  lokale Profildaten", style="Sub.TLabel").pack(side="left", pady=(6, 0))

        cards = ttk.Frame(f)
        cards.pack(fill="x")
        specs = [
            ("chars", "CHARAKTER-SLOTS"),
            ("tutorials", "TUTORIALS"),
            ("docs", "DOKUMENTE"),
            ("backups", "BACKUPS"),
        ]
        for i, (key, label) in enumerate(specs):
            card = tk.Frame(cards, bg=T.SURFACE, highlightbackground=T.BORDER,
                            highlightthickness=1, padx=16, pady=12)
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            cards.columnconfigure(i, weight=1)
            var = tk.StringVar(value="0")
            self.card_vars[key] = var
            tk.Label(card, textvariable=var, bg=T.SURFACE, fg=T.AMBER, font=FONT_BIG,
                     anchor="w").pack(fill="x")
            tk.Label(card, text=label, bg=T.SURFACE, fg=T.MUTED,
                     font=("Bahnschrift SemiCondensed", 10, "bold"), anchor="w").pack(fill="x")
            tk.Frame(card, bg=T.RED, height=2).pack(fill="x", pady=(8, 0))

        # info + checks
        two = ttk.Frame(f)
        two.pack(fill="both", expand=True, pady=(12, 0))
        two.columnconfigure(0, weight=3)
        two.columnconfigure(1, weight=2)
        two.rowconfigure(0, weight=1)

        info = tk.Frame(two, bg=T.SURFACE, highlightbackground=T.BORDER,
                        highlightthickness=1, padx=16, pady=12)
        info.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tk.Label(info, text="PROFIL-DATEI", bg=T.SURFACE, fg=T.AMBER,
                 font=("Bahnschrift SemiCondensed", 12, "bold"), anchor="w").pack(fill="x")
        self.info_text = tk.Text(info, height=17, bg=T.SURFACE, fg=T.TEXT, bd=0,
                                 relief="flat", font=("Consolas", 10), wrap="word",
                                 insertbackground=T.TEXT, state="disabled")
        self.info_text.pack(fill="both", expand=True, pady=(8, 0))

        checks = tk.Frame(two, bg=T.SURFACE, highlightbackground=T.BORDER,
                          highlightthickness=1, padx=16, pady=12)
        checks.grid(row=0, column=1, sticky="nsew")
        tk.Label(checks, text="SYSTEM-CHECKS", bg=T.SURFACE, fg=T.AMBER,
                 font=("Bahnschrift SemiCondensed", 12, "bold"), anchor="w").pack(fill="x")
        self.check_labels = {}
        for key, label in [
            ("save", "Profil geladen"),
            ("uesave", "uesave.exe vorhanden"),
            ("game", "Spiel geschlossen"),
            ("cloud", "Steam-Cloud-Datei erkannt"),
            ("backup", "Backup vorhanden"),
        ]:
            row = tk.Frame(checks, bg=T.SURFACE)
            row.pack(fill="x", pady=3)
            dot = tk.Label(row, text="●", bg=T.SURFACE, fg=T.MUTED, font=("Segoe UI", 10))
            dot.pack(side="left")
            lbl = tk.Label(row, text=label, bg=T.SURFACE, fg=T.MUTED, font=FONT_SMALL)
            lbl.pack(side="left", padx=(6, 0))
            self.check_labels[key] = (dot, lbl)

        actions = ttk.Frame(f)
        actions.pack(fill="x", pady=(12, 0))
        ttk.Button(actions, text="Backup jetzt erstellen", command=self.create_backup_now).pack(side="left")
        ttk.Button(actions, text="Backups ansehen", command=lambda: self.show_page("backups")).pack(side="left", padx=(8, 0))
        ttk.Button(actions, text="Speicherort oeffnen", command=self.open_save_dir).pack(side="left", padx=(8, 0))

        warn = tk.Frame(f, bg="#1c1112", highlightbackground=T.RED_DARK, highlightthickness=1,
                        padx=14, pady=10)
        warn.pack(fill="x", pady=(12, 0))
        tk.Label(warn, text="WICHTIG", bg="#1c1112", fg=T.RED_HI,
                 font=("Bahnschrift SemiCondensed", 10, "bold"), anchor="w").pack(fill="x")
        tk.Label(warn, text=(
            "Waehrung, Inventar, Skins und echtes Level/XP liegen serverseitig bei Red Barrels. "
            "Diese Datei enthaelt sie nicht. Der Editor aendert ausschliesslich lokale Profildaten "
            "(Tutorials, Marker, Cache, Statistiken, Seeds). EasyAntiCheat bleibt unberuehrt."),
            bg="#1c1112", fg="#c9a0a3", font=FONT_SMALL, justify="left", wraplength=980,
            anchor="w").pack(fill="x", pady=(4, 0))
        return f

    # ----------------------------------------------------------------- subjects --
    def _page_subjects(self):
        f = ttk.Frame(self.content, padding=14)
        head = ttk.Frame(f)
        head.pack(fill="x", pady=(0, 8))
        ttk.Label(head, text="SUBJEKTE", style="Head.TLabel").pack(side="left")
        ttk.Label(head, text="  //  CachedPlayerInfo", style="Sub.TLabel").pack(side="left", pady=(6, 0))

        ttk.Label(f, text="Cache-Werte fuer UI/Charakterauswahl. Das echte Level kommt vom Server.",
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 8))

        split = ttk.Frame(f)
        split.pack(fill="both", expand=True)
        split.columnconfigure(0, weight=1)
        split.rowconfigure(0, weight=1)

        left = ttk.Frame(split)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)

        filt = ttk.Frame(left)
        filt.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        ttk.Label(filt, text="Filter:").pack(side="left")
        self.subj_filter = tk.StringVar()
        ent = ttk.Entry(filt, textvariable=self.subj_filter, width=26)
        ent.pack(side="left", padx=(6, 6))
        self.subj_filter.trace_add("write", lambda *_: self.refresh_chars())
        ttk.Button(filt, text="X", style="Ghost.TButton",
                   command=lambda: self.subj_filter.set("")).pack(side="left")
        self.subj_count = ttk.Label(filt, text="", style="Muted.TLabel")
        self.subj_count.pack(side="right")

        cols = ("slot", "level", "prestige", "skill", "sex")
        self.char_tree = ttk.Treeview(left, columns=cols, show="headings", selectmode="browse")
        for c, title, w, anchor in [
            ("slot", "SLOT", 70, "w"),
            ("level", "LEVEL", 70, "e"),
            ("prestige", "PRESTIGE", 80, "e"),
            ("skill", "SKILL", 130, "w"),
            ("sex", "GESCHL.", 70, "center"),
        ]:
            self.char_tree.heading(c, text=title, command=lambda cc=c: self._sort_chars(cc))
            self.char_tree.column(c, width=w, anchor=anchor)
        self.char_tree.grid(row=1, column=0, sticky="nsew")
        sb = ttk.Scrollbar(left, orient="vertical", command=self.char_tree.yview)
        sb.grid(row=1, column=1, sticky="ns")
        self.char_tree.configure(yscrollcommand=sb.set)
        self.char_tree.bind("<<TreeviewSelect>>", self._on_char_select)

        form = tk.Frame(split, bg=T.SURFACE, highlightbackground=T.BORDER,
                        highlightthickness=1, padx=16, pady=14)
        form.grid(row=0, column=1, sticky="n")
        tk.Label(form, text="SLOT BEARBEITEN", bg=T.SURFACE, fg=T.AMBER,
                 font=("Bahnschrift SemiCondensed", 12, "bold"), anchor="w").pack(fill="x")

        def field(label, var, widget):
            row = tk.Frame(form, bg=T.SURFACE)
            row.pack(fill="x", pady=4)
            tk.Label(row, text=label, bg=T.SURFACE, fg=T.MUTED, width=12, anchor="w",
                     font=FONT_SMALL).pack(side="left")
            widget(row, var)

        self.level_var = tk.StringVar()
        self.prestige_var = tk.StringVar()
        self.skill_var = tk.StringVar()
        self.female_var = tk.BooleanVar()

        def spin(row, var):
            ttk.Spinbox(row, from_=1, to=1000, textvariable=var, width=12).pack(side="left")

        def spinp(row, var):
            ttk.Spinbox(row, from_=0, to=1000, textvariable=var, width=12).pack(side="left")

        field("Level", self.level_var, spin)
        field("Prestige", self.prestige_var, spinp)

        def skill(row, var):
            ttk.Combobox(row, textvariable=var, values=SKILL_VALUES, state="readonly",
                         width=30, font=FONT_MONO).pack(side="left")

        field("Skill", self.skill_var, skill)

        row = tk.Frame(form, bg=T.SURFACE)
        row.pack(fill="x", pady=4)
        tk.Label(row, text="Geschlecht", bg=T.SURFACE, fg=T.MUTED, width=12, anchor="w",
                 font=FONT_SMALL).pack(side="left")
        ttk.Checkbutton(row, text="weiblich", variable=self.female_var, style="Card.TCheckbutton").pack(side="left")

        ttk.Separator(form).pack(fill="x", pady=10)
        ttk.Button(form, text="Auf Slot anwenden", command=self.apply_char).pack(fill="x", pady=2)
        ttk.Button(form, text="Level/Prestige auf ALLE", command=self.apply_all_chars).pack(fill="x", pady=2)

        self.char_info = tk.Label(form, text="", bg=T.SURFACE, fg=T.MUTED, font=("Consolas", 8),
                                  wraplength=300, justify="left", anchor="w")
        self.char_info.pack(fill="x", pady=(10, 0))
        return f

    # ---------------------------------------------------------------- tutorials --
    def _page_tutorials(self):
        f = ttk.Frame(self.content, padding=14)
        head = ttk.Frame(f)
        head.pack(fill="x", pady=(0, 8))
        ttk.Label(head, text="TUTORIALS", style="Head.TLabel").pack(side="left")
        ttk.Label(head, text="  //  lokal, serverunabhaengig", style="Sub.TLabel").pack(side="left", pady=(6, 0))

        self.tut_summary = ttk.Label(f, text="", style="Muted.TLabel")
        self.tut_summary.pack(anchor="w", pady=(0, 8))

        paned = ttk.Panedwindow(f, orient="vertical")
        paned.pack(fill="both", expand=True)

        top = ttk.Frame(paned)
        top.rowconfigure(2, weight=1)
        top.columnconfigure(0, weight=1)
        paned.add(top, weight=3)

        bar = ttk.Frame(top)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        ttk.Label(bar, text="Ingame-Tutorials", style="Section.TLabel").pack(side="left")
        self.tut_filter = tk.StringVar()
        ttk.Entry(bar, textvariable=self.tut_filter, width=24).pack(side="left", padx=(10, 4))
        self.tut_filter.trace_add("write", lambda *_: self.refresh_tutorials())
        ttk.Button(bar, text="Alle erneut zeigen", style="Ghost.TButton",
                   command=self.reset_tutorials).pack(side="right", padx=(4, 0))
        ttk.Button(bar, text="Alle als gesehen", style="Ghost.TButton",
                   command=self.mark_tutorials_seen).pack(side="right", padx=(4, 0))

        cols = ("id", "count", "last")
        self.tut_tree = ttk.Treeview(top, columns=cols, show="headings", selectmode="browse")
        for c, title, w, anchor in [
            ("id", "TUTORIAL-ID", 420, "w"),
            ("count", "ANGEZEIGT", 100, "e"),
            ("last", "ZULETZT", 170, "w"),
        ]:
            self.tut_tree.heading(c, text=title)
            self.tut_tree.column(c, width=w, anchor=anchor)
        self.tut_tree.grid(row=2, column=0, sticky="nsew")
        sb = ttk.Scrollbar(top, orient="vertical", command=self.tut_tree.yview)
        sb.grid(row=2, column=1, sticky="ns")
        self.tut_tree.configure(yscrollcommand=sb.set)
        self.tut_tree.bind("<Double-1>", lambda e: self.edit_tutorial())

        tb = ttk.Frame(top)
        tb.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        ttk.Button(tb, text="Auswahl: als gesehen (1)", command=lambda: self.set_tutorial_count(1)).pack(side="left")
        ttk.Button(tb, text="Auswahl: erneut zeigen (0)", command=lambda: self.set_tutorial_count(0)).pack(side="left", padx=(6, 0))
        ttk.Button(tb, text="Auswahl: entfernen", style="Danger.TButton", command=self.remove_tutorial).pack(side="left", padx=(6, 0))
        ttk.Button(tb, text="Doppelklick = Wert editieren", style="Ghost.TButton",
                   command=self.edit_tutorial).pack(side="right")

        bottom = ttk.Frame(paned)
        bottom.rowconfigure(1, weight=1)
        bottom.columnconfigure(0, weight=1)
        paned.add(bottom, weight=1)
        hb = ttk.Frame(bottom)
        hb.grid(row=0, column=0, sticky="ew", pady=(10, 6))
        ttk.Label(hb, text="Menue-Tutorials (gesehen)", style="Section.TLabel").pack(side="left")
        ttk.Button(hb, text="Liste leeren (alle erneut zeigen)", style="Ghost.TButton",
                   command=self.clear_menu_tutorials).pack(side="right")
        self.menu_list = tk.Listbox(bottom, bg=T.SURFACE, fg=T.TEXT, bd=0,
                                    font=FONT_MONO, selectbackground=T.RED_DARK,
                                    selectforeground=T.WHITE, highlightthickness=0)
        self.menu_list.grid(row=1, column=0, sticky="nsew")
        sb2 = ttk.Scrollbar(bottom, orient="vertical", command=self.menu_list.yview)
        sb2.grid(row=1, column=1, sticky="ns")
        self.menu_list.configure(yscrollcommand=sb2.set)
        return f

    # ---------------------------------------------------------------- database --
    def _page_database(self):
        f = ttk.Frame(self.content, padding=14)
        head = ttk.Frame(f)
        head.pack(fill="x", pady=(0, 8))
        ttk.Label(head, text="DATENBANK", style="Head.TLabel").pack(side="left")
        ttk.Label(head, text="  //  Dokumente & Neu-Marker", style="Sub.TLabel").pack(side="left", pady=(6, 0))

        two = ttk.Frame(f)
        two.pack(fill="both", expand=True)
        two.columnconfigure(0, weight=1)
        two.columnconfigure(1, weight=1)
        two.rowconfigure(0, weight=1)

        docs = tk.Frame(two, bg=T.SURFACE, highlightbackground=T.BORDER,
                        highlightthickness=1, padx=14, pady=12)
        docs.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        docs.rowconfigure(2, weight=1)
        docs.columnconfigure(0, weight=1)
        tk.Label(docs, text="GESEHENE DOKUMENTE", bg=T.SURFACE, fg=T.AMBER,
                 font=("Bahnschrift SemiCondensed", 12, "bold"), anchor="w").grid(row=0, column=0, sticky="w")
        self.doc_count_lbl = tk.Label(docs, text="", bg=T.SURFACE, fg=T.MUTED, font=FONT_SMALL, anchor="w")
        self.doc_count_lbl.grid(row=1, column=0, sticky="w", pady=(2, 8))
        self.doc_list = tk.Listbox(docs, bg=T.SURFACE2, fg=T.TEXT, bd=0, font=FONT_MONO,
                                   selectbackground=T.RED_DARK, selectforeground=T.WHITE,
                                   highlightthickness=0)
        self.doc_list.grid(row=2, column=0, sticky="nsew")
        sb = ttk.Scrollbar(docs, orient="vertical", command=self.doc_list.yview)
        sb.grid(row=2, column=1, sticky="ns")
        self.doc_list.configure(yscrollcommand=sb.set)
        ttk.Button(docs, text="Gesehene Dokumente leeren", style="Danger.TButton",
                   command=self.clear_documents).grid(row=3, column=0, columnspan=2, sticky="w", pady=(10, 0))

        markers = tk.Frame(two, bg=T.SURFACE, highlightbackground=T.BORDER,
                           highlightthickness=1, padx=14, pady=12)
        markers.grid(row=0, column=1, sticky="nsew")
        markers.rowconfigure(2, weight=1)
        markers.columnconfigure(0, weight=1)
        tk.Label(markers, text="NEU-MARKER", bg=T.SURFACE, fg=T.AMBER,
                 font=("Bahnschrift SemiCondensed", 12, "bold"), anchor="w").grid(row=0, column=0, sticky="w")
        tk.Label(markers, text="Listen, die 'neu' im Menue markieren", bg=T.SURFACE,
                 fg=T.MUTED, font=FONT_SMALL, anchor="w").grid(row=1, column=0, sticky="w", pady=(2, 8))

        self.mark_tree = ttk.Treeview(markers, columns=("name", "count"), show="headings",
                                      selectmode="browse", height=7)
        self.mark_tree.heading("name", text="LISTE")
        self.mark_tree.heading("count", text="EINTRAEGE")
        self.mark_tree.column("name", width=260)
        self.mark_tree.column("count", width=90, anchor="e")
        self.mark_tree.grid(row=2, column=0, columnspan=2, sticky="nsew")
        sb2 = ttk.Scrollbar(markers, orient="vertical", command=self.mark_tree.yview)
        sb2.grid(row=2, column=2, sticky="ns")
        self.mark_tree.configure(yscrollcommand=sb2.set)
        self.mark_tree.bind("<<TreeviewSelect>>", self._on_marker_select)

        self.marker_detail = tk.Label(markers, text="", bg=T.SURFACE, fg=T.MUTED,
                                      font=("Consolas", 8), anchor="w", justify="left",
                                      wraplength=420)
        self.marker_detail.grid(row=3, column=0, columnspan=3, sticky="w", pady=(8, 0))

        rowb = ttk.Frame(markers)
        rowb.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(10, 0))
        ttk.Button(rowb, text="Ausgewaehlte Liste leeren", style="Danger.TButton",
                   command=self.clear_selected_marker).pack(side="left")
        ttk.Button(rowb, text="Alle leeren", style="Danger.TButton",
                   command=self.clear_markers).pack(side="left", padx=(6, 0))
        return f

    # ------------------------------------------------------------------- stats --
    def _page_stats(self):
        f = ttk.Frame(self.content, padding=14)
        head = ttk.Frame(f)
        head.pack(fill="x", pady=(0, 8))
        ttk.Label(head, text="STATISTIK", style="Head.TLabel").pack(side="left")
        ttk.Label(head, text="  //  Trials, Seeds, Zeitstempel", style="Sub.TLabel").pack(side="left", pady=(6, 0))

        top = ttk.Frame(f)
        top.pack(fill="both", expand=True)
        top.columnconfigure(0, weight=1)
        top.columnconfigure(1, weight=1)

        left = tk.Frame(top, bg=T.SURFACE, highlightbackground=T.BORDER,
                        highlightthickness=1, padx=14, pady=12)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left.rowconfigure(2, weight=1)
        left.columnconfigure(0, weight=1)
        tk.Label(left, text="ABGESCHLOSSENE TRIALS", bg=T.SURFACE, fg=T.AMBER,
                 font=("Bahnschrift SemiCondensed", 12, "bold"), anchor="w").grid(row=0, column=0, sticky="w")
        tk.Label(left, text="TrialsCompletedCountByFeatureSwitch", bg=T.SURFACE, fg=T.MUTED,
                 font=("Consolas", 8), anchor="w").grid(row=1, column=0, sticky="w", pady=(2, 6))
        self.stats_tree = ttk.Treeview(left, columns=("key", "value"), show="headings",
                                       selectmode="browse")
        self.stats_tree.heading("key", text="FEATURE")
        self.stats_tree.heading("value", text="WERT")
        self.stats_tree.column("key", width=280)
        self.stats_tree.column("value", width=90, anchor="e")
        self.stats_tree.grid(row=2, column=0, sticky="nsew")
        sb = ttk.Scrollbar(left, orient="vertical", command=self.stats_tree.yview)
        sb.grid(row=2, column=1, sticky="ns")
        self.stats_tree.configure(yscrollcommand=sb.set)
        rb = ttk.Frame(left)
        rb.grid(row=3, column=0, columnspan=2, sticky="w", pady=(8, 0))
        ttk.Button(rb, text="Wert aendern", command=self.edit_stat).pack(side="left")
        ttk.Button(rb, text="Hinzufuegen", command=self.add_stat).pack(side="left", padx=(6, 0))
        ttk.Button(rb, text="Loeschen", style="Danger.TButton", command=self.del_stat).pack(side="left", padx=(6, 0))

        right = tk.Frame(top, bg=T.SURFACE, highlightbackground=T.BORDER,
                         highlightthickness=1, padx=14, pady=12)
        right.grid(row=0, column=1, sticky="nsew")
        tk.Label(right, text="SEEDS & LOGIN", bg=T.SURFACE, fg=T.AMBER,
                 font=("Bahnschrift SemiCondensed", 12, "bold"), anchor="w").pack(fill="x")

        def line(label, var, now=False):
            row = tk.Frame(right, bg=T.SURFACE)
            row.pack(fill="x", pady=4)
            tk.Label(row, text=label, bg=T.SURFACE, fg=T.MUTED, width=18, anchor="w",
                     font=FONT_SMALL).pack(side="left")
            ttk.Entry(row, textvariable=var, width=18).pack(side="left")
            if now:
                ttk.Button(row, text="Jetzt", style="Ghost.TButton",
                           command=self._set_login_now).pack(side="left", padx=(6, 0))

        self.daily_seed_var = tk.StringVar()
        self.weekly_seed_var = tk.StringVar()
        self.last_login_var = tk.StringVar()
        line("Daily-Seed", self.daily_seed_var)
        line("Weekly-Seed", self.weekly_seed_var)
        line("LastLogin (Unix)", self.last_login_var, now=True)
        self.last_login_human = tk.Label(right, text="", bg=T.SURFACE, fg=T.MUTED,
                                         font=FONT_SMALL, anchor="w")
        self.last_login_human.pack(fill="x", padx=(4, 0))

        tk.Frame(right, bg=T.BORDER, height=1).pack(fill="x", pady=10)
        tk.Label(right, text="LEVEL-UP-VOICELINE", bg=T.SURFACE, fg=T.AMBER,
                 font=("Bahnschrift SemiCondensed", 10, "bold"), anchor="w").pack(fill="x")
        row = tk.Frame(right, bg=T.SURFACE)
        row.pack(fill="x", pady=4)
        tk.Label(row, text="Level", bg=T.SURFACE, fg=T.MUTED, width=18, anchor="w",
                 font=FONT_SMALL).pack(side="left")
        self.voiceline_level_var = tk.StringVar()
        ttk.Spinbox(row, from_=1, to=1000, textvariable=self.voiceline_level_var, width=8).pack(side="left")
        self.voiceline_played_var = tk.BooleanVar()
        ttk.Checkbutton(right, text="Voiceline abgespielt", variable=self.voiceline_played_var, style="Card.TCheckbutton").pack(anchor="w", pady=4)
        ttk.Button(right, text="Seeds/Login/Voiceline uebernehmen",
                   command=self.apply_stats).pack(anchor="w", pady=(8, 0))
        return f

    # ----------------------------------------------------------------- backups --
    def _page_backups(self):
        f = ttk.Frame(self.content, padding=14)
        head = ttk.Frame(f)
        head.pack(fill="x", pady=(0, 8))
        ttk.Label(head, text="BACKUPS", style="Head.TLabel").pack(side="left")
        ttk.Label(head, text="  //  sichern, vergleichen, zurueckrollen", style="Sub.TLabel").pack(side="left", pady=(6, 0))

        bar = ttk.Frame(f)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Button(bar, text="Backup jetzt erstellen", command=self.create_backup_now).pack(side="left")
        ttk.Button(bar, text="Vorschau / Diff", command=self.show_backup_diff).pack(side="left", padx=(6, 0))
        ttk.Button(bar, text="Wiederherstellen", command=self.restore_selected_backup).pack(side="left", padx=(6, 0))
        ttk.Button(bar, text="Loeschen", style="Danger.TButton", command=self.delete_selected_backup).pack(side="left", padx=(6, 0))
        ttk.Button(bar, text="Ordner oeffnen", style="Ghost.TButton", command=self.open_backup_dir).pack(side="right")

        cols = ("name", "date", "size")
        self.backup_tree = ttk.Treeview(f, columns=cols, show="headings", selectmode="browse")
        self.backup_tree.heading("name", text="DATEI")
        self.backup_tree.heading("date", text="ERSTELLT")
        self.backup_tree.heading("size", text="GROESSE")
        self.backup_tree.column("name", width=520)
        self.backup_tree.column("date", width=180)
        self.backup_tree.column("size", width=100, anchor="e")
        sb = ttk.Scrollbar(f, orient="vertical", command=self.backup_tree.yview)
        sb.pack(side="right", fill="y")
        self.backup_tree.pack(fill="both", expand=True)
        self.backup_tree.configure(yscrollcommand=sb.set)
        self.backup_tree.bind("<Double-1>", lambda e: self.show_backup_diff())

        ttk.Label(f, text=self.t("Maximal {max} Backups; aelteste werden automatisch entfernt.",
                                 max=MAX_BACKUPS),
                  style="Muted.TLabel").pack(anchor="w", pady=(6, 0))
        return f

    # ---------------------------------------------------------------- settings --
    def _page_settings(self):
        f = ttk.Frame(self.content, padding=14)
        head = ttk.Frame(f)
        head.pack(fill="x", pady=(0, 10))
        ttk.Label(head, text="EINSTELLUNGEN", style="Head.TLabel").pack(side="left")
        ttk.Label(head, text="  //  Sprache & Optionen", style="Sub.TLabel").pack(side="left", pady=(6, 0))

        card = tk.Frame(f, bg=T.SURFACE, highlightbackground=T.BORDER,
                        highlightthickness=1, padx=18, pady=16)
        card.pack(fill="x", pady=(0, 12))
        tk.Label(card, text="SPRACHE", bg=T.SURFACE, fg=T.AMBER,
                 font=("Bahnschrift SemiCondensed", 12, "bold"), anchor="w").pack(fill="x")
        tk.Label(card, text="Sprache der Benutzeroberflaeche. Standard ist Englisch.",
                 bg=T.SURFACE, fg=T.MUTED, font=FONT_SMALL, anchor="w").pack(fill="x", pady=(4, 10))
        row = tk.Frame(card, bg=T.SURFACE)
        row.pack(fill="x")
        self.lang_var = tk.StringVar(value=i18n.LANGUAGES.get(i18n.LANG, "English"))
        ttk.Combobox(row, textvariable=self.lang_var, values=["English", "Deutsch"],
                     state="readonly", width=20, font=FONT_BODY).pack(side="left")
        ttk.Button(row, text="Jetzt uebernehmen", style="Accent.TButton",
                   command=self.apply_language).pack(side="left", padx=(10, 0))
        tk.Label(card, text="Die Sprache wird sofort angewendet.", bg=T.SURFACE,
                 fg=T.MUTED, font=FONT_SMALL, anchor="w").pack(fill="x", pady=(10, 0))

        about = tk.Frame(f, bg=T.SURFACE, highlightbackground=T.BORDER,
                         highlightthickness=1, padx=18, pady=16)
        about.pack(fill="x")
        tk.Label(about, text="UEBER", bg=T.SURFACE, fg=T.AMBER,
                 font=("Bahnschrift SemiCondensed", 12, "bold"), anchor="w").pack(fill="x")
        tk.Label(about, text=("Lokaler Profil-Editor fuer The Outlast Trials.\n"
                              "Keine Waehrung/Items (serverseitig), keine Injection."),
                 bg=T.SURFACE, fg=T.MUTED, font=FONT_SMALL, anchor="w",
                 justify="left").pack(fill="x", pady=(4, 10))
        ttk.Button(about, text="GitHub-Repository oeffnen",
                   command=lambda: webbrowser.open(
                       "https://github.com/OD-999/outlast-trials-profile-editor")).pack(anchor="w")
        tk.Label(about, text=f"Version {APP_VERSION}", bg=T.SURFACE, fg=T.MUTED,
                 font=FONT_SMALL, anchor="w").pack(anchor="w", pady=(10, 0))
        return f

    def apply_language(self):
        name = self.lang_var.get()
        code = "de" if name == "Deutsch" else "en"
        i18n.set_language(code)
        self.settings["language"] = code
        save_settings(self.settings)
        self.rebuild_ui("settings")
        self.status_ok("Sprache geaendert.")

    # --------------------------------------------------------------------- raw --
    def _page_raw(self):
        f = ttk.Frame(self.content, padding=14)
        head = ttk.Frame(f)
        head.pack(fill="x", pady=(0, 8))
        ttk.Label(head, text="ROHES JSON", style="Head.TLabel").pack(side="left")
        ttk.Label(head, text="  //  fortgeschritten", style="Sub.TLabel").pack(side="left", pady=(6, 0))
        ttk.Label(f, text="Nur Werte aendern, nicht die Struktur - oder bewusst experimentieren.",
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 8))

        bar = ttk.Frame(f)
        bar.pack(fill="x", pady=(0, 6))
        self.raw_search = tk.StringVar()
        ttk.Entry(bar, textvariable=self.raw_search, width=30).pack(side="left")
        ttk.Button(bar, text="Suchen", style="Ghost.TButton", command=self.raw_find).pack(side="left", padx=(6, 0))
        ttk.Button(bar, text="Formatieren", style="Ghost.TButton", command=self.raw_format).pack(side="left", padx=(6, 0))
        ttk.Button(bar, text="Pruefen", style="Ghost.TButton", command=self.validate_raw).pack(side="left", padx=(6, 0))
        ttk.Button(bar, text="Uebernehmen", command=self.apply_raw).pack(side="left", padx=(6, 0))
        ttk.Button(bar, text="Export...", style="Ghost.TButton", command=self.raw_export).pack(side="right")
        ttk.Button(bar, text="Import...", style="Ghost.TButton", command=self.raw_import).pack(side="right", padx=(0, 6))

        wrap = ttk.Frame(f)
        wrap.pack(fill="both", expand=True)
        self.raw_text = tk.Text(wrap, wrap="none", bg=T.SURFACE, fg=T.TEXT,
                                insertbackground=T.TEXT, bd=0, relief="flat",
                                font=("Consolas", 9), undo=True, selectbackground=T.RED_DARK)
        ysb = ttk.Scrollbar(wrap, orient="vertical", command=self.raw_text.yview)
        ysb.pack(side="right", fill="y")
        self.raw_text.pack(side="left", fill="both", expand=True)
        self.raw_text.configure(yscrollcommand=ysb.set)
        self.raw_text.tag_configure("found", background=T.AMBER, foreground="#000000")
        return f

    # ================================================================ loading ==
    def refresh_profiles(self, auto_load=False):
        profiles = find_profiles()
        labels = []
        for p in profiles:
            sid = p.stem.replace("Profile-", "")
            labels.append(f"{p.name}   |   {sid}   |   "
                          f"{datetime.datetime.fromtimestamp(p.stat().st_mtime):%d.%m.%Y %H:%M}")
        self.profile_combo["values"] = labels
        if self.save_path:
            for i, p in enumerate(profiles):
                if p == self.save_path:
                    self.profile_var.set(labels[i])
                    break
        if not self.save_path and labels:
            self.profile_var.set(labels[0])
            if auto_load or self.data is None:
                self.load_profile(profiles[0])
        if not labels:
            self.status_err("Keine Profile-*.sav gefunden: {dir}", dir=str(SAVE_DIR))

    def _on_profile_selected(self, _evt=None):
        idx = self.profile_combo.current()
        profiles = find_profiles()
        if 0 <= idx < len(profiles):
            self.load_profile(profiles[idx])

    def auto_load(self):
        if not ensure_uesave():
            self.status_err("uesave.exe fehlt - Download abgebrochen.")
            return
        self.refresh_profiles(auto_load=True)
        if not find_profiles():
            self.status_err("Profil nicht gefunden: {dir}", dir=str(SAVE_DIR))

    def open_file_dialog(self):
        p = filedialog.askopenfilename(
            title=self.t("Profile-*.sav waehlen"),
            initialdir=str(SAVE_DIR if SAVE_DIR.is_dir() else Path.home()),
            filetypes=[(self.t("Outlast-Profil"), "*.sav"), (self.t("Alle Dateien"), "*.*")],
        )
        if p:
            self.load_profile(Path(p))

    def load_profile(self, path):
        self.status("Lade {name} ...", name=path.name)
        tmp_json = Path(tempfile.mkdtemp(prefix="ott_")) / "profile.json"
        try:
            res = subprocess.run(
                [str(UESAVE), "to-json", "--input", str(path), "--output", str(tmp_json)],
                capture_output=True, text=True, timeout=120,
            )
            if not tmp_json.is_file():
                raise RuntimeError("uesave to-json fehlgeschlagen:\n" + (res.stderr or res.stdout))
            self.data = json.loads(tmp_json.read_text(encoding="utf-8"))
            self.props = self.data["root"]["properties"]
            self.save_path = path
            self.chars = getp(self.props, "CachedPlayerInfo", []) or []
            self.stats = getp(self.props, "TrialsCompletedCountByFeatureSwitch", []) or []
            self.char_index = None
            self.set_dirty(False)
            self.refresh_all()
            self.status_ok("Geladen: {name} ({size})", name=path.name, size=fmt_bytes(path.stat().st_size))
        except Exception as e:
            self.msg_error("Profil konnte nicht geladen werden:\n\n{err}", err=e)
            self.status_err("Laden fehlgeschlagen.")
        finally:
            shutil.rmtree(tmp_json.parent, ignore_errors=True)

    def reload_current(self):
        if self.save_path and self.save_path.is_file():
            if self.dirty and not self.msg_yesno("Aenderungen verwerfen und neu laden?"):
                return
            self.load_profile(self.save_path)

    def refresh_all(self):
        if not self.props:
            return
        self.refresh_dashboard()
        self.refresh_chars()
        self.refresh_tutorials()
        self.refresh_database()
        self.refresh_stats()
        self.refresh_backups()
        self.refresh_raw()

    # ------------------------------------------------------------- dashboard --
    def refresh_dashboard(self):
        p = self.props or {}
        tut = getp(p, "TutorialsData", {}) or {}
        tut_arr = getp(tut, "DisplayedTutorialsData", []) or []
        menu_arr = getp(tut, "DisplayedMenuTutorialsData", []) or []
        self.card_vars["chars"].set(str(len(self.chars)))
        self.card_vars["tutorials"].set(str(len(tut_arr)))
        self.card_vars["docs"].set(str(len(getp(p, "SeenDocuments", []) or [])))
        self.card_vars["backups"].set(str(len(list(BACKUP_DIR.glob("*.sav"))) if BACKUP_DIR.is_dir() else 0))

        lines = []
        if self.save_path:
            lines.append(f"{self.t('Datei'):<14}{self.save_path.name}")
            lines.append(f"{self.t('Pfad'):<14}{self.save_path.parent}")
            lines.append(f"{self.t('SteamID'):<14}{self.save_path.stem.replace('Profile-', '')}")
            lines.append(f"{self.t('Groesse'):<14}{fmt_bytes(self.save_path.stat().st_size)}")
            lines.append(f"{self.t('Geaendert'):<14}{datetime.datetime.fromtimestamp(self.save_path.stat().st_mtime):%d.%m.%Y %H:%M:%S}")
            lines.append("")
        lines.append(f"{self.t('Charakter-Slots'):<25}{len(self.chars)}")
        lines.append(f"{self.t('Ingame-Tutorials'):<25}{len(tut_arr)}")
        lines.append(f"{self.t('Menue-Tutorials'):<25}{len(menu_arr)}")
        lines.append(f"{self.t('Gesehene Dokumente'):<25}{len(getp(p, 'SeenDocuments', []) or [])}")
        lines.append("")
        lines.append(f"{self.t('LastLogin'):<14}{getp(p, 'LastLoginDate')}  ({human_ts(getp(p, 'LastLoginDate'))})")
        lines.append(f"{self.t('Daily-Seed'):<14}{getp(p, 'LastSeenTaskDailySeed')}")
        lines.append(f"{self.t('Weekly-Seed'):<14}{getp(p, 'LastSeenTaskWeeklySeed')}")
        lines.append(f"{self.t('Version'):<14}{getp(p, 'Version')}")
        lines.append(f"{self.t('NumberOfSave'):<14}{getp(p, 'NumberOfSave')}")
        self.info_text.configure(state="normal")
        self.info_text.delete("1.0", "end")
        self.info_text.insert("1.0", "\n".join(lines))
        self.info_text.configure(state="disabled")

        self._set_check("save", bool(self.save_path))
        self._set_check("uesave", UESAVE.is_file())
        self._set_check("game", not game_running(), invert_color=True)
        self._set_check("cloud", (SAVE_DIR / "steam_autocloud.vdf").is_file())
        self._set_check("backup", bool(list(BACKUP_DIR.glob("*.sav"))) if BACKUP_DIR.is_dir() else False)

    def _set_check(self, key, ok, invert_color=False):
        if key not in self.check_labels:
            return
        dot, lbl = self.check_labels[key]
        color = T.GREEN if ok else T.RED_HI
        dot.configure(fg=color)
        lbl.configure(fg=T.TEXT if ok else T.MUTED)

    # --------------------------------------------------------------- subjects --
    def refresh_chars(self):
        flt = (self.subj_filter.get() if hasattr(self, "subj_filter") else "").strip().lower()
        for i in self.char_tree.get_children():
            self.char_tree.delete(i)
        shown = 0
        for i, c in enumerate(self.chars):
            lvl = getp(c, "PlayerLevel", 0)
            pre = getp(c, "PrestigeCount", 0)
            sex = "W" if getp(c, "bIsFemale", False) else "M"
            sk = short_skill(getp(c, "ActiveSkillType", "None"))
            hay = f"{i + 1} {lvl} {pre} {sex} {sk}".lower()
            if flt and flt not in hay:
                continue
            self.char_tree.insert("", "end", iid=str(i),
                                  values=(f"#{i + 1:03d}", lvl, pre, sk, sex))
            shown += 1
        self.subj_count.configure(text=self.t("{shown} / {total} Slots", shown=shown, total=len(self.chars)))
        if self.char_index is not None and self.char_tree.exists(str(self.char_index)):
            self.char_tree.selection_set(str(self.char_index))
            self._on_char_select()
        elif shown and self.char_index is None:
            first = self.char_tree.get_children()[0]
            self.char_tree.selection_set(first)
            self._on_char_select()

    def _sort_chars(self, col):
        keymap = {"slot": lambda c: 0, "level": lambda c: getp(c, "PlayerLevel", 0),
                  "prestige": lambda c: getp(c, "PrestigeCount", 0),
                  "skill": lambda c: short_skill(getp(c, "ActiveSkillType", "")),
                  "sex": lambda c: bool(getp(c, "bIsFemale", False))}
        rev = getattr(self, "_sort_rev", {}).get(col, False)
        self.chars.sort(key=keymap.get(col, keymap["level"]), reverse=rev)
        if not hasattr(self, "_sort_rev"):
            self._sort_rev = {}
        self._sort_rev[col] = not rev
        self.char_index = None
        self.refresh_chars()

    def _on_char_select(self, _evt=None):
        sel = self.char_tree.selection()
        if not sel:
            return
        self.char_index = int(sel[0])
        c = self.chars[self.char_index]
        self.level_var.set(str(getp(c, "PlayerLevel", 1)))
        self.prestige_var.set(str(getp(c, "PrestigeCount", 0)))
        skill = getp(c, "ActiveSkillType", "EActiveSkillType::None")
        self.skill_var.set(skill if skill in SKILL_VALUES else "EActiveSkillType::None")
        self.female_var.set(bool(getp(c, "bIsFemale", False)))
        pid = getp(c, "ProfileId", {}) or {}
        self.char_info.configure(
            text=self.t("Profil-ID") + "\n" + "\n".join(f"{k.replace('_0', '')}: {v}" for k, v in pid.items())
        )

    def _read_char_form(self):
        try:
            lvl = int(self.level_var.get())
            pre = int(self.prestige_var.get())
        except ValueError:
            self.msg_error("Level/Prestige muessen Zahlen sein.")
            return None
        if lvl < 1 or pre < 0:
            self.msg_error("Level >= 1 und Prestige >= 0.")
            return None
        return lvl, pre

    def apply_char(self):
        if self.char_index is None:
            self.msg_info("Bitte zuerst einen Slot waehlen.")
            return
        vals = self._read_char_form()
        if not vals:
            return
        lvl, pre = vals
        c = self.chars[self.char_index]
        setp(c, "PlayerLevel", lvl)
        setp(c, "PrestigeCount", pre)
        setp(c, "ActiveSkillType", self.skill_var.get())
        setp(c, "bIsFemale", bool(self.female_var.get()))
        self.set_dirty(True)
        idx = self.char_index
        self.refresh_chars()
        if self.char_tree.exists(str(idx)):
            self.char_tree.selection_set(str(idx))
            self.char_tree.see(str(idx))
        self.status_ok("Charakter-Slot aktualisiert (Cache).")

    def apply_all_chars(self):
        vals = self._read_char_form()
        if not vals:
            return
        lvl, pre = vals
        if not self.msg_yesno("Level {lvl} / Prestige {pre} auf ALLE {count} Slots setzen?", lvl=lvl, pre=pre, count=len(self.chars)):
            return
        for c in self.chars:
            setp(c, "PlayerLevel", lvl)
            setp(c, "PrestigeCount", pre)
        self.set_dirty(True)
        self.refresh_chars()
        self.status_ok("Alle Slots aktualisiert (Cache).")

    # -------------------------------------------------------------- tutorials --
    def _tutorials(self):
        tut = getp(self.props, "TutorialsData", {}) or {}
        return tut, getp(tut, "DisplayedTutorialsData", []) or [], getp(tut, "DisplayedMenuTutorialsData", []) or []

    def refresh_tutorials(self):
        tut, arr, menu = self._tutorials()
        self.tut_summary.configure(text=self.t(
            "{ingame} Ingame-Tutorials  //  {menu} Menue-Tutorials  //  {docs} Dokumente",
            ingame=len(arr), menu=len(menu), docs=len(getp(self.props, 'SeenDocuments', []) or [])))
        flt = (self.tut_filter.get() if hasattr(self, "tut_filter") else "").strip().lower()
        for i in self.tut_tree.get_children():
            self.tut_tree.delete(i)
        for i, e in enumerate(arr):
            tid = getp(e, "TutorialId", "")
            if flt and flt not in str(tid).lower():
                continue
            cnt = getp(e, "NumberOfTimeDisplayed", 0)
            last = ticks_to_str(getp(e, "LastDisplayedTime", 0))
            self.tut_tree.insert("", "end", iid=str(i), values=(tid, cnt, last))
        self.menu_list.delete(0, "end")
        for m in menu:
            self.menu_list.insert("end", str(m))

    def _selected_tut(self):
        sel = self.tut_tree.selection()
        return int(sel[0]) if sel else None

    def set_tutorial_count(self, value):
        idx = self._selected_tut()
        if idx is None:
            self.msg_info("Bitte ein Tutorial waehlen.")
            return
        _, arr, _ = self._tutorials()
        e = arr[idx]
        setp(e, "NumberOfTimeDisplayed", int(value))
        self.set_dirty(True)
        self.refresh_tutorials()
        self.status_ok("Tutorial '{id}' -> {count}", id=getp(e, 'TutorialId', ''), count=value)

    def edit_tutorial(self):
        idx = self._selected_tut()
        if idx is None:
            return
        _, arr, _ = self._tutorials()
        e = arr[idx]
        cur = int(getp(e, "NumberOfTimeDisplayed", 0))
        v = simpledialog.askinteger(APP_NAME, self.t("Anzahl fuer '{id}':", id=getp(e, 'TutorialId', '')),
                                    initialvalue=cur, minvalue=0, maxvalue=999)
        if v is not None:
            setp(e, "NumberOfTimeDisplayed", v)
            self.set_dirty(True)
            self.refresh_tutorials()

    def remove_tutorial(self):
        idx = self._selected_tut()
        if idx is None:
            return
        _, arr, _ = self._tutorials()
        e = arr[idx]
        if self.msg_yesno("Eintrag '{id}' entfernen?", id=getp(e, 'TutorialId', '')):
            arr.pop(idx)
            self.set_dirty(True)
            self.refresh_tutorials()

    def reset_tutorials(self):
        if not self.msg_yesno("Alle Tutorials zuruecksetzen?\n\nSie werden erneut angezeigt."):
            return
        tut, _, _ = self._tutorials()
        setp(tut, "DisplayedTutorialsData", [])
        setp(tut, "DisplayedMenuTutorialsData", [])
        setp(tut, "FirstTimeEquippedAnyItemTutorialDisplayedTime", 0)
        self.set_dirty(True)
        self.refresh_tutorials()
        self.refresh_dashboard()
        self.status_ok("Tutorials zurueckgesetzt.")

    def mark_tutorials_seen(self):
        _, arr, _ = self._tutorials()
        changed = 0
        for e in arr:
            k = key_of(e, "NumberOfTimeDisplayed")
            if k and int(e[k]) < 1:
                e[k] = 1
                changed += 1
        self.set_dirty(True)
        self.refresh_tutorials()
        self.status_ok("{changed} Eintraege als gesehen markiert.", changed=changed)

    def clear_menu_tutorials(self):
        if not self.msg_yesno("Menue-Tutorial-Liste leeren?"):
            return
        tut, _, _ = self._tutorials()
        setp(tut, "DisplayedMenuTutorialsData", [])
        self.set_dirty(True)
        self.refresh_tutorials()
        self.status_ok("Menue-Tutorials geleert.")

    # --------------------------------------------------------------- database --
    def refresh_database(self):
        docs = getp(self.props, "SeenDocuments", []) or []
        self.doc_count_lbl.configure(text=self.t("{count} Eintraege", count=len(docs)))
        self.doc_list.delete(0, "end")
        for d in docs:
            self.doc_list.insert("end", str(d))
        for i in self.mark_tree.get_children():
            self.mark_tree.delete(i)
        for k in SEEN_LIST_KEYS:
            items = getp(self.props, k, []) or []
            self.mark_tree.insert("", "end", iid=k, values=(k, len(items)))
        self._on_marker_select()

    def _on_marker_select(self, _evt=None):
        sel = self.mark_tree.selection()
        if not sel:
            self.marker_detail.configure(text="")
            return
        k = sel[0]
        items = getp(self.props, k, []) or []
        self.marker_detail.configure(text=truncate(", ".join(str(x) for x in items), 380) or self.t("(leer)"))

    def clear_documents(self):
        if not self.msg_yesno("Liste der gesehenen Dokumente leeren?"):
            return
        setp(self.props, "SeenDocuments", [])
        self.set_dirty(True)
        self.refresh_database()
        self.refresh_dashboard()
        self.status_ok("Gesehene Dokumente geleert.")

    def clear_selected_marker(self):
        sel = self.mark_tree.selection()
        if not sel:
            self.msg_info("Bitte eine Liste waehlen.")
            return
        k = sel[0]
        if self.msg_yesno("Liste '{key}' leeren?", key=k):
            setp(self.props, k, [])
            self.set_dirty(True)
            self.refresh_database()
            self.status_ok("{key} geleert.", key=k)

    def clear_markers(self):
        if not self.msg_yesno("Alle 'gesehen'-Listen leeren?\n\nMenues/News werden wieder als neu markiert."):
            return
        for k in SEEN_LIST_KEYS:
            setp(self.props, k, [])
        self.set_dirty(True)
        self.refresh_database()
        self.status_ok("Alle Marker geleert.")

    # ------------------------------------------------------------------ stats --
    def refresh_stats(self):
        for i in self.stats_tree.get_children():
            self.stats_tree.delete(i)
        for i, e in enumerate(self.stats):
            if isinstance(e, dict):
                self.stats_tree.insert("", "end", iid=str(i),
                                       values=(e.get("key", ""), e.get("value", "")))
        self.daily_seed_var.set(str(getp(self.props, "LastSeenTaskDailySeed", "")))
        self.weekly_seed_var.set(str(getp(self.props, "LastSeenTaskWeeklySeed", "")))
        login = getp(self.props, "LastLoginDate", "")
        self.last_login_var.set(str(login))
        self.last_login_human.configure(text=human_ts(login))
        vl = getp(self.props, "LastLevelGainedVoicelineInfo", {}) or {}
        self.voiceline_level_var.set(str(getp(vl, "Level", 1)))
        self.voiceline_played_var.set(bool(getp(vl, "bVoicelinePlayed", False)))

    def _selected_stat(self):
        sel = self.stats_tree.selection()
        if not sel:
            return None
        try:
            return self.stats[int(sel[0])]
        except Exception:
            return None

    def edit_stat(self):
        e = self._selected_stat()
        if not e:
            self.msg_info("Bitte einen Eintrag waehlen.")
            return
        v = simpledialog.askinteger(APP_NAME, self.t("Neuer Wert fuer {key}:", key=e.get('key')),
                                    initialvalue=int(e.get("value", 0)))
        if v is not None:
            e["value"] = v
            self.set_dirty(True)
            self.refresh_stats()

    def add_stat(self):
        key = simpledialog.askstring(APP_NAME, self.t("Feature-Key (z.B. denizens_story):"))
        if not key:
            return
        v = simpledialog.askinteger(APP_NAME, self.t("Wert:"), initialvalue=0)
        if v is None:
            return
        self.stats.append({"key": key, "value": v})
        setp(self.props, "TrialsCompletedCountByFeatureSwitch", self.stats)
        self.set_dirty(True)
        self.refresh_stats()

    def del_stat(self):
        e = self._selected_stat()
        if not e:
            self.msg_info("Bitte einen Eintrag waehlen.")
            return
        if self.msg_yesno("Eintrag '{key}' loeschen?", key=e.get('key')):
            self.stats.remove(e)
            setp(self.props, "TrialsCompletedCountByFeatureSwitch", self.stats)
            self.set_dirty(True)
            self.refresh_stats()

    def _set_login_now(self):
        self.last_login_var.set(str(int(datetime.datetime.now().timestamp())))
        self.last_login_human.configure(text=human_ts(self.last_login_var.get()))

    def apply_stats(self):
        try:
            daily = int(self.daily_seed_var.get())
            weekly = int(self.weekly_seed_var.get())
            login = int(self.last_login_var.get())
            vlvl = int(self.voiceline_level_var.get())
        except ValueError:
            self.msg_error("Seeds, LastLogin und Level muessen Zahlen sein.")
            return
        setp(self.props, "LastSeenTaskDailySeed", daily)
        setp(self.props, "LastSeenTaskWeeklySeed", weekly)
        setp(self.props, "LastLoginDate", login)
        vl = getp(self.props, "LastLevelGainedVoicelineInfo", {}) or {}
        setp(vl, "Level", vlvl)
        setp(vl, "bVoicelinePlayed", bool(self.voiceline_played_var.get()))
        self.set_dirty(True)
        self.refresh_stats()
        self.refresh_dashboard()
        self.status_ok("Seeds/Login/Voiceline uebernommen.")

    # ---------------------------------------------------------------- backups --
    def refresh_backups(self):
        for i in self.backup_tree.get_children():
            self.backup_tree.delete(i)
        if not BACKUP_DIR.is_dir():
            return
        items = sorted(BACKUP_DIR.glob("*.sav"), key=lambda p: p.stat().st_mtime, reverse=True)
        for b in items:
            self.backup_tree.insert("", "end", iid=b.name, values=(
                b.name,
                datetime.datetime.fromtimestamp(b.stat().st_mtime).strftime("%d.%m.%Y %H:%M:%S"),
                fmt_bytes(b.stat().st_size),
            ))
        if hasattr(self, "card_vars") and "backups" in self.card_vars:
            self.card_vars["backups"].set(str(len(items)))

    def create_backup_now(self):
        if not self.save_path or not self.save_path.is_file():
            self.msg_info("Kein Profil geladen.")
            return
        B = self._backup_file(self.save_path)
        self.refresh_backups()
        self.refresh_dashboard()
        self.msg_info("Backup erstellt:\n{path}", path=B)

    def _backup_file(self, src):
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        base = src.stem
        dst = BACKUP_DIR / f"{base}.{stamp}.sav"
        n = 1
        while dst.exists():
            dst = BACKUP_DIR / f"{base}.{stamp}-{n}.sav"
            n += 1
        shutil.copy2(src, dst)
        self._prune_backups()
        return dst

    def _prune_backups(self):
        items = sorted(BACKUP_DIR.glob("*.sav"), key=lambda p: p.stat().st_mtime, reverse=True)
        for old in items[MAX_BACKUPS:]:
            try:
                old.unlink()
            except Exception:
                pass

    def _selected_backup(self):
        sel = self.backup_tree.selection()
        if not sel:
            return None
        p = BACKUP_DIR / sel[0]
        return p if p.is_file() else None

    def _backup_to_json(self, path):
        tmp = Path(tempfile.mkdtemp(prefix="ott_bk_")) / "b.json"
        try:
            res = subprocess.run([str(UESAVE), "to-json", "--input", str(path), "--output", str(tmp)],
                                 capture_output=True, text=True, timeout=120)
            if not tmp.is_file():
                raise RuntimeError(res.stderr or res.stdout)
            return json.loads(tmp.read_text(encoding="utf-8"))
        finally:
            shutil.rmtree(tmp.parent, ignore_errors=True)

    def show_backup_diff(self):
        b = self._selected_backup()
        if not b:
            self.msg_info("Bitte ein Backup waehlen.")
            return
        try:
            old = self._backup_to_json(b)["root"]["properties"]
            new = self.props
        except Exception as e:
            self.msg_error("Backup konnte nicht gelesen werden:\n{err}", err=e)
            return
        lines = []
        self._diff(old, new, "", lines)
        if not lines:
            lines = [self.t("Keine Unterschiede zwischen Backup und aktuellem Stand.")]
        win = tk.Toplevel(self)
        win.title(self.t("Backup-Vergleich - {name}", name=b.name))
        win.geometry("900x600")
        win.configure(bg=T.BG)
        win.transient(self)
        tk.Label(win, text=self.t("BACKUP  ->  AKTUELL"), bg=T.BG, fg=T.AMBER,
                 font=("Bahnschrift SemiCondensed", 14, "bold")).pack(anchor="w", padx=14, pady=(12, 4))
        tk.Label(win, text=truncate(str(b), 120), bg=T.BG, fg=T.MUTED,
                 font=("Consolas", 8)).pack(anchor="w", padx=14)
        txt = tk.Text(win, bg=T.SURFACE, fg=T.TEXT, font=("Consolas", 9), bd=0,
                      relief="flat", wrap="word")
        txt.pack(fill="both", expand=True, padx=14, pady=10)
        txt.insert("1.0", "\n".join(lines[:2000]))
        txt.configure(state="disabled")

    def _diff(self, a, b, path, out):
        if len(out) > 1200:
            return
        if type(a) is not type(b):
            out.append(f"{path or '<root>'}: {truncate(a, 60)}  ->  {truncate(b, 60)}")
            return
        if isinstance(a, dict):
            for k in sorted(set(a) | set(b), key=str):
                if k not in a:
                    out.append(self.t("{path}.{key}: (neu) -> {val}", path=path, key=k, val=truncate(b[k], 60)))
                elif k not in b:
                    out.append(self.t("{path}.{key}: {val} -> (entfernt)", path=path, key=k, val=truncate(a[k], 60)))
                else:
                    self._diff(a[k], b[k], f"{path}.{k}" if path else k, out)
        elif isinstance(a, list):
            if len(a) != len(b):
                out.append(self.t("{path}: Liste {old} -> {new}", path=path, old=len(a), new=len(b)))
            elif a != b:
                out.append(self.t("{path}: {count} Eintraege geaendert", path=path, count=len(a)))
        else:
            if a != b:
                out.append(f"{path}: {truncate(a, 70)}  ->  {truncate(b, 70)}")

    def restore_selected_backup(self):
        b = self._selected_backup()
        if not b:
            self.msg_info("Bitte ein Backup waehlen.")
            return
        if game_running():
            self.msg_error("Spiel zuerst schliessen.")
            return
        if not self.msg_yesno("'{name}' ueber das aktuelle Profil kopieren?\n\nDer aktuelle Stand wird vorher gesichert.", name=b.name):
            return
        pre = self._backup_file(self.save_path)
        shutil.copy2(b, self.save_path)
        self.load_profile(self.save_path)
        self.msg_info("Backup wiederhergestellt.\nVorheriger Stand: {path}", path=pre)

    def delete_selected_backup(self):
        b = self._selected_backup()
        if not b:
            self.msg_info("Bitte ein Backup waehlen.")
            return
        if self.msg_yesno("Backup '{name}' loeschen?", name=b.name):
            b.unlink()
            self.refresh_backups()
            self.refresh_dashboard()

    # -------------------------------------------------------------------- raw --
    def refresh_raw(self):
        if self.data is None:
            return
        self.raw_text.delete("1.0", "end")
        self.raw_text.insert("1.0", json.dumps(self.data, ensure_ascii=False, indent=2))

    def raw_find(self):
        term = self.raw_search.get()
        self.raw_text.tag_remove("found", "1.0", "end")
        if not term:
            return
        idx = "1.0"
        count = 0
        while True:
            idx = self.raw_text.search(term, idx, nocase=True, stopindex="end")
            if not idx:
                break
            end = f"{idx}+{len(term)}c"
            self.raw_text.tag_add("found", idx, end)
            idx = end
            count += 1
            if count > 500:
                break
        self.status_ok("{count} Treffer fuer '{term}'.", count=count, term=term)

    def raw_format(self):
        try:
            data = json.loads(self.raw_text.get("1.0", "end"))
            self.raw_text.delete("1.0", "end")
            self.raw_text.insert("1.0", json.dumps(data, ensure_ascii=False, indent=2))
            self.status_ok("JSON formatiert.")
        except Exception as e:
            self.msg_error("JSON-Fehler:\n{err}", err=e)

    def validate_raw(self):
        try:
            data = json.loads(self.raw_text.get("1.0", "end"))
            if "root" not in data or "properties" not in data["root"]:
                raise ValueError(self.t("root.properties fehlt."))
            self.msg_info("JSON ist gueltig.")
        except Exception as e:
            self.msg_error("JSON-Fehler:\n{err}", err=e)

    def apply_raw(self):
        try:
            data = json.loads(self.raw_text.get("1.0", "end"))
            if "root" not in data or "properties" not in data["root"]:
                raise ValueError(self.t("root.properties fehlt."))
        except Exception as e:
            self.msg_error("JSON nicht uebernommen:\n{err}", err=e)
            return
        self.data = data
        self.props = data["root"]["properties"]
        self.chars = getp(self.props, "CachedPlayerInfo", []) or []
        self.stats = getp(self.props, "TrialsCompletedCountByFeatureSwitch", []) or []
        self.char_index = None
        self.set_dirty(True)
        self.refresh_all()
        self.status_ok("Rohes JSON uebernommen.")

    def raw_export(self):
        p = filedialog.asksaveasfilename(defaultextension=".json",
                                         filetypes=[("JSON", "*.json")],
                                         initialfile="profile.json")
        if p:
            Path(p).write_text(self.raw_text.get("1.0", "end"), encoding="utf-8")
            self.status_ok("JSON exportiert: {path}", path=p)

    def raw_import(self):
        p = filedialog.askopenfilename(filetypes=[("JSON", "*.json"), (self.t("Alle Dateien"), "*.*")])
        if p:
            try:
                text = Path(p).read_text(encoding="utf-8")
                json.loads(text)
                self.raw_text.delete("1.0", "end")
                self.raw_text.insert("1.0", text)
                self.status_ok("JSON importiert (noch nicht uebernommen).")
            except Exception as e:
                self.msg_error("Import fehlgeschlagen:\n{err}", err=e)

    # ------------------------------------------------------------------- save --
    def save(self):
        if not self.save_path or self.data is None:
            self.msg_info("Kein Profil geladen.")
            return
        if game_running():
            self.msg_error("The Outlast Trials laeuft noch.\n\nBitte das Spiel komplett schliessen und erneut sichern.")
            return
        if not self.msg_yesno("Profil jetzt sichern?\n\n- Automatisches Backup wird angelegt.\n- Spiel muss geschlossen sein.\n- Waehrung/Inventar bleiben unveraendert (serverseitig).\n\nFortfahren?"):
            return

        tmpdir = Path(tempfile.mkdtemp(prefix="ott_save_"))
        tmp_json = tmpdir / "profile.json"
        tmp_sav = tmpdir / "profile.sav"
        try:
            tmp_json.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
            res = subprocess.run([str(UESAVE), "from-json", "--input", str(tmp_json),
                                  "--output", str(tmp_sav)],
                                 capture_output=True, text=True, timeout=120)
            if not tmp_sav.is_file():
                raise RuntimeError("uesave from-json fehlgeschlagen:\n" + (res.stderr or res.stdout))
            res2 = subprocess.run([str(UESAVE), "test-resave", str(tmp_sav)],
                                  capture_output=True, text=True, timeout=120)
            if res2.returncode != 0:
                raise RuntimeError("Neue Datei ist nicht lesbar:\n" + (res2.stderr or res2.stdout))

            backup = self._backup_file(self.save_path)
            shutil.copy2(tmp_sav, self.save_path)
            self.set_dirty(False)
            self.load_profile(self.save_path)
            self.msg_info("Gespeichert.\n\nBackup:\n{path}\n\nHinweis: Steam Cloud synchronisiert beim naechsten Start.", path=backup)
        except Exception as e:
            self.msg_error("Sichern fehlgeschlagen:\n\n{err}", err=e)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    # ------------------------------------------------------------------ misc --
    def open_backup_dir(self):
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        os.startfile(str(BACKUP_DIR))

    def open_save_dir(self):
        if SAVE_DIR.is_dir():
            os.startfile(str(SAVE_DIR))
        else:
            self.msg_info("Ordner nicht gefunden:\n{dir}", dir=SAVE_DIR)

    def msg_info(self, text, **kwargs):
        messagebox.showinfo(APP_NAME, self.t(text, **kwargs))

    def msg_error(self, text, **kwargs):
        messagebox.showerror(APP_NAME, self.t(text, **kwargs))

    def msg_yesno(self, text, **kwargs):
        return messagebox.askyesno(APP_NAME, self.t(text, **kwargs))

    def set_dirty(self, value):
        self.dirty = value
        self.title(APP_NAME + ("  *" if value else ""))
        self.dirty_lbl.configure(
            text=self.t("UNGESPEICHERTE AENDERUNGEN  //  {name}", name=self.save_path.name) if value else ""
        )

    def status(self, text, **kwargs):
        self.status_var.set(self.t(text, **kwargs))
        self.status_lbl.configure(fg=T.MUTED)

    def status_ok(self, text, **kwargs):
        self.status_var.set(self.t(text, **kwargs))
        self.status_lbl.configure(fg=T.GREEN)

    def status_err(self, text, **kwargs):
        self.status_var.set(self.t(text, **kwargs))
        self.status_lbl.configure(fg=T.RED_HI)

    def _on_close(self):
        self.settings["geometry"] = self.geometry()
        save_settings(self.settings)
        self.destroy()


# ----------------------------------------------------------------------------
# Self-test / headless check
# ----------------------------------------------------------------------------
def selftest():
    if not UESAVE.is_file():
        print("ERROR: uesave.exe missing:", UESAVE)
        return 1
    profiles = find_profiles()
    if not profiles:
        print("ERROR: no profile in", SAVE_DIR)
        return 1
    src = profiles[0]
    tmp = Path(tempfile.mkdtemp(prefix="ott_selftest_"))
    try:
        j, s = tmp / "p.json", tmp / "p.sav"
        r = subprocess.run([str(UESAVE), "to-json", "--input", str(src), "--output", str(j)],
                           capture_output=True, text=True)
        if not j.is_file():
            print("to-json ERROR:", r.stderr)
            return 1
        data = json.loads(j.read_text(encoding="utf-8"))
        props = data["root"]["properties"]
        j.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        r = subprocess.run([str(UESAVE), "from-json", "--input", str(j), "--output", str(s)],
                           capture_output=True, text=True)
        if not s.is_file():
            print("from-json ERROR:", r.stderr)
            return 1
        r = subprocess.run([str(UESAVE), "test-resave", str(s)], capture_output=True, text=True)
        tut = props.get("TutorialsData_0", {})
        print("Profile:       ", src.name)
        print("Properties:    ", len(props))
        print("Tutorials:     ", len(tut.get("DisplayedTutorialsData_0", [])))
        print("Menu tutorials:", len(tut.get("DisplayedMenuTutorialsData_0", [])))
        print("Characters:    ", len(props.get("CachedPlayerInfo_0", [])))
        print("Roundtrip:     ", "OK" if r.returncode == 0 else "FAILED")
        return 0 if r.returncode == 0 else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    global SAVE_DIR, BACKUP_DIR
    settings = load_settings()
    lang = settings.get("language", "en")
    if "--lang" in sys.argv:
        try:
            lang = sys.argv[sys.argv.index("--lang") + 1]
        except Exception:
            pass
    i18n.set_language(lang)
    if "--demo" in sys.argv:
        SAVE_DIR = DATA_DIR / "demo"
        BACKUP_DIR = DATA_DIR / "demo" / "Backups"
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    app = App()
    if "--uitest" in sys.argv:
        app.auto_load()
        app.update()
        app.destroy()
        print("UI OK")
        return
    app.mainloop()


if __name__ == "__main__":
    main()
