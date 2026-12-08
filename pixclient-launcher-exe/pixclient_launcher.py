import base64
import ctypes
import hashlib
import io
import json
import math
import os
import random
import shutil
import struct
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox
import urllib.parse
import urllib.request
import webbrowser
import zipfile
from datetime import datetime, timezone
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageTk
    HAS_PIL = True
except Exception:
    HAS_PIL = False

APP_TITLE = "PIX CLIENT LAUNCHER"
APP_VERSION = "v1"

BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

SHOP_URL = "https://printo-shop.com/collections/pix-hacks"

VERSIONS = [
    {
        "id": "v1.8-1.21.11",
        "brand": "PixHack",
        "label": "PixHack v1.8",
        "mc": "1.21.11",
        "mod_ver": "1.8",
        "bound_ver": "1.8.0",
        "has_ultra": False,
        "fallback_loader": "0.19.5",
        "desc": "Klassiker fuer Minecraft 1.21.11: Visual X-Ray, Freecam, Spieler-Radar, Smart-KillAura, 50ms ShieldBreak, Fly, PixVault-1.8 & Minigames.",
        "highlights": ["Visual X-Ray", "Freecam & Radar", "50ms ShieldBreak"],
        "license_files": ["pixhack_license_v1_8.dat"],
        "accent": "#b84dff",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "50ms ShieldBreak & Crit-Modi",
                "Auto-Sprint & Auto-Heal",
                "Fliegen (Normal & Anti-Kick) + NoFall",
                "Minigames beitreten",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray (Erze & Truhen)",
                "Freecam (Geister-Kamera)",
                "Spieler-Radar & Auto-Loeschen",
                "Ultra-Fly & Minigames hosten",
            ],
            "ultra": [
                "Erst ab PixHack v2.0 verfuegbar",
                "v1.8 bietet Free & Premium",
                "Fuer Self-Fight auf v2.0+ wechseln",
                "Fuer Auto-Lava auf v2.0+ wechseln",
                "Lizenz-System: PixVault-1.8",
            ],
        },
    },
    {
        "id": "v2.0-1.21.11",
        "brand": "PixHack",
        "label": "PixHack v2.0 (1.21.11)",
        "mc": "1.21.11",
        "mod_ver": "2.0",
        "bound_ver": "2.0.0",
        "has_ultra": True,
        "fallback_loader": "0.19.5",
        "desc": "Ultra Pass Update fuer 1.21.11: Full Self Fighting, Auto-Lava, Auto-Heal, Freecam, Visual X-Ray, 48m Radar & PixVault-2.0.",
        "highlights": ["Full Self Fighting", "Auto-Lava & Heal", "Freecam & X-Ray"],
        "license_files": ["pixhack_license_v2_0.dat"],
        "accent": "#d946ef",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "50ms ShieldBreak & Crit-Modi",
                "Auto-Sprint & Auto-Heal",
                "Fliegen (Normal & Anti-Kick) + NoFall",
                "Minigames beitreten",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Spieler-Radar & Auto-Loeschen",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Unbegrenztes Full Self Fighting",
                "Auto-Lava (Feuer-Kombo)",
                "Automatische PvP-Assistenten",
                "Lizenz-System: PixVault-2.0",
            ],
        },
    },
    {
        "id": "v2.0-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.0 (26.2)",
        "mc": "26.2",
        "mod_ver": "2.0",
        "bound_ver": "2.0.0",
        "has_ultra": True,
        "fallback_loader": "0.19.5",
        "desc": "26.2 Port (Java 25): Full Self Fighting (Normal & Unauffaellig), Auto-Lava, Auto-Cobweb, Freecam, /pix Tarnmodus & PixVault-2.0.",
        "highlights": ["Self-Fight Unauff.", "Auto-Lava & Cobweb", "/pix Tarnmodus"],
        "license_files": ["pixhack_license_v2_0.dat"],
        "accent": "#e040fb",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "50ms ShieldBreak & Crit-Modi",
                "Auto-Sprint & Auto-Heal",
                "Fliegen + NoFall & Minigames",
                "/pix Service- & Tarnmodus",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Self-Fight: Normal & Unauffaellig",
                "Auto-Lava & Auto-Cobweb",
                "Unbegrenzt ohne Tageslimit",
                "Lizenz-System: PixVault-2.0",
            ],
        },
    },
    {
        "id": "v2.1-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.1 (26.2)",
        "mc": "26.2",
        "mod_ver": "2.1",
        "bound_ver": "2.1.0",
        "has_ultra": True,
        "fallback_loader": "0.19.5",
        "desc": "Team-Update fuer 26.2 (Anti-Timer-Kick gefixt): /hunt, /team create|join|hunt, Positions-Merker bei Auto-Lava, Auto-Cobweb & PixVault-2.1.",
        "highlights": ["/hunt & /team", "Anti-Timer-Fix", "Lava-Merker"],
        "license_files": ["pixhack_license_v2_1.dat"],
        "accent": "#ffbe3b",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "Anti-Timer-Kick-Fix (kein Kick!)",
                "50ms ShieldBreak & Auto-Heal",
                "Fliegen + NoFall & /pix Modus",
                "Minigames beitreten",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Self-Fight: Normal & Unauffaellig",
                "/hunt & /team (Team-Jagd)",
                "Auto-Lava Merker & Auto-Cobweb",
                "Lizenz-System: PixVault-2.1",
            ],
        },
    },
    {
        "id": "v2.2-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.2 (26.2)",
        "mc": "26.2",
        "mod_ver": "2.2",
        "bound_ver": "2.2.0",
        "has_ultra": True,
        "fallback_loader": "0.19.5",
        "desc": "Profi-Update fuer 26.2 (Anti-Timer-Kick gefixt): Self-Fight Normal / Unauffaellig / Profi + 1v1-Fix, Squad-Hunt (2-5+) & Soft-Block-Abbau.",
        "highlights": ["Profi Self-Fight", "Squad-Hunt 2-5+", "Anti-Timer-Fix"],
        "license_files": ["pixhack_license_v2_2.dat"],
        "accent": "#22d3ee",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "Anti-Timer-Kick-Fix (20 TPS safe)",
                "50ms ShieldBreak & Auto-Heal",
                "Fliegen + NoFall & Minigames",
                "/pix mit Launcher-Erkennung",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Self-Fight: Normal, Unauff. & PROFI",
                "1v1-Fix + Offhand-Schild-Timing",
                "Squad-Hunt 360° (2-5+) & Weg-Abbau",
                "Auto-Lava, Cobweb & PixVault-2.2",
            ],
        },
    },
    {
        "id": "v2.2-26.3",
        "brand": "Pix Client",
        "label": "Pix Client v2.2 (26.3)",
        "mc": "26.3",
        "mod_ver": "2.2",
        "bound_ver": "2.2.0",
        "has_ultra": True,
        "fallback_loader": "0.20.1",
        "desc": "Neuester Pix Client fuer MC 26.3 (SDL3 + Anti-Timer-Fix): Profi-Modus, 1v1-Fix, Squad-Hunt 360°, Soft-Block-Abbau & PixVault-2.2.",
        "highlights": ["Profi + 1v1-Fix", "Squad-Hunt 360°", "MC 26.3 SDL3"],
        "license_files": ["pixclient_license_v2_2.dat", "pixhack_license_v2_2.dat"],
        "accent": "#38e58d",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "MC 26.3 SDL3 + Anti-Timer-Fix",
                "50ms ShieldBreak & Auto-Heal",
                "Fliegen + NoFall & Minigames",
                "/pix mit Launcher-Erkennung",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Self-Fight: Normal, Unauff. & PROFI",
                "1v1-Fix + Offhand-Schild-Timing",
                "Squad-Hunt 360° (2-5+) & Weg-Abbau",
                "Auto-Lava, Cobweb & PixVault-2.2",
            ],
        },
    },
]

SKIN_POSES = [
    ("default", "Stehend"),
    ("marching", "Laufen"),
    ("lunging", "Kampf"),
    ("crouching", "Sneak"),
    ("head", "Kopf"),
]

FPS_BOOST_FLAGS = (
    "-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=50 "
    "-XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC "
    "-XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 "
    "-XX:G1HeapRegionSize=8M -XX:G1ReservePercent=15"
)

THEMES = {
    "neon": {
        "name": "Neon Violett (Standard)",
        "BG": "#080412",
        "PANEL": "#110820",
        "CARD": "#1d0f36",
        "CARD_HOVER": "#2a164d",
        "SUB_CARD": "#150a28",
        "INPUT_BG": "#100620",
        "BORDER": "#6f2dc2",
        "BORDER_DIM": "#2e1754",
        "TEXT": "#f7f2ff",
        "MUTED": "#a896cc",
        "ACCENT": "#b84dff",
        "MAGENTA": "#f04dff",
        "CYAN": "#22d3ee",
        "GOLD": "#ffbe3b",
        "GREEN": "#38e58d",
        "RED": "#ff5c77",
        "STAGE_BG": "#080312",
    },
    "dark": {
        "name": "Dark Modus (Pitch Black)",
        "BG": "#0a0b0e",
        "PANEL": "#12141a",
        "CARD": "#1a1d24",
        "CARD_HOVER": "#252933",
        "SUB_CARD": "#14171d",
        "INPUT_BG": "#0e1015",
        "BORDER": "#3e4659",
        "BORDER_DIM": "#262b36",
        "TEXT": "#f2f4f8",
        "MUTED": "#9aa3b5",
        "ACCENT": "#7c6bff",
        "MAGENTA": "#a87dff",
        "CYAN": "#38bdf8",
        "GOLD": "#fbbf24",
        "GREEN": "#34d399",
        "RED": "#f87171",
        "STAGE_BG": "#0a0b0e",
    },
    "light": {
        "name": "Hell-Modus (Clean Light)",
        "BG": "#eaedf5",
        "PANEL": "#ffffff",
        "CARD": "#f3f5fb",
        "CARD_HOVER": "#e4e8f7",
        "SUB_CARD": "#ebeef8",
        "INPUT_BG": "#ffffff",
        "BORDER": "#7c4dff",
        "BORDER_DIM": "#cfd6e6",
        "TEXT": "#161829",
        "MUTED": "#545d78",
        "ACCENT": "#7c3aed",
        "MAGENTA": "#a21caf",
        "CYAN": "#0284c7",
        "GOLD": "#b45309",
        "GREEN": "#059669",
        "RED": "#dc2626",
        "STAGE_BG": "#130b24",
    },
    "cyber_blue": {
        "name": "Cyber Blue (Ocean Neon)",
        "BG": "#040b14",
        "PANEL": "#081524",
        "CARD": "#0f2238",
        "CARD_HOVER": "#16314f",
        "SUB_CARD": "#0b1a2c",
        "INPUT_BG": "#06101c",
        "BORDER": "#0ea5e9",
        "BORDER_DIM": "#173759",
        "TEXT": "#eef8ff",
        "MUTED": "#8cb3d4",
        "ACCENT": "#38bdf8",
        "MAGENTA": "#22d3ee",
        "CYAN": "#67e8f9",
        "GOLD": "#fbbf24",
        "GREEN": "#34d399",
        "RED": "#fb7185",
        "STAGE_BG": "#040b14",
    },
    "crimson": {
        "name": "Crimson Red (Obsidian)",
        "BG": "#100508",
        "PANEL": "#1a080e",
        "CARD": "#290e18",
        "CARD_HOVER": "#3b1422",
        "SUB_CARD": "#200a12",
        "INPUT_BG": "#14060a",
        "BORDER": "#e11d48",
        "BORDER_DIM": "#4c1727",
        "TEXT": "#fff1f4",
        "MUTED": "#c996a5",
        "ACCENT": "#f43f5e",
        "MAGENTA": "#fb7185",
        "CYAN": "#38bdf8",
        "GOLD": "#fbbf24",
        "GREEN": "#34d399",
        "RED": "#ff4d6d",
        "STAGE_BG": "#0f0407",
    },
}

BG = THEMES["neon"]["BG"]
PANEL = THEMES["neon"]["PANEL"]
CARD = THEMES["neon"]["CARD"]
CARD_HOVER = THEMES["neon"]["CARD_HOVER"]
SUB_CARD = THEMES["neon"]["SUB_CARD"]
INPUT_BG = THEMES["neon"]["INPUT_BG"]
BORDER = THEMES["neon"]["BORDER"]
BORDER_DIM = THEMES["neon"]["BORDER_DIM"]
TEXT = THEMES["neon"]["TEXT"]
MUTED = THEMES["neon"]["MUTED"]
ACCENT = THEMES["neon"]["ACCENT"]
MAGENTA = THEMES["neon"]["MAGENTA"]
CYAN = THEMES["neon"]["CYAN"]
GOLD = THEMES["neon"]["GOLD"]
GREEN = THEMES["neon"]["GREEN"]
RED = THEMES["neon"]["RED"]
STAGE_BG = THEMES["neon"]["STAGE_BG"]


def apply_global_theme(theme_key: str):
    global BG, PANEL, CARD, CARD_HOVER, SUB_CARD, INPUT_BG, BORDER, BORDER_DIM
    global TEXT, MUTED, ACCENT, MAGENTA, CYAN, GOLD, GREEN, RED, STAGE_BG
    t = THEMES.get(theme_key, THEMES["neon"])
    BG = t["BG"]
    PANEL = t["PANEL"]
    CARD = t["CARD"]
    CARD_HOVER = t["CARD_HOVER"]
    SUB_CARD = t["SUB_CARD"]
    INPUT_BG = t["INPUT_BG"]
    BORDER = t["BORDER"]
    BORDER_DIM = t["BORDER_DIM"]
    TEXT = t["TEXT"]
    MUTED = t["MUTED"]
    ACCENT = t["ACCENT"]
    MAGENTA = t["MAGENTA"]
    CYAN = t["CYAN"]
    GOLD = t["GOLD"]
    GREEN = t["GREEN"]
    RED = t["RED"]
    STAGE_BG = t["STAGE_BG"]



def init_windows_hidpi_and_appid():
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PixClient.Launcher.NextGen.6")
    except Exception:
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def resource_path(rel_path: str) -> Path:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return Path(base) / rel_path
    return Path(__file__).resolve().parent / rel_path


def get_default_mc_dir() -> Path:
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA", "")
        if appdata:
            return Path(appdata) / ".minecraft"
    elif sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "minecraft"
    return Path.home() / ".minecraft"


def get_launcher_data_dir() -> Path:
    if sys.platform == "win32":
        local = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or str(Path.home())
        base = Path(local) / "PixClientLauncher"
    else:
        base = Path.home() / ".pixclient_launcher"
    base.mkdir(parents=True, exist_ok=True)
    return base


def detect_mc_username(mc_dir: Path) -> str:
    acc_file = mc_dir / "launcher_accounts.json"
    if not acc_file.exists():
        return ""
    try:
        data = json.loads(acc_file.read_text(encoding="utf-8"))
        accounts = data.get("accounts", {})
        active_id = data.get("activeAccountLocalId", "")
        if active_id and active_id in accounts:
            prof = accounts[active_id].get("minecraftProfile") or {}
            if prof.get("name"):
                return str(prof["name"])
        for acc in accounts.values():
            prof = acc.get("minecraftProfile") or {}
            if prof.get("name"):
                return str(prof["name"])
    except Exception:
        pass
    return ""


def http_get_bytes(url: str, timeout: int = 12) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def http_get_json(url: str, timeout: int = 12):
    return json.loads(http_get_bytes(url, timeout=timeout).decode("utf-8"))


def hex_lerp(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return f"#{int(r1 + (r2 - r1) * t):02x}{int(g1 + (g2 - g1) * t):02x}{int(b1 + (b2 - b1) * t):02x}"


def ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def inspect_pix_jar_bytes(jar_bytes: bytes, fallback_name: str = ""):
    """Liest fabric.mod.json direkt aus einer .jar, um exakt Version (1.8/2.0/2.1/2.2) & MC (1.21.11/26.2/26.3) zu bestimmen."""
    try:
        with zipfile.ZipFile(io.BytesIO(jar_bytes), "r") as zf:
            if "fabric.mod.json" not in zf.namelist():
                return None
            meta = json.loads(zf.read("fabric.mod.json").decode("utf-8", errors="ignore"))
            mod_id = str(meta.get("id", "")).lower()
            if mod_id not in ("pixhack", "pixclient"):
                return None
            ver = str(meta.get("version", "")).strip()
            mc_dep = str((meta.get("depends") or {}).get("minecraft", ""))
            name_str = str(meta.get("name", "")) + " " + fallback_name

            mc = ""
            for cand in ("26.3", "26.2", "1.21.11"):
                if cand in mc_dep or cand in name_str:
                    mc = cand
                    break
            if not mc:
                mc = "26.3" if mod_id == "pixclient" else "26.2"

            if ver.startswith("1.8"):
                return "v1.8-1.21.11"
            if ver.startswith("2.0"):
                return "v2.0-1.21.11" if mc == "1.21.11" else "v2.0-26.2"
            if ver.startswith("2.1"):
                return "v2.1-26.2"
            if ver.startswith("2.2"):
                return "v2.2-26.3" if (mc == "26.3" or mod_id == "pixclient") else "v2.2-26.2"
    except Exception:
        return None
    return None


# ==============================================================================
# ECHTE 3D SOFTWARE-RENDER-ENGINE FUER MINECRAFT SKINS
# ==============================================================================
def make_default_neon_skin():
    skin = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(skin)
    d.rectangle((0, 0, 31, 15), fill=(26, 13, 48, 255))
    d.rectangle((8, 0, 23, 7), fill=(36, 16, 66, 255))
    d.rectangle((9, 11, 10, 12), fill=(240, 80, 255, 255))
    d.rectangle((13, 11, 14, 12), fill=(240, 80, 255, 255))
    d.rectangle((40, 8, 47, 8), fill=(184, 77, 255, 255))
    d.rectangle((40, 15, 47, 15), fill=(184, 77, 255, 255))
    d.rectangle((40, 8, 40, 15), fill=(184, 77, 255, 255))
    d.rectangle((47, 8, 47, 15), fill=(184, 77, 255, 255))
    d.rectangle((16, 16, 39, 31), fill=(30, 14, 56, 255))
    d.rectangle((22, 22, 25, 27), fill=(184, 77, 255, 255))
    d.rectangle((23, 23, 24, 26), fill=(34, 211, 238, 255))
    d.rectangle((40, 16, 55, 31), fill=(24, 11, 46, 255))
    d.rectangle((44, 28, 47, 29), fill=(184, 77, 255, 255))
    d.rectangle((32, 48, 47, 63), fill=(24, 11, 46, 255))
    d.rectangle((36, 60, 39, 61), fill=(184, 77, 255, 255))
    d.rectangle((0, 16, 15, 31), fill=(20, 9, 38, 255))
    d.rectangle((4, 29, 7, 30), fill=(140, 55, 220, 255))
    d.rectangle((16, 48, 31, 63), fill=(20, 9, 38, 255))
    d.rectangle((20, 61, 23, 62), fill=(140, 55, 220, 255))
    return skin


def _find_perspective_coeffs(dst_quad, src_quad):
    A = []
    B = []
    for (x, y), (u, v) in zip(dst_quad, src_quad):
        A.append([x, y, 1.0, 0.0, 0.0, 0.0, -u * x, -u * y])
        B.append(u)
        A.append([0.0, 0.0, 0.0, x, y, 1.0, -v * x, -v * y])
        B.append(v)
    n = 8
    for i in range(n):
        max_row = max(range(i, n), key=lambda r: abs(A[r][i]))
        if abs(A[max_row][i]) < 1e-10:
            return None
        A[i], A[max_row] = A[max_row], A[i]
        B[i], B[max_row] = B[max_row], B[i]
        piv = A[i][i]
        for j in range(i, n):
            A[i][j] /= piv
        B[i] /= piv
        for r in range(n):
            if r != i:
                f = A[r][i]
                if f != 0.0:
                    for j in range(i, n):
                        A[r][j] -= f * A[i][j]
                    B[r] -= f * B[i]
    return tuple(B)


def _rot_x(p, rad):
    c, s = math.cos(rad), math.sin(rad)
    return (p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c)


def _rot_y(p, rad):
    c, s = math.cos(rad), math.sin(rad)
    return (p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c)


def _rot_z(p, rad):
    c, s = math.cos(rad), math.sin(rad)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])


def _v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _v_norm(a):
    l = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-9 else (0.0, 0.0, 1.0)


def _extract_box_uvs(skin, u: int, v: int, w: int, h: int, d: int, flip_x: bool = False):
    def crop_face(x0, y0, fw, fh, fx=False):
        im = skin.crop((x0, y0, x0 + fw, y0 + fh)).convert("RGBA")
        if fx:
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        return im

    faces = {
        "front":  crop_face(u + d,         v + d, w, h, flip_x),
        "back":   crop_face(u + d + w + d, v + d, w, h, flip_x),
        "right":  crop_face(u,             v + d, d, h, flip_x),
        "left":   crop_face(u + d + w,     v + d, d, h, flip_x),
        "top":    crop_face(u + d,         v,     w, d, flip_x),
        "bottom": crop_face(u + d + w,     v,     w, d, flip_x),
    }
    if flip_x:
        faces["left"], faces["right"] = faces["right"], faces["left"]
    return faces


def _make_cuboid_mesh(size, offset, face_textures, inflate: float = 0.0):
    hw = size[0] * 0.5 + inflate
    hh = size[1] * 0.5 + inflate
    hd = size[2] * 0.5 + inflate
    ox, oy, oz = offset

    v000 = (ox - hw, oy - hh, oz - hd)
    v100 = (ox + hw, oy - hh, oz - hd)
    v110 = (ox + hw, oy + hh, oz - hd)
    v010 = (ox - hw, oy + hh, oz - hd)
    v001 = (ox - hw, oy - hh, oz + hd)
    v101 = (ox + hw, oy - hh, oz + hd)
    v111 = (ox + hw, oy + hh, oz + hd)
    v011 = (ox - hw, oy + hh, oz + hd)

    quads = [
        ("front",  [v011, v111, v101, v001]),
        ("back",   [v110, v010, v000, v100]),
        ("right",  [v010, v011, v001, v000]),
        ("left",   [v111, v110, v100, v101]),
        ("top",    [v010, v110, v111, v011]),
        ("bottom", [v001, v101, v100, v000]),
    ]
    out = []
    for fname, verts in quads:
        tex = face_textures.get(fname)
        if tex is None or tex.getbbox() is None:
            continue
        out.append((verts, tex, inflate > 0.0))
    return out


def make_enemy_crimson_skin():
    """Bedrohlicher 64x64 Cyber-Gegner-Skin (Obsidian & gluehendes Karmesinrot) fuer den 3D Boss-Kampf."""
    skin = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(skin)
    # Kopf dunkel-obsidian + rote gluehende Augen & Visier
    d.rectangle((0, 0, 31, 15), fill=(24, 14, 22, 255))
    d.rectangle((8, 0, 23, 7), fill=(36, 16, 28, 255))
    d.rectangle((8, 8, 15, 15), fill=(32, 18, 28, 255))
    d.rectangle((9, 11, 10, 12), fill=(255, 50, 75, 255))
    d.rectangle((13, 11, 14, 12), fill=(255, 50, 75, 255))
    d.rectangle((10, 14, 13, 14), fill=(190, 35, 55, 255))
    # Roter Helm-Rand auf Hat-Layer
    d.rectangle((40, 8, 47, 9), fill=(220, 38, 68, 255))
    d.rectangle((40, 8, 40, 15), fill=(165, 24, 48, 255))
    d.rectangle((47, 8, 47, 15), fill=(165, 24, 48, 255))
    # Ruestungs-Torso mit rotem Energie-Kern
    d.rectangle((16, 16, 39, 31), fill=(28, 16, 26, 255))
    d.rectangle((21, 21, 26, 28), fill=(160, 22, 46, 255))
    d.rectangle((22, 22, 25, 27), fill=(255, 72, 96, 255))
    # Arme mit roten Schulter- & Handgelenk-Ringen
    d.rectangle((40, 16, 55, 31), fill=(26, 14, 24, 255))
    d.rectangle((44, 20, 47, 21), fill=(210, 35, 65, 255))
    d.rectangle((44, 28, 47, 29), fill=(255, 65, 90, 255))
    d.rectangle((32, 48, 47, 63), fill=(26, 14, 24, 255))
    d.rectangle((36, 52, 39, 53), fill=(210, 35, 65, 255))
    d.rectangle((36, 60, 39, 61), fill=(255, 65, 90, 255))
    # Beine + Stiefel
    d.rectangle((0, 16, 15, 31), fill=(20, 11, 20, 255))
    d.rectangle((4, 29, 7, 31), fill=(185, 32, 58, 255))
    d.rectangle((16, 48, 31, 63), fill=(20, 11, 20, 255))
    d.rectangle((20, 61, 23, 63), fill=(185, 32, 58, 255))
    return skin


def _make_3d_sword_mesh(theme: str = "hero"):
    def solid_tex(w, h, color, hi=None):
        im = Image.new("RGBA", (w, h), color)
        if hi:
            px = im.load()
            for y in range(h):
                for x in range(w):
                    if (x + y) % 2 == 0:
                        px[x, y] = hi
        return im

    if theme == "enemy":
        blade_main = solid_tex(2, 11, (225, 42, 68, 255), (255, 118, 128, 255))
        blade_edge = solid_tex(1, 11, (168, 18, 42, 255), (255, 72, 92, 255))
        guard_tex = solid_tex(5, 2, (255, 175, 42, 255), (255, 224, 115, 255))
        handle_tex = solid_tex(2, 4, (58, 30, 34, 255), (82, 42, 48, 255))
        pommel_tex = solid_tex(2, 2, (255, 70, 95, 255), (255, 165, 175, 255))
    else:
        blade_main = solid_tex(2, 11, (182, 82, 255, 255), (232, 156, 255, 255))
        blade_edge = solid_tex(1, 11, (132, 46, 222, 255), (206, 110, 255, 255))
        guard_tex = solid_tex(5, 2, (42, 224, 140, 255), (105, 255, 185, 255))
        handle_tex = solid_tex(2, 4, (86, 54, 38, 255), (112, 72, 52, 255))
        pommel_tex = solid_tex(2, 2, (34, 211, 238, 255), (130, 245, 255, 255))

    def all_faces(f_tex, s_tex=None):
        s = s_tex or f_tex
        return {"front": f_tex, "back": f_tex, "left": s, "right": s, "top": s, "bottom": s}

    meshes = []
    meshes.extend(_make_cuboid_mesh((1.3, 1.3, 4.2), (0.0, -9.6, 0.2), all_faces(handle_tex)))
    meshes.extend(_make_cuboid_mesh((1.8, 1.8, 1.4), (0.0, -9.6, -2.2), all_faces(pommel_tex)))
    meshes.extend(_make_cuboid_mesh((1.6, 5.2, 1.5), (0.0, -9.4, 2.8), all_faces(guard_tex)))
    meshes.extend(_make_cuboid_mesh((1.0, 2.2, 11.2), (0.0, -9.0, 9.0), all_faces(blade_main, blade_edge)))
    meshes.extend(_make_cuboid_mesh((0.8, 1.4, 2.2), (0.0, -8.9, 15.2), all_faces(blade_edge)))
    return meshes


class MinecraftSkin3DRenderer:
    def __init__(self, skin_img, sword_theme: str = "hero"):
        self.skin = skin_img.convert("RGBA")
        if self.skin.width != 64 or self.skin.height not in (32, 64):
            self.skin = self.skin.resize((64, 64 if self.skin.height >= 48 else 32), Image.Resampling.NEAREST)
        self.is_modern = self.skin.height >= 64
        self.is_slim = False
        if self.is_modern:
            try:
                if self.skin.getpixel((54, 20))[3] == 0:
                    self.is_slim = True
            except Exception:
                pass
        self.arm_w = 3 if self.is_slim else 4
        self.sword_theme = sword_theme
        self._build_parts()

    def _build_parts(self):
        s = self.skin
        aw = self.arm_w

        self.head_mesh = _make_cuboid_mesh((8, 8, 8), (0, 4, 0), _extract_box_uvs(s, 0, 0, 8, 8, 8), 0.0)
        if self.is_modern:
            self.head_mesh += _make_cuboid_mesh((8, 8, 8), (0, 4, 0), _extract_box_uvs(s, 32, 0, 8, 8, 8), 0.52)

        self.body_mesh = _make_cuboid_mesh((8, 12, 4), (0, -6, 0), _extract_box_uvs(s, 16, 16, 8, 12, 4), 0.0)
        if self.is_modern:
            self.body_mesh += _make_cuboid_mesh((8, 12, 4), (0, -6, 0), _extract_box_uvs(s, 16, 32, 8, 12, 4), 0.32)

        self.rarm_mesh = _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 40, 16, aw, 12, 4), 0.0)
        if self.is_modern:
            self.rarm_mesh += _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 40, 32, aw, 12, 4), 0.30)

        if self.is_modern:
            self.larm_mesh = _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 32, 48, aw, 12, 4), 0.0)
            self.larm_mesh += _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 48, 48, aw, 12, 4), 0.30)
        else:
            self.larm_mesh = _make_cuboid_mesh((4, 12, 4), (0, -4, 0), _extract_box_uvs(s, 40, 16, 4, 12, 4, flip_x=True), 0.0)

        self.rleg_mesh = _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 16, 4, 12, 4), 0.0)
        if self.is_modern:
            self.rleg_mesh += _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 32, 4, 12, 4), 0.28)

        if self.is_modern:
            self.lleg_mesh = _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 16, 48, 4, 12, 4), 0.0)
            self.lleg_mesh += _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 48, 4, 12, 4), 0.28)
        else:
            self.lleg_mesh = _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 16, 4, 12, 4, flip_x=True), 0.0)

        self.sword_mesh = _make_3d_sword_mesh(self.sword_theme)

    def render_frame(
        self,
        pose: str,
        t: float,
        width: int,
        height: int,
        cam_yaw_deg: float,
        cam_pitch_deg: float,
        red_flash: bool = False,
        fall_tilt_deg: float = 0.0,
    ):
        s = math.sin(t)
        c_val = math.cos(t)

        head_rot = (s * 4.0, math.sin(t * 0.5) * 14.0, 0.0)
        body_rot = (0.0, 0.0, 0.0)
        rarm_rot = (s * 7.0, 0.0, -4.0 - s * 2.0)
        larm_rot = (-s * 7.0, 0.0, 4.0 + s * 2.0)
        rleg_rot = (0.0, 0.0, 0.0)
        lleg_rot = (0.0, 0.0, 0.0)
        hip_offset = (0.0, 0.0, 0.0)
        show_sword = False

        if pose == "marching":
            head_rot = (3.0 + s * 3.0, c_val * 7.0, 0.0)
            body_rot = (5.0, s * 4.5, 0.0)
            rarm_rot = (-s * 48.0, 0.0, -5.0)
            larm_rot = (s * 48.0, 0.0, 5.0)
            rleg_rot = (s * 44.0, 0.0, 0.0)
            lleg_rot = (-s * 44.0, 0.0, 0.0)
            hip_offset = (0.0, abs(s) * 1.4, 0.0)
        elif pose == "lunging":
            swing = s + 0.35 * math.sin(2.0 * t)
            head_rot = (-5.0, -14.0 + s * 6.0, 0.0)
            body_rot = (10.0, -16.0 + swing * 10.0, 0.0)
            rarm_rot = (58.0 + swing * 48.0, -12.0 + swing * 18.0, -10.0)
            larm_rot = (-28.0 - s * 10.0, 12.0, 16.0)
            rleg_rot = (26.0, 0.0, -3.0)
            lleg_rot = (-26.0, 0.0, 3.0)
            hip_offset = (0.0, -0.7 + abs(s) * 0.9, 1.0)
            show_sword = True
        elif pose == "hurt":
            # Zurueckgeschleudert bei Treffer
            head_rot = (-22.0, 12.0, -8.0)
            body_rot = (-18.0, 8.0, 0.0)
            rarm_rot = (32.0, 0.0, -36.0)
            larm_rot = (26.0, 0.0, 36.0)
            rleg_rot = (-24.0, 0.0, -6.0)
            lleg_rot = (16.0, 0.0, 6.0)
            hip_offset = (0.0, 1.5, -2.5)
            show_sword = True
        elif pose == "victory":
            # Heroische Sieger-Pose: Arme & Schwert triumphierend nach oben!
            head_rot = (-8.0 + s * 4.0, math.sin(t * 0.6) * 14.0, 0.0)
            body_rot = (-4.0, 0.0, 0.0)
            rarm_rot = (142.0 + s * 14.0, -10.0, -18.0)
            larm_rot = (128.0 - s * 12.0, 10.0, 22.0)
            rleg_rot = (6.0, 0.0, -4.0)
            lleg_rot = (-6.0, 0.0, 4.0)
            hip_offset = (0.0, abs(s) * 1.8, 0.0)
            show_sword = True
        elif pose == "crouching":
            head_rot = (-8.0 + s * 2.5, math.sin(t * 0.5) * 12.0, 0.0)
            body_rot = (28.0, 0.0, 0.0)
            rarm_rot = (24.0 + s * 5.0, 0.0, -6.0)
            larm_rot = (24.0 - s * 5.0, 0.0, 6.0)
            rleg_rot = (-12.0, 0.0, 0.0)
            lleg_rot = (-12.0, 0.0, 0.0)
            hip_offset = (0.0, -2.5, -2.5)
        elif pose == "head":
            head_rot = (s * 9.0, 0.0, 0.0)

        arm_x = 4.0 + self.arm_w * 0.5
        sh_world = (0.0, 9.8, 3.2) if pose == "crouching" else (hip_offset[0], 12.0 + hip_offset[1], hip_offset[2])

        parts_to_draw = []
        if pose == "head":
            parts_to_draw.append((self.head_mesh, (0.0, -4.0, 0.0), head_rot))
        else:
            parts_to_draw.append((self.head_mesh, sh_world, head_rot))
            parts_to_draw.append((self.body_mesh, sh_world, body_rot))
            rarm_pos = (sh_world[0] - arm_x, sh_world[1] - 2.0, sh_world[2])
            larm_pos = (sh_world[0] + arm_x, sh_world[1] - 2.0, sh_world[2])
            parts_to_draw.append((self.rarm_mesh, rarm_pos, rarm_rot))
            if show_sword:
                parts_to_draw.append((self.sword_mesh, rarm_pos, rarm_rot))
            parts_to_draw.append((self.larm_mesh, larm_pos, larm_rot))
            parts_to_draw.append((self.rleg_mesh, (hip_offset[0] - 2.0, hip_offset[1], hip_offset[2]), rleg_rot))
            parts_to_draw.append((self.lleg_mesh, (hip_offset[0] + 2.0, hip_offset[1], hip_offset[2]), lleg_rot))

        yaw_r = math.radians(cam_yaw_deg)
        pitch_r = math.radians(cam_pitch_deg)
        tilt_r = math.radians(fall_tilt_deg)
        cam_dist = 30.0 if pose == "head" else 56.0
        focal = (width / 260.0) * (280.0 if pose == "head" else 315.0)
        center_y_world = 0.0 if pose == "head" else 3.2
        light_dir = _v_norm((0.35, 0.65, 0.75))

        render_list = []
        for mesh, pos, rot_deg in parts_to_draw:
            rx, ry, rz = math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2])
            for verts, tex, is_overlay in mesh:
                cam_verts = []
                for p in verts:
                    q = _rot_z(p, rz)
                    q = _rot_x(q, rx)
                    q = _rot_y(q, ry)
                    q = (q[0] + pos[0], q[1] + pos[1] - center_y_world, q[2] + pos[2])
                    if abs(fall_tilt_deg) > 0.1:
                        # Minecraft-Todes-Kippung um die Fuesse (y = -15)
                        q = (q[0], q[1] + 14.0, q[2])
                        q = _rot_z(q, tilt_r)
                        q = (q[0], q[1] - 14.0, q[2])
                    q = _rot_y(q, yaw_r)
                    q = _rot_x(q, pitch_r)
                    cam_verts.append(q)

                e1 = _v_sub(cam_verts[1], cam_verts[0])
                e2 = _v_sub(cam_verts[3], cam_verts[0])
                normal = _v_cross(e2, e1)

                proj = []
                z_sum = 0.0
                behind = False
                for cv in cam_verts:
                    zc = cam_dist - cv[2]
                    if zc < 2.0:
                        behind = True
                        break
                    sx = width * 0.5 + (cv[0] * focal) / zc
                    sy = height * 0.52 - (cv[1] * focal) / zc
                    proj.append((sx, sy))
                    z_sum += cv[2]
                if behind:
                    continue

                s_cross = (proj[1][0] - proj[0][0]) * (proj[3][1] - proj[0][1]) - (proj[1][1] - proj[0][1]) * (proj[3][0] - proj[0][0])
                if s_cross <= 0.5:
                    continue

                ndotl = max(0.0, _v_dot(_v_norm(normal), light_dir))
                shade = 0.60 + 0.44 * ndotl
                avg_z = z_sum * 0.25 + (0.20 if is_overlay else 0.0)
                render_list.append((avg_z, proj, tex, shade))

        render_list.sort(key=lambda item: item[0])
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))

        for _z, proj, tex, shade in render_list:
            xs = [p[0] for p in proj]
            ys = [p[1] for p in proj]
            min_x = max(0, int(math.floor(min(xs))) - 1)
            max_x = min(width, int(math.ceil(max(xs))) + 1)
            min_y = max(0, int(math.floor(min(ys))) - 1)
            max_y = min(height, int(math.ceil(max(ys))) + 1)
            bw, bh = max_x - min_x, max_y - min_y
            if bw <= 1 or bh <= 1:
                continue

            local_dst = [(p[0] - min_x, p[1] - min_y) for p in proj]
            tw, th = tex.size
            src_quad = [(0.0, 0.0), (float(tw), 0.0), (float(tw), float(th)), (0.0, float(th))]
            coeffs = _find_perspective_coeffs(local_dst, src_quad)
            if coeffs is None:
                continue

            shaded_tex = ImageEnhance.Brightness(tex).enhance(shade) if abs(shade - 1.0) > 0.04 else tex
            warped = shaded_tex.transform((bw, bh), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.NEAREST)
            mask = Image.new("L", (bw, bh), 0)
            ImageDraw.Draw(mask).polygon(local_dst, fill=255)
            r, g, b, a = warped.split()
            final_a = ImageChops.multiply(a, mask)
            warped = Image.merge("RGBA", (r, g, b, final_a))
            canvas.alpha_composite(warped, (min_x, min_y))

        if red_flash:
            # Echter Minecraft-Schadens-Rotstich (nur auf sichtbare Pixel)
            r, g, b, a = canvas.split()
            red_layer = Image.new("RGBA", (width, height), (255, 38, 56, 130))
            rl_r, rl_g, rl_b, rl_a = red_layer.split()
            red_layer = Image.merge("RGBA", (rl_r, rl_g, rl_b, ImageChops.multiply(rl_a, a)))
            canvas = Image.alpha_composite(canvas, red_layer)

        return canvas

# ==============================================================================
# ERSTEINRICHTUNG: EXAKTER MINECRAFT-NAME (EINMALIG BEIM ALLERERSTEN START)
# ==============================================================================
class FirstRunSetupOverlay:
    """
    Erscheint einmalig beim ersten Start von Pix Client v1:
    Fragt den exakten Minecraft-Namen ab, damit 3D-Skin & Client-Daten geladen werden koennen,
    und startet danach sofort die 30-Sekunden Epic-Startanimation.
    """
    def __init__(self, app, on_confirmed):
        self.app = app
        self.root = app.root
        self.on_confirmed = on_confirmed
        self.active = False
        self.overlay_frame = None
        self.bg_canvas = None
        self.phase = 0.0
        self.stars = []
        self.err_var = tk.StringVar(value="")

    def start(self):
        if self.active:
            return
        self.active = True
        self.phase = 0.0
        self.stars = [
            {
                "x": random.uniform(20, 1180),
                "y": random.uniform(20, 690),
                "vy": random.uniform(12.0, 34.0),
                "s": random.choice([2, 3, 4]),
                "col": random.choice([ACCENT, MAGENTA, CYAN, "#ffffff"]),
            }
            for _ in range(36)
        ]

        self.overlay_frame = tk.Frame(self.root, bg="#060210")
        self.overlay_frame.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.overlay_frame.lift()

        self.bg_canvas = tk.Canvas(self.overlay_frame, bg="#060210", highlightthickness=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1.0, relheight=1.0)

        # Zentrierte Neon-Setup-Karte
        card = tk.Frame(
            self.overlay_frame, bg="#130826",
            highlightbackground=MAGENTA, highlightthickness=2
        )
        card.place(relx=0.5, rely=0.5, anchor="center", width=540)

        top_bar = tk.Frame(card, bg="#1c0d38", height=6)
        top_bar.pack(fill="x")
        tk.Frame(top_bar, bg=CYAN, height=2).pack(fill="x", side="bottom")

        body = tk.Frame(card, bg="#130826")
        body.pack(fill="both", expand=True, padx=32, pady=24)

        if self.app.logo_card_photo:
            tk.Label(body, image=self.app.logo_card_photo, bg="#130826").pack(pady=(0, 10))

        tk.Label(
            body, text=f"WILLKOMMEN BEI PIX CLIENT {APP_VERSION}",
            bg="#130826", fg="#ffffff", font=("Segoe UI", 16, "bold")
        ).pack()
        tk.Label(
            body, text="ERSTEINRICHTUNG  •  EINMALIGE ANMELDUNG",
            bg="#130826", fg=CYAN, font=("Segoe UI", 8, "bold")
        ).pack(pady=(2, 12))

        tk.Label(
            body,
            text="Gib einmalig deinen exakten Minecraft-Namen an (Gross-/Kleinschreibung beachten),\ndamit dein echter 3D-Skin und alle Client-Daten direkt geladen werden koennen:",
            bg="#130826", fg=MUTED, font=("Segoe UI", 9), justify="center"
        ).pack(pady=(0, 14))

        # Eingabefeld mit Neon-Rahmen
        entry_wrap = tk.Frame(body, bg=ACCENT, padx=2, pady=2)
        entry_wrap.pack(fill="x", pady=(0, 6))
        self.name_var = tk.StringVar(value=self.app.player_name_var.get().strip())
        if self.name_var.get() == "Steve":
            self.name_var.set("")
        self.entry = tk.Entry(
            entry_wrap, textvariable=self.name_var,
            bg="#0b0418", fg="#ffffff", insertbackground=CYAN,
            relief="flat", font=("Segoe UI", 13, "bold"), justify="center"
        )
        self.entry.pack(fill="x", ipady=9)
        self.entry.focus_set()
        self.entry.bind("<Return>", lambda _e: self._submit())

        tk.Label(
            body, textvariable=self.err_var,
            bg="#130826", fg=RED, font=("Segoe UI", 8, "bold")
        ).pack(pady=(2, 10))

        btn = tk.Button(
            body,
            text="▶  BESTAETIGEN & 30s STARTANIMATION LADEN",
            command=self._submit,
            bg=GREEN, fg="#06190f", activebackground="#59ffb0", activeforeground="#06190f",
            font=("Segoe UI", 11, "bold"), relief="flat", cursor="hand2", pady=12
        )
        btn.pack(fill="x")

        tk.Label(
            body,
            text="Tipp: Du kannst deinen Namen & die 30s Startanimation spaeter jederzeit in den Einstellungen aendern.",
            bg="#130826", fg="#7e6aa6", font=("Segoe UI", 8)
        ).pack(pady=(12, 0))

        self._tick_bg()

    def _tick_bg(self):
        if not self.active or self.bg_canvas is None:
            return
        try:
            c = self.bg_canvas
            w = max(600, c.winfo_width())
            h = max(400, c.winfo_height())
            cx, cy = w // 2, h // 2
            self.phase = (self.phase + 0.05) % (math.pi * 200.0)
            c.delete("all")

            pulse = 0.5 + 0.5 * math.sin(self.phase)
            c.create_oval(cx - 420, cy - 260, cx + 420, cy + 260, fill=hex_lerp("#110524", "#1f0a42", pulse), outline="")
            c.create_oval(cx - 290, cy - 200, cx + 290, cy + 200, fill=hex_lerp("#1a0836", "#2f0e63", pulse), outline="")

            for st in self.stars:
                st["y"] -= st["vy"] * 0.04
                if st["y"] < -8:
                    st["y"] = float(h + 8)
                    st["x"] = random.uniform(12, w - 12)
                s = st["s"]
                c.create_rectangle(st["x"] - s, st["y"] - s, st["x"] + s, st["y"] + s, fill=st["col"], outline="")
        except Exception:
            pass
        if self.active:
            self.root.after(40, self._tick_bg)

    def _submit(self):
        name = self.name_var.get().strip()
        if len(name) < 3 or len(name) > 16 or not all(ch.isalnum() or ch == "_" for ch in name):
            self.err_var.set("Bitte gib einen gueltigen Minecraft-Namen ein (3–16 Zeichen: Buchstaben, Zahlen, _).")
            return
        self.close()
        self.on_confirmed(name)

    def close(self):
        self.active = False
        if self.overlay_frame is not None:
            try:
                self.overlay_frame.destroy()
            except Exception:
                pass
            self.overlay_frame = None
            self.bg_canvas = None


# ==============================================================================
# 30-SEKUNDEN EPIC CINEMATIC STARTANIMATION (6 AKTE INKL. 3D BOSS-PVP-KAMPF!)
# ==============================================================================
class CinematicIntroOverlay:
    """
    30.0-Sekunden Epic Startanimation fuer Pix Client v1:
      Akt 1 (0.0s - 3.5s)  : Hyperspace Warp, 3D Synthwave-Gitter, Cyber-Hexagone & Plasma-Reaktor-Aufladung
      Akt 2 (3.5s - 7.5s)  : Supernova-Impact + Camera-Shake + echtes Neon-Logo Pop-In + Dual-Laser-Scan + PIX CLIENT v1
      Akt 3 (7.5s - 13.5s) : Live 3D-Skin Holo-Teleport & 3-Posen-Show (Laufen -> Kampf -> 360° Stehend) + Feature-Karten
      Akt 4 (13.5s - 17.5s): 6-Versionen-Matrix (v1.8 bis v2.2 26.3) + 18-Balken Neon-Equalizer + 3D-Held
      Akt 5 (17.5s - 27.5s): 3D PVP BOSS-KAMPF! Dein Skin kaempft gegen SHADOW_BOSS (Combos, Crits, Hit-Flash, K.O. & SIEG!)
      Akt 6 (27.5s - 30.0s): Hyper-Ignition "WILLKOMMEN, <Name>!" + Cyber-Shutter-Reveal direkt in den Launcher
    """
    DURATION_30S = 30.0
    DURATION_6S = 6.0

    def __init__(self, app):
        self.app = app
        self.root = app.root
        self.active = False
        self.mode = "30s"
        self.duration = self.DURATION_30S
        self.start_t = 0.0
        self.overlay_frame = None
        self.canvas = None
        self.stars = []
        self.orbs = []
        self.death_sparks = []
        self.confetti = []
        self.logo_frames = []
        self.skin_photo_ref = None
        self.enemy_photo_ref = None
        self.enemy_renderer = MinecraftSkin3DRenderer(make_enemy_crimson_skin(), sword_theme="enemy") if HAS_PIL else None
        self._prepare_logo_zoom_frames()

    def _prepare_logo_zoom_frames(self):
        if not HAS_PIL:
            return
        p = resource_path("assets/intro_art.png")
        if not p.exists():
            return
        try:
            base = Image.open(p).convert("RGBA")
            self.logo_frames = []
            for i in range(14):
                sc = 0.24 + (i / 13.0) * 0.76
                sz = max(32, int(236 * sc))
                im = base.resize((sz, sz), Image.Resampling.LANCZOS)
                self.logo_frames.append(ImageTk.PhotoImage(im))
        except Exception:
            self.logo_frames = []

    def start(self, mode: str = "30s"):
        if self.active:
            return
        self.mode = "6s" if mode == "6s" else "30s"
        self.duration = self.DURATION_6S if self.mode == "6s" else self.DURATION_30S
        self.active = True
        self.start_t = time.perf_counter()

        self.stars = []
        for _ in range(72):
            ang = random.uniform(0.0, math.pi * 2.0)
            self.stars.append({
                "ang": ang,
                "dist": random.uniform(0.03, 1.0),
                "speed": random.uniform(0.45, 1.45),
                "col": random.choice(["#ffffff", MAGENTA, CYAN, ACCENT, "#d8a8ff"]),
                "w": random.choice([1, 2]),
            })

        self.orbs = []
        for i in range(16):
            self.orbs.append({
                "ang": (i / 16.0) * math.pi * 2.0,
                "col": CYAN if i % 2 == 0 else MAGENTA,
                "size": random.choice([5, 7, 9]),
            })

        # Vorgenerierte K.O.-Explosion & XP-Orbs fuer Akt 5 (deterministisch reproduzierbar)
        self.death_sparks = []
        for i in range(38):
            ang = (i / 38.0) * math.pi * 2.0 + random.uniform(-0.15, 0.15)
            spd = random.uniform(80.0, 290.0)
            is_xp = (i % 4 == 0)
            self.death_sparks.append({
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd - random.uniform(25.0, 95.0),
                "size": random.choice([4, 6, 8]) if not is_xp else 5,
                "col": GREEN if is_xp else random.choice([RED, "#ff8899", MAGENTA, "#ffffff", GOLD]),
                "is_xp": is_xp,
            })

        self.confetti = []
        for _ in range(44):
            self.confetti.append({
                "x_frac": random.uniform(0.08, 0.92),
                "y0": random.uniform(-160.0, 60.0),
                "vy": random.uniform(90.0, 210.0),
                "sway": random.uniform(18.0, 52.0),
                "phase": random.uniform(0.0, math.pi * 2.0),
                "size": random.choice([4, 5, 7]),
                "col": random.choice([GOLD, GREEN, CYAN, MAGENTA, "#ffffff"]),
            })

        # Sicherer Frame-Container (vermeidet Tkinter Canvas.lift() Bug!)
        self.overlay_frame = tk.Frame(self.root, bg="#060210")
        self.overlay_frame.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.overlay_frame.lift()

        self.canvas = tk.Canvas(self.overlay_frame, bg="#060210", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Double-Button-1>", self._on_skip_event)
        self.root.bind("<Escape>", self._on_skip_event)
        try:
            self.root.update_idletasks()
        except Exception:
            pass
        self._tick()

    def _on_skip_event(self, _e):
        min_wait = 0.8 if self.mode == "6s" else 1.5
        if self.active and (time.perf_counter() - self.start_t) >= min_wait:
            self.finish()

    def finish(self):
        if not self.active:
            return
        self.active = False
        try:
            self.root.unbind("<Escape>")
        except Exception:
            pass
        if self.canvas is not None:
            try:
                self.canvas.destroy()
            except Exception:
                pass
            self.canvas = None
        if self.overlay_frame is not None:
            try:
                self.overlay_frame.destroy()
            except Exception:
                pass
            self.overlay_frame = None
        self.app.on_intro_finished()

    def _tick(self):
        if not self.active or self.canvas is None:
            return
        elapsed = time.perf_counter() - self.start_t
        if elapsed >= self.duration:
            self.finish()
            return

        try:
            self._render(elapsed)
        except Exception:
            self.finish()
            return

        if self.active and self.canvas is not None:
            self.root.after(28, self._tick)

    def _draw_synthwave_backdrop(self, c, w: int, h: int, cx: int, cy: int, t: float, warp_mul: float, battle_tint: bool = False):
        horizon_y = int(h * 0.68)
        pulse = 0.5 + 0.5 * math.sin(t * 3.4)

        if battle_tint:
            glow_out = hex_lerp("#1b061e", "#360a2e", pulse)
            glow_in = hex_lerp("#2b0926", "#4d1038", pulse)
            line_col = hex_lerp(MAGENTA, RED, 0.45)
        else:
            glow_out = hex_lerp("#120526", "#250b4f", pulse)
            glow_in = hex_lerp("#1d083d", "#3d107d", pulse)
            line_col = ACCENT

        c.create_oval(cx - 480, horizon_y - 180, cx + 480, horizon_y + 200, fill=glow_out, outline="")
        c.create_oval(cx - 300, horizon_y - 125, cx + 300, horizon_y + 135, fill=glow_in, outline="")

        c.create_line(0, horizon_y, w, horizon_y, fill=line_col, width=2)
        for i in range(-12, 13):
            bx = cx + i * int(w * 0.11)
            tx = cx + i * 24
            c.create_line(tx, horizon_y, bx, h, fill="#38134f" if battle_tint else "#321261", width=1)
        scroll = (t * (1.2 if t < 3.5 else 0.75)) % 1.0
        for row in range(1, 11):
            depth = ((row - scroll) / 10.0) ** 1.85
            gy = int(horizon_y + depth * (h - horizon_y))
            if horizon_y < gy < h:
                c.create_line(0, gy, w, gy, fill=hex_lerp("#220b42", "#9e2e70" if battle_tint else "#7932d6", depth), width=1)

        for st in self.stars:
            st["dist"] += st["speed"] * warp_mul * 0.024
            if st["dist"] > 1.28:
                st["dist"] = 0.025
                st["ang"] = random.uniform(0.0, math.pi * 2.0)
            d1 = st["dist"]
            d0 = max(0.01, d1 - (0.12 if warp_mul > 1.2 else 0.028))
            rad_max = max(w, h) * 0.66
            x0 = cx + math.cos(st["ang"]) * d0 * rad_max
            y0 = (cy - 30) + math.sin(st["ang"]) * d0 * rad_max * 0.70
            x1 = cx + math.cos(st["ang"]) * d1 * rad_max
            y1 = (cy - 30) + math.sin(st["ang"]) * d1 * rad_max * 0.70
            c.create_line(x0, y0, x1, y1, fill=st["col"], width=st["w"])

    def _draw_wire_hexagon(self, c, cx: int, cy: int, radius: float, rot_rad: float, color: str, width: int = 2):
        pts = []
        for i in range(6):
            a = rot_rad + i * (math.pi / 3.0)
            pts.extend([cx + math.cos(a) * radius, cy + math.sin(a) * radius])
        c.create_polygon(pts, fill="", outline=color, width=width)

    def _draw_hp_bar(self, c, x1: int, y1: int, bar_w: int, name: str, hp: float, max_hp: float, bar_col: str, align_right: bool = False):
        bar_h = 18
        ratio = max(0.0, min(1.0, hp / max(1.0, max_hp)))
        c.create_rectangle(x1, y1, x1 + bar_w, y1 + bar_h, fill="#120722", outline=bar_col, width=2)
        fw = int((bar_w - 4) * ratio)
        if fw > 1:
            if align_right:
                c.create_rectangle(x1 + bar_w - 2 - fw, y1 + 2, x1 + bar_w - 2, y1 + bar_h - 2, fill=bar_col, outline="")
            else:
                c.create_rectangle(x1 + 2, y1 + 2, x1 + 2 + fw, y1 + bar_h - 2, fill=bar_col, outline="")
        hp_txt = f"{int(round(hp))}/{int(max_hp)} ❤"
        if align_right:
            c.create_text(x1 + bar_w, y1 - 12, text=name, fill="#ffffff", font=("Segoe UI", 11, "bold"), anchor="e")
            c.create_text(x1, y1 - 12, text=hp_txt, fill=bar_col, font=("Segoe UI", 10, "bold"), anchor="w")
        else:
            c.create_text(x1, y1 - 12, text=name, fill="#ffffff", font=("Segoe UI", 11, "bold"), anchor="w")
            c.create_text(x1 + bar_w, y1 - 12, text=hp_txt, fill=bar_col, font=("Segoe UI", 10, "bold"), anchor="e")

    def _draw_progress_hud(self, c, w: int, h: int, cx: int, t: float, status_text: str = ""):
        target_dur = 5.20 if self.mode == "6s" else 28.0
        prog = min(1.0, t / target_dur)
        bar_w = min(660, w - 120)
        bx1 = cx - bar_w // 2
        by1 = h - 54
        bx2 = cx + bar_w // 2
        by2 = h - 42

        c.create_rectangle(bx1, by1, bx2, by2, fill="#140826", outline="#5a26a3", width=1)
        fill_w = int((bar_w - 4) * prog)
        if fill_w > 2:
            c.create_rectangle(bx1 + 2, by1 + 2, bx1 + 2 + fill_w, by2 - 2, fill=hex_lerp(ACCENT, GREEN, prog), outline="")
            c.create_oval(bx1 + fill_w - 4, by1 - 2, bx1 + fill_w + 8, by2 + 2, fill="#ffffff", outline=CYAN, width=1)

        # Clean: NUR die Prozentzahl ueber dem Ladebalken (kein Akt-Text, keine Sekunden!)
        pct = int(prog * 100)
        c.create_text(cx, by1 - 14, text=f"{pct}%", fill=GREEN if pct >= 95 else "#eef4ff", font=("Segoe UI", 11, "bold"))

        min_skip = 0.8 if self.mode == "6s" else 1.5
        if t >= min_skip:
            c.create_text(w - 18, h - 16, text="ESC oder Doppelklick zum Ueberspringen", fill="#735c9e", font=("Segoe UI", 8), anchor="e")
        c.create_text(18, h - 16, text=f"PIX CLIENT {APP_VERSION.upper()}  •  THE NEXT GENERATION", fill="#5f4787", font=("Segoe UI", 8, "bold"), anchor="w")

    def _render_6s_intro(self, c, w: int, h: int, cx: int, cy: int, t: float, pname: str):
        """Schnelles 6-Sekunden Cyber-Intro ab dem 2. Start (mit sauberer Prozentanzeige)."""
        if t >= 5.25:
            open_p = ease_in_out_cubic((t - 5.25) / 0.75)
            if open_p >= 0.94:
                self.finish()
                return
            shutter_h = int((h * 0.52) * (1.0 - open_p))
            c.configure(bg=hex_lerp("#070312", "#170930", open_p))
            r_glow = int(65 + open_p * max(w, h) * 0.72)
            c.create_oval(cx - r_glow, cy - r_glow // 2, cx + r_glow, cy + r_glow // 2, outline=hex_lerp(MAGENTA, CYAN, open_p), width=4)
            c.create_oval(cx - int(r_glow * 0.6), cy - int(r_glow * 0.3), cx + int(r_glow * 0.6), cy + int(r_glow * 0.3), outline="#ffffff", width=2)
            c.create_rectangle(0, 0, w, shutter_h, fill="#080314", outline="")
            c.create_line(0, shutter_h, w, shutter_h, fill=MAGENTA, width=3)
            c.create_rectangle(0, h - shutter_h, w, h, fill="#080314", outline="")
            c.create_line(0, h - shutter_h, w, h - shutter_h, fill=CYAN, width=3)
            c.create_text(cx, cy, text=f"WILLKOMMEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 26, "bold"))
            return

        c.configure(bg="#060210")
        self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=1.8 if t < 1.4 else 0.48)

        if t < 1.4:
            p1 = t / 1.4
            core_r = int(14 + p1 * 58 + math.sin(t * 22.0) * 5)
            c.create_oval(cx - core_r * 2, cy - core_r * 2, cx + core_r * 2, cy + core_r * 2, outline=ACCENT, width=2)
            c.create_oval(cx - core_r, cy - core_r, cx + core_r, cy + core_r, fill=hex_lerp("#3d1280", MAGENTA, p1), outline="#ffffff", width=2)
            orbit_r = (1.0 - ease_in_out_cubic(p1)) * 310.0 + 20.0
            for orb in self.orbs:
                ang = orb["ang"] + t * (3.2 + p1 * 4.0)
                ox = cx + math.cos(ang) * orbit_r
                oy = cy + math.sin(ang) * orbit_r * 0.65
                s = orb["size"]
                c.create_line(cx, cy, ox, oy, fill="#4c1b8f", width=1)
                c.create_rectangle(ox - s, oy - s, ox + s, oy + s, fill=orb["col"], outline="#ffffff", width=1)
            c.create_text(cx, cy + 165, text=f"STARTE PIX CLIENT {APP_VERSION.upper()}...", fill=CYAN, font=("Segoe UI", 12, "bold"))
        else:
            since_hit = t - 1.4
            if since_hit < 0.7:
                fp = since_hit / 0.7
                fr = int(40 + fp * max(w, h) * 0.72)
                c.create_oval(cx - fr, cy - fr, cx + fr, cy + fr, outline=hex_lerp("#ffffff", MAGENTA, fp), width=max(1, int(8 * (1.0 - fp))))
                fr2 = int(20 + fp * max(w, h) * 0.52)
                c.create_oval(cx - fr2, cy - fr2, cx + fr2, cy + fr2, outline=hex_lerp(CYAN, "#220a44", fp), width=max(1, int(5 * (1.0 - fp))))

            split_p = ease_in_out_cubic((t - 3.15) / 0.75) if t >= 3.15 else 0.0
            logo_cx = int(cx - split_p * 195)
            logo_cy = int(cy - 68)

            for r_rad, spd, col in ((146, 1.8, MAGENTA), (164, -1.3, CYAN)):
                ang_deg = (t * spd * 60.0) % 360.0
                c.create_arc(logo_cx - r_rad, logo_cy - r_rad, logo_cx + r_rad, logo_cy + r_rad, start=ang_deg, extent=110, style="arc", outline=col, width=3)
                c.create_arc(logo_cx - r_rad, logo_cy - r_rad, logo_cx + r_rad, logo_cy + r_rad, start=ang_deg + 180, extent=90, style="arc", outline=ACCENT, width=2)

            if self.logo_frames:
                pop_p = min(1.0, since_hit / 0.45)
                idx = min(len(self.logo_frames) - 1, int(pop_p * (len(self.logo_frames) - 1)))
                c.create_image(logo_cx, logo_cy, image=self.logo_frames[idx])

            if 0.4 <= since_hit <= 1.35:
                sp = (since_hit - 0.4) / 0.95
                ly = int((logo_cy - 118) + sp * 236)
                c.create_line(logo_cx - 122, ly, logo_cx + 122, ly, fill=CYAN, width=3)
                c.create_line(logo_cx - 118, ly, logo_cx + 118, ly, fill="#ffffff", width=1)

            title_y = logo_cy + 148
            c.create_text(logo_cx + 2, title_y + 2, text=f"PIX CLIENT {APP_VERSION}", fill="#541299", font=("Segoe UI", 34, "bold"))
            c.create_text(logo_cx, title_y, text=f"PIX CLIENT {APP_VERSION}", fill="#ffffff", font=("Segoe UI", 34, "bold"))
            if since_hit >= 0.35:
                c.create_text(logo_cx, title_y + 34, text=f"THE NEXT GENERATION  •  v1.8 – v2.2", fill=CYAN, font=("Segoe UI", 11, "bold"))

            if split_p > 0.08:
                skin_cx = int(cx + 225)
                skin_cy = int(cy - 30)
                prx = int(95 * split_p)
                pry = int(22 * split_p)
                c.create_oval(skin_cx - prx, skin_cy + 110 - pry, skin_cx + prx, skin_cy + 110 + pry, outline=CYAN, width=2)
                c.create_oval(skin_cx - int(prx * 0.65), skin_cy + 110 - int(pry * 0.65), skin_cx + int(prx * 0.65), skin_cy + 110 + int(pry * 0.65), fill="#170933", outline=MAGENTA, width=2)

                if HAS_PIL and self.app.renderer_3d is not None:
                    spin_yaw = -160.0 + split_p * 135.0 + (t - 3.15) * 45.0
                    fr = self.app.renderer_3d.render_frame(
                        pose="lunging",
                        t=t * 5.2,
                        width=250,
                        height=260,
                        cam_yaw_deg=spin_yaw,
                        cam_pitch_deg=11.0,
                    )
                    self.skin_photo_ref = ImageTk.PhotoImage(fr)
                    c.create_image(skin_cx, skin_cy, image=self.skin_photo_ref)

                nw = max(100, min(230, len(pname) * 9 + 30))
                c.create_rectangle(skin_cx - nw // 2, skin_cy - 146, skin_cx + nw // 2, skin_cy - 122, fill="#15082b", outline=MAGENTA, width=1)
                c.create_text(skin_cx, skin_cy - 134, text=pname, fill="#ffffff", font=("Segoe UI", 10, "bold"))

                checks = [
                    (3.40, "✔  TRUE 3D SKIN ENGINE", GREEN),
                    (3.90, "✔  FABRIC LOADER & API", CYAN),
                    (4.40, "✔  ANTI-TIMER-KICK & PROFI PVP", MAGENTA),
                ]
                by = title_y + 68
                for threshold, label, col in checks:
                    if t >= threshold:
                        c.create_rectangle(logo_cx - 155, by - 12, logo_cx + 155, by + 12, fill="#160a2c", outline=col, width=1)
                        c.create_text(logo_cx, by, text=label, fill=col, font=("Segoe UI", 9, "bold"))
                    by += 30

        self._draw_progress_hud(c, w, h, cx, t)

    def _render_battle_act(self, c, w: int, h: int, cx: int, cy: int, t: float, s5: float, pname: str):
        """
        Akt 5 (10.0 Sekunden: t = 17.5s -> 27.5s):
        Dein echter 3D-Skin kaempft in einer Neon-Arena gegen SHADOW_BOSS und gewinnt!
        """
        victory_phase = s5 >= 7.2
        self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=0.55 if not victory_phase else 0.8, battle_tint=(not victory_phase))

        # Camera-Shake bei Treffern!
        shake_x = 0
        shake_y = 0
        for hit_t, mag in ((1.65, 11), (2.45, 9), (3.45, 8), (4.65, 13), (5.55, 16)):
            dt_h = s5 - hit_t
            if 0.0 <= dt_h < 0.35:
                decay = 1.0 - (dt_h / 0.35)
                shake_x += int(math.sin(dt_h * 75.0) * mag * decay)
                shake_y += int(math.cos(dt_h * 62.0) * (mag * 0.6) * decay)

        arena_y = cy + 124 + shake_y
        # Leuchtender Kampf-Ring am Boden
        ring_col = GREEN if victory_phase else (GOLD if s5 >= 5.5 else MAGENTA)
        c.create_oval(cx - 340 + shake_x, arena_y - 46, cx + 340 + shake_x, arena_y + 46, fill="#110524", outline=ring_col, width=3)
        c.create_oval(cx - 250 + shake_x, arena_y - 30, cx + 250 + shake_x, arena_y + 30, outline=CYAN if victory_phase else RED, width=2)

        # HP-Verlauf (glatt interpoliert an den Treffer-Zeitpunkten)
        hero_hp = 20.0
        if s5 >= 3.45:
            hero_hp = 17.0
        if s5 >= 7.2:
            hero_hp = 20.0  # Auto-Heal / Sieg-Regeneration!

        enemy_hp = 20.0
        if s5 >= 5.55:
            enemy_hp = 0.0
        elif s5 >= 4.65:
            enemy_hp = 6.0
        elif s5 >= 2.45:
            enemy_hp = 12.0
        elif s5 >= 1.65:
            enemy_hp = 16.0

        # Oben: Kampf-HUD (2 HP-Balken + VS-Emblem)
        hud_y = 58
        bar_w = min(310, int(w * 0.28))
        self._draw_hp_bar(c, cx - bar_w - 64, hud_y, bar_w, f"★ {pname}", hero_hp, 20.0, GREEN if hero_hp > 10 else GOLD, align_right=False)
        self._draw_hp_bar(c, cx + 64, hud_y, bar_w, "SHADOW_BOSS", enemy_hp, 20.0, RED, align_right=True)

        # Mittiges VS / SIEG Badge
        badge_bg = "#133022" if victory_phase else "#2c0b24"
        badge_ol = GREEN if victory_phase else GOLD
        c.create_oval(cx - 32, hud_y - 18, cx + 32, hud_y + 32, fill=badge_bg, outline=badge_ol, width=2)
        c.create_text(cx, hud_y + 7, text="WIN!" if victory_phase else "VS", fill=GREEN if victory_phase else GOLD, font=("Segoe UI", 14, "bold"))

        # Berechne Positionen, Posen, Hit-Flash & Sprung fuer Hero & Enemy
        hero_x = float(cx - 145)
        hero_y = float(cy - 10)
        hero_pose = "lunging"
        hero_yaw = 58.0
        hero_flash = False

        enemy_x = float(cx + 145)
        enemy_y = float(cy - 10)
        enemy_pose = "lunging"
        enemy_yaw = -58.0
        enemy_flash = False
        enemy_tilt = 0.0
        enemy_visible = True

        banner_text = ""
        banner_col = CYAN
        popups = []

        if s5 < 1.4:
            # Intro-Anlauf aufeinander zu
            p = ease_in_out_cubic(s5 / 1.4)
            hero_x = (cx - 410) + p * 265
            enemy_x = (cx + 410) - p * 265
            hero_pose = "marching"
            enemy_pose = "marching"
            banner_text = "⚠  GEGNER ENTDECKT — PROFI SELF-FIGHTING AKTIVIERT!"
            banner_col = RED
        elif s5 < 3.0:
            # Hero landet erste 2 Schwert-Treffer!
            dash = math.sin(min(1.0, (s5 - 1.4) / 0.5) * math.pi) * 48.0
            hero_x = (cx - 140) + dash
            hero_pose = "lunging"
            if 1.65 <= s5 < 2.05:
                enemy_flash = True
                enemy_pose = "hurt"
                enemy_x = (cx + 140) + ((s5 - 1.65) / 0.4) * 55
                popups.append((enemy_x, enemy_y - 110 - (s5 - 1.65) * 90, "-4.0 HIT!", CYAN))
            elif 2.45 <= s5 < 2.85:
                enemy_flash = True
                enemy_pose = "hurt"
                enemy_x = (cx + 150) + ((s5 - 2.45) / 0.4) * 60
                popups.append((enemy_x, enemy_y - 110 - (s5 - 2.45) * 90, "-4.0 COMBO!", MAGENTA))
            else:
                enemy_x = cx + 145
                enemy_pose = "lunging"
            banner_text = "⚡  PROFI COMBO-LOCK  •  W-TAP SPRINT-RESET"
            banner_col = CYAN
        elif s5 < 4.2:
            # Gegner-Konter (kurzer Treffer auf Hero), dann sofort Konter-Vorbereitung!
            p_c = (s5 - 3.0) / 1.2
            enemy_x = (cx + 145) - math.sin(min(1.0, p_c * 1.6) * math.pi) * 55
            enemy_pose = "lunging"
            if 3.45 <= s5 < 3.80:
                hero_flash = True
                hero_pose = "hurt"
                hero_x = (cx - 145) - ((s5 - 3.45) / 0.35) * 38
                popups.append((hero_x, hero_y - 110 - (s5 - 3.45) * 80, "-3.0", RED))
            else:
                hero_x = cx - 145
                hero_pose = "lunging"
            banner_text = "🛡  COUNTER-STRAFE & CRIT-CHAIN VORBEREITET!"
            banner_col = GOLD
        elif s5 < 6.0:
            # EPIK CRIT-SPRUNG & FINISHER K.O.!
            sub = s5 - 4.2
            # Hero macht 2 hohe Crit-Spruenge Richtung Gegner
            jump1 = math.sin(min(1.0, sub / 0.85) * math.pi) * 74.0 if sub < 0.85 else 0.0
            jump2 = math.sin(min(1.0, max(0.0, sub - 0.85) / 0.85) * math.pi) * 92.0 if sub >= 0.85 else 0.0
            hero_y = (cy - 10) - max(jump1, jump2)
            hero_x = (cx - 145) + min(1.0, sub / 1.4) * 90
            hero_pose = "lunging"

            if 4.65 <= s5 < 5.15:
                enemy_flash = True
                enemy_pose = "hurt"
                enemy_x = (cx + 145) + ((s5 - 4.65) / 0.5) * 65
                popups.append((enemy_x, enemy_y - 115 - (s5 - 4.65) * 100, "-6.0 CRIT!!", GOLD))
            elif s5 >= 5.55:
                enemy_flash = True
                enemy_pose = "hurt"
                enemy_x = (cx + 165) + ((s5 - 5.55) / 0.45) * 85
                enemy_y = (cy - 10) - math.sin(min(1.0, (s5 - 5.55) / 0.45) * math.pi) * 40
                popups.append((enemy_x, enemy_y - 125 - (s5 - 5.55) * 110, "★ -6.0 K.O.!! ★", GREEN))
            else:
                enemy_x = cx + 150
                enemy_pose = "hurt" if s5 >= 4.65 else "lunging"

            # Elektrische Crit-Slash-Boegen beim Finisher!
            if 4.60 <= s5 <= 5.95:
                sl = ((s5 * 290.0) % 130.0) - 55.0
                c.create_arc(enemy_x - 120, enemy_y - 110, enemy_x + 120, enemy_y + 110, start=sl, extent=68, style="arc", outline=GOLD, width=5)
                c.create_arc(enemy_x - 100, enemy_y - 95, enemy_x + 100, enemy_y + 95, start=sl + 18, extent=55, style="arc", outline=CYAN, width=3)
            banner_text = "💥  PROFI FALL-CRIT FINISHER!"
            banner_col = GOLD
        elif s5 < 7.2:
            # Minecraft Death-Tilt + Explosion in rote/violette Pixel & gruene XP-Orbs!
            dp = (s5 - 6.0) / 1.2
            hero_x = (cx - 55) + dp * 55  # Hero gleitet langsam in die Mitte
            hero_pose = "victory"
            hero_yaw = 58.0 - dp * 78.0
            if dp < 0.62:
                enemy_x = cx + 235
                enemy_pose = "hurt"
                enemy_flash = True
                enemy_tilt = -(dp / 0.62) * 88.0
            else:
                enemy_visible = False

            # Explosions-Funken & fliegende XP-Orbs ab dp >= 0.35
            if dp >= 0.25:
                ep = (dp - 0.25) / 0.75
                ex0, ey0 = cx + 235, cy + 10
                for spk in self.death_sparks:
                    if spk["is_xp"]:
                        # Gruene XP-Orbs fliegen direkt zum Hero!
                        px = ex0 + (hero_x - ex0) * ease_in_out_cubic(ep) + spk["vx"] * 0.18 * math.sin(ep * math.pi)
                        py = ey0 + (hero_y - ey0) * ease_in_out_cubic(ep) + spk["vy"] * 0.18 * math.sin(ep * math.pi)
                        s = spk["size"]
                        c.create_oval(px - s, py - s, px + s, py + s, fill=GREEN, outline="#ffffff", width=1)
                    else:
                        px = ex0 + spk["vx"] * ep
                        py = ey0 + spk["vy"] * ep + 190.0 * (ep * ep)
                        s = max(2, int(spk["size"] * (1.0 - ep * 0.6)))
                        c.create_rectangle(px - s, py - s, px + s, py + s, fill=spk["col"], outline="")
            banner_text = "☠  SHADOW_BOSS BESIEGT!"
            banner_col = GREEN
        else:
            # 7.2s -> 10.0s: TRIUMPHALER SIEG! Hero im Zentrum in Victory-Pose + Konfetti + Gold-Portal!
            vp = s5 - 7.2
            enemy_visible = False
            hero_x = float(cx)
            hero_y = float(cy - 8)
            hero_pose = "victory"
            hero_yaw = -20.0 + math.sin(vp * 2.2) * 35.0

            # Strahlende Sieges-Ringe hinter dem Hero
            for rr, col in ((135, GOLD), (162, GREEN), (190, CYAN)):
                ang = (t * 85.0) % 360.0
                c.create_arc(cx - rr, cy - rr, cx + rr, cy + rr, start=ang, extent=110, style="arc", outline=col, width=3)
                c.create_arc(cx - rr, cy - rr, cx + rr, cy + rr, start=ang + 180, extent=90, style="arc", outline=MAGENTA, width=2)

            # Fallendes Neon-Konfetti
            for cf in self.confetti:
                cy_cf = (cf["y0"] + vp * cf["vy"]) % (h + 40) - 20
                cx_cf = cf["x_frac"] * w + math.sin(vp * 3.5 + cf["phase"]) * cf["sway"]
                sz = cf["size"]
                c.create_rectangle(cx_cf - sz, cy_cf - sz // 2, cx_cf + sz, cy_cf + sz // 2, fill=cf["col"], outline="")

            banner_text = f"★  SIEG!  {pname.upper()} GEWINNT DAS DUELL!  ★"
            banner_col = GREEN

        # Schatten unter den beiden Figuren
        c.create_oval(hero_x - 42 + shake_x, arena_y - 10, hero_x + 42 + shake_x, arena_y + 10, fill="#06020e", outline="")
        if enemy_visible:
            c.create_oval(enemy_x - 42 + shake_x, arena_y - 10, enemy_x + 42 + shake_x, arena_y + 10, fill="#06020e", outline="")

        # Echte 3D-Renders beider Kaempfer!
        if HAS_PIL and self.app.renderer_3d is not None:
            h_img = self.app.renderer_3d.render_frame(
                pose=hero_pose,
                t=t * (6.2 if hero_pose == "lunging" else 4.2),
                width=235,
                height=245,
                cam_yaw_deg=hero_yaw,
                cam_pitch_deg=10.0,
                red_flash=hero_flash,
            )
            self.skin_photo_ref = ImageTk.PhotoImage(h_img)
            c.create_image(int(hero_x) + shake_x, int(hero_y) + shake_y, image=self.skin_photo_ref)

        if enemy_visible and HAS_PIL and self.enemy_renderer is not None:
            e_img = self.enemy_renderer.render_frame(
                pose=enemy_pose,
                t=t * 5.4 + 1.2,
                width=235,
                height=245,
                cam_yaw_deg=enemy_yaw,
                cam_pitch_deg=10.0,
                red_flash=enemy_flash,
                fall_tilt_deg=enemy_tilt,
            )
            self.enemy_photo_ref = ImageTk.PhotoImage(e_img)
            c.create_image(int(enemy_x) + shake_x, int(enemy_y) + shake_y, image=self.enemy_photo_ref)

        # Schwebende Schadens-Popups (-4.0 HIT!, -6.0 CRIT!!, K.O.!!)
        for px, py, ptxt, pcol in popups:
            c.create_text(int(px) + 2, int(py) + 2, text=ptxt, fill="#1a0414", font=("Segoe UI", 16, "bold"))
            c.create_text(int(px), int(py), text=ptxt, fill=pcol, font=("Segoe UI", 16, "bold"))

        # Grosses Kampf-/Sieges-Banner unten ueber der Progress-Leiste
        if banner_text:
            by = arena_y + 62
            bw = min(680, w - 80)
            c.create_rectangle(cx - bw // 2, by - 18, cx + bw // 2, by + 18, fill="#120624", outline=banner_col, width=2)
            c.create_text(cx, by, text=banner_text, fill=banner_col, font=("Segoe UI", 13 if victory_phase else 11, "bold"))

        hud_msg = "AKT 5/5  •  SIEG! DU HAST DEN BOSS BESIEGT!" if victory_phase else "AKT 5/5  •  3D PVP BOSS-KAMPF: DEIN SKIN vs. SHADOW_BOSS"
        self._draw_progress_hud(c, w, h, cx, t, hud_msg)

    def _render(self, t: float):
        c = self.canvas
        w = max(720, c.winfo_width())
        h = max(460, c.winfo_height())
        cx, cy = w // 2, h // 2
        pname = self.app.player_name_var.get().strip() or "Spieler"
        c.delete("all")

        if self.mode == "6s":
            self._render_6s_intro(c, w, h, cx, cy, t, pname)
            return

        # ==============================================================
        # AKT 6 (27.5s -> 30.0s): HYPER-IGNITION & CYBER-SHUTTER REVEAL
        # ==============================================================
        if t >= 27.5:
            sub = t - 27.5
            if sub < 1.3:
                p6 = sub / 1.3
                self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=1.9)
                r1 = int(50 + p6 * max(w, h) * 0.65)
                r2 = int(20 + p6 * max(w, h) * 0.45)
                c.create_oval(cx - r1, cy - r1 // 2, cx + r1, cy + r1 // 2, outline=hex_lerp(MAGENTA, CYAN, p6), width=4)
                c.create_oval(cx - r2, cy - r2 // 2, cx + r2, cy + r2 // 2, outline="#ffffff", width=2)
                c.create_text(cx + 3, cy - 22 + 3, text=f"WILLKOMMEN, {pname.upper()}!", fill="#4c118f", font=("Segoe UI", 30, "bold"))
                c.create_text(cx, cy - 22, text=f"WILLKOMMEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 30, "bold"))
                c.create_text(cx, cy + 28, text=f"PIX CLIENT {APP_VERSION.upper()}  •  CHAMPION BEREIT ZUM SPIELEN", fill=GREEN, font=("Segoe UI", 12, "bold"))
                self._draw_progress_hud(c, w, h, cx, t, "STARTE PIX CLIENT OBERFLAECHE...")
            else:
                open_p = ease_in_out_cubic((sub - 1.3) / 1.2)
                if open_p >= 0.94:
                    self.finish()
                    return
                shutter_h = int((h * 0.52) * (1.0 - open_p))
                c.configure(bg=hex_lerp("#070312", "#170930", open_p))
                rg = int(80 + open_p * max(w, h) * 0.72)
                c.create_oval(cx - rg, cy - rg // 2, cx + rg, cy + rg // 2, outline=hex_lerp(CYAN, GREEN, open_p), width=4)
                c.create_rectangle(0, 0, w, shutter_h, fill="#080314", outline="")
                c.create_line(0, shutter_h, w, shutter_h, fill=MAGENTA, width=3)
                c.create_rectangle(0, h - shutter_h, w, h, fill="#080314", outline="")
                c.create_line(0, h - shutter_h, w, h - shutter_h, fill=CYAN, width=3)
                c.create_text(cx, cy, text=f"WILLKOMMEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 26, "bold"))
            return

        c.configure(bg="#060210")

        # ==============================================================
        # AKT 1 (0.0s -> 3.5s): DEEP SPACE WARP & PLASMA-REAKTOR-AUFLADUNG
        # ==============================================================
        if t < 3.5:
            p1 = t / 3.5
            self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=1.5 + p1 * 1.4)

            hex_r1 = 230.0 - ease_in_out_cubic(p1) * 115.0
            hex_r2 = 175.0 - ease_in_out_cubic(p1) * 85.0
            self._draw_wire_hexagon(c, cx, cy - 20, hex_r1, t * 0.9, ACCENT, width=2)
            self._draw_wire_hexagon(c, cx, cy - 20, hex_r2, -t * 1.3, CYAN, width=2)

            core_r = int(16 + p1 * 64 + math.sin(t * 24.0) * 5)
            c.create_oval(cx - core_r * 2, cy - 20 - core_r * 2, cx + core_r * 2, cy - 20 + core_r * 2, outline=MAGENTA, width=2)
            c.create_oval(cx - core_r, cy - 20 - core_r, cx + core_r, cy - 20 + core_r, fill=hex_lerp("#3d1280", MAGENTA, p1), outline="#ffffff", width=2)

            orbit_r = (1.0 - ease_in_out_cubic(p1)) * 340.0 + 22.0
            for orb in self.orbs:
                ang = orb["ang"] + t * (2.6 + p1 * 4.5)
                ox = cx + math.cos(ang) * orbit_r
                oy = (cy - 20) + math.sin(ang) * orbit_r * 0.62
                s = orb["size"]
                c.create_line(cx, cy - 20, ox, oy, fill="#4e1d91", width=1)
                c.create_rectangle(ox - s, oy - s, ox + s, oy + s, fill=orb["col"], outline="#ffffff", width=1)

            full_msg = f"VERIFIZIERE SPIELER-ACCOUNT: {pname}" if t >= 1.5 else "INITIALISIERE PIX CLIENT CORE..."
            chars = max(1, int(((t % 1.5) / 1.1) * len(full_msg))) if t < 2.8 else len(full_msg)
            c.create_text(cx, cy + 165, text=full_msg[:chars] + ("_" if int(t * 8) % 2 == 0 else ""), fill=CYAN, font=("Segoe UI", 13, "bold"))
            self._draw_progress_hud(c, w, h, cx, t, "AKT 1/5  •  HYPERSPACE REAKTOR-ZUENDUNG...")
            return

        # ==============================================================
        # AKT 2 (3.5s -> 7.5s): SUPERNOVA IMPACT + NEON LOGO + LASER-SCAN
        # ==============================================================
        if t < 7.5:
            s2 = t - 3.5
            self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=0.55)

            shake_x = int(math.sin(s2 * 65.0) * 10 * max(0.0, 1.0 - s2 / 0.45))
            shake_y = int(math.cos(s2 * 52.0) * 7 * max(0.0, 1.0 - s2 / 0.45))
            lcx = cx + shake_x
            lcy = (cy - 68) + shake_y

            if s2 < 1.0:
                fp = s2 / 1.0
                for mult, col, wd in ((0.85, "#ffffff", 8), (0.65, MAGENTA, 6), (0.45, CYAN, 4)):
                    fr = int(30 + fp * max(w, h) * mult)
                    c.create_oval(lcx - fr, lcy - fr, lcx + fr, lcy + fr, outline=hex_lerp(col, "#180633", fp), width=max(1, int(wd * (1.0 - fp))))

            for r_rad, spd, col in ((146, 1.9, MAGENTA), (166, -1.4, CYAN), (186, 0.9, ACCENT)):
                ang_deg = (t * spd * 60.0) % 360.0
                c.create_arc(lcx - r_rad, lcy - r_rad, lcx + r_rad, lcy + r_rad, start=ang_deg, extent=110, style="arc", outline=col, width=3)
                c.create_arc(lcx - r_rad, lcy - r_rad, lcx + r_rad, lcy + r_rad, start=ang_deg + 180, extent=85, style="arc", outline=col, width=2)

            if self.logo_frames:
                pop_p = min(1.0, s2 / 0.55)
                idx = min(len(self.logo_frames) - 1, int(pop_p * (len(self.logo_frames) - 1)))
                c.create_image(lcx, lcy, image=self.logo_frames[idx])

            if 0.7 <= s2 <= 3.3:
                if s2 <= 2.0:
                    sp = (s2 - 0.7) / 1.3
                    lcol = CYAN
                else:
                    sp = 1.0 - ((s2 - 2.0) / 1.3)
                    lcol = MAGENTA
                ly = int((lcy - 118) + sp * 236)
                c.create_line(lcx - 130, ly, lcx + 130, ly, fill=lcol, width=4)
                c.create_line(lcx - 124, ly, lcx + 124, ly, fill="#ffffff", width=1)

            ty = lcy + 154
            c.create_text(lcx + 3, ty + 3, text=f"PIX CLIENT {APP_VERSION}", fill="#4f1296", font=("Segoe UI", 36, "bold"))
            c.create_text(lcx, ty, text=f"PIX CLIENT {APP_VERSION}", fill="#ffffff", font=("Segoe UI", 36, "bold"))
            if s2 >= 0.55:
                c.create_text(lcx, ty + 38, text="THE NEXT GENERATION  •  ALL-IN-ONE MINECRAFT ENGINE", fill=CYAN, font=("Segoe UI", 11, "bold"))
            if s2 >= 1.4:
                c.create_rectangle(lcx - 140, ty + 56, lcx + 140, ty + 82, fill="#15082c", outline=MAGENTA, width=1)
                c.create_text(lcx, ty + 69, text=f"ANGEMELDET ALS: {pname}", fill="#f5e6ff", font=("Segoe UI", 10, "bold"))

            self._draw_progress_hud(c, w, h, cx, t, "AKT 2/5  •  SCANNED PIX CLIENT ENGINE & ARTWORK...")
            return

        # ==============================================================
        # AKT 3 (7.5s -> 13.5s): LIVE 3D SKIN HOLOGRAM SHOWCASE (3 POSEN!)
        # ==============================================================
        if t < 13.5:
            s3 = t - 7.5
            self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=0.38)

            split_p = ease_in_out_cubic(min(1.0, s3 / 0.85))
            left_x = int(cx - split_p * 235)
            right_x = int(cx + 225)
            logo_y = int(cy - 125)

            if self.logo_frames:
                logo_idx = min(len(self.logo_frames) - 1, 8)
                c.create_image(left_x, logo_y, image=self.logo_frames[logo_idx])
            c.create_text(left_x, logo_y + 112, text=f"PIX CLIENT {APP_VERSION}", fill="#ffffff", font=("Segoe UI", 22, "bold"))
            c.create_text(left_x, logo_y + 136, text="NEXT-GEN FEATURE SUITE", fill=CYAN, font=("Segoe UI", 9, "bold"))

            features = [
                (0.7, "✦  PROFI SELF-FIGHTING & 1v1 COMBO-LOCK", MAGENTA),
                (1.5, "✦  SQUAD-HUNT 360° (2–5+ SPIELER)", CYAN),
                (2.3, "✦  ANTI-TIMER-KICK & FPS-BOOST ENGINE", GREEN),
                (3.1, "✦  FABRIC LOADER & API FEST INTEGRIERT", GOLD),
            ]
            fy = logo_y + 168
            for delay, label, col in features:
                if s3 >= delay:
                    slide = ease_in_out_cubic(min(1.0, (s3 - delay) / 0.45))
                    fx = int(left_x - (1.0 - slide) * 140)
                    c.create_rectangle(fx - 195, fy - 14, fx + 195, fy + 14, fill="#160a2e", outline=col, width=1)
                    c.create_rectangle(fx - 195, fy - 14, fx - 189, fy + 14, fill=col, outline="")
                    c.create_text(fx + 4, fy, text=label, fill="#f3e8ff", font=("Segoe UI", 9, "bold"))
                fy += 36

            skin_cy = int(cy - 22)
            ped_y = skin_cy + 126

            if s3 < 1.15:
                bp = s3 / 1.15
                bw = int(80 * (1.0 - abs(bp - 0.5) * 1.4))
                c.create_rectangle(right_x - bw, 0, right_x + bw, ped_y, fill="#220c4a", outline="")
                c.create_line(right_x - bw, 0, right_x - bw, ped_y, fill=CYAN, width=2)
                c.create_line(right_x + bw, 0, right_x + bw, ped_y, fill=MAGENTA, width=2)

            prx = int(112 * split_p)
            pry = int(26 * split_p)
            c.create_oval(right_x - prx, ped_y - pry, right_x + prx, ped_y + pry, outline=CYAN, width=2)
            c.create_oval(right_x - int(prx * 0.68), ped_y - int(pry * 0.68), right_x + int(prx * 0.68), ped_y + int(pry * 0.68), fill="#180936", outline=MAGENTA, width=2)
            for off in (0.0, math.pi):
                a = t * 2.2 + off
                ox = right_x + math.cos(a) * prx
                oy = ped_y + math.sin(a) * pry
                c.create_oval(ox - 5, oy - 5, ox + 5, oy + 5, fill="#ffffff", outline=MAGENTA, width=1)

            if s3 < 2.1:
                cur_pose = "marching"
                pose_badge = "3D SHOWCASE: LAUFEN & MOVEMENT"
                pose_col = CYAN
                spin_yaw = -110.0 + (s3 / 2.1) * 85.0
                pose_speed = 5.6
            elif s3 < 4.2:
                cur_pose = "lunging"
                pose_badge = "3D SHOWCASE: PROFI KAMPF-MODUS"
                pose_col = MAGENTA
                spin_yaw = -32.0 + math.sin((s3 - 2.1) * 1.6) * 26.0
                pose_speed = 6.2
                sl_ang = ((s3 * 220.0) % 120.0) - 40.0
                c.create_arc(right_x - 138, skin_cy - 110, right_x + 138, skin_cy + 110, start=sl_ang, extent=55, style="arc", outline=MAGENTA, width=4)
                c.create_arc(right_x - 122, skin_cy - 96, right_x + 122, skin_cy + 96, start=sl_ang + 15, extent=45, style="arc", outline=CYAN, width=2)
            else:
                cur_pose = "default"
                pose_badge = f"3D SKIN GELADEN: {pname}"
                pose_col = GREEN
                spin_yaw = -20.0 + (s3 - 4.2) * 195.0
                pose_speed = 2.5

            if HAS_PIL and self.app.renderer_3d is not None:
                fr = self.app.renderer_3d.render_frame(
                    pose=cur_pose,
                    t=t * pose_speed,
                    width=280,
                    height=290,
                    cam_yaw_deg=spin_yaw,
                    cam_pitch_deg=10.0,
                )
                self.skin_photo_ref = ImageTk.PhotoImage(fr)
                c.create_image(right_x, skin_cy, image=self.skin_photo_ref)

            nw = max(110, min(250, len(pname) * 9 + 34))
            c.create_rectangle(right_x - nw // 2, skin_cy - 166, right_x + nw // 2, skin_cy - 140, fill="#15082c", outline=MAGENTA, width=2)
            c.create_text(right_x, skin_cy - 153, text=pname, fill="#ffffff", font=("Segoe UI", 11, "bold"))

            c.create_rectangle(right_x - 145, ped_y + 34, right_x + 145, ped_y + 58, fill="#130726", outline=pose_col, width=1)
            c.create_text(right_x, ped_y + 46, text=pose_badge, fill=pose_col, font=("Segoe UI", 9, "bold"))

            self._draw_progress_hud(c, w, h, cx, t, f"AKT 3/5  •  {pose_badge}...")
            return

        # ==============================================================
        # AKT 4 (13.5s -> 17.5s): 6-VERSIONEN-MATRIX + NEON EQUALIZER + 3D HELD
        # ==============================================================
        if t < 17.5:
            s4 = t - 13.5
            self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=0.55)

            left_x = int(cx - 210)
            right_x = int(cx + 235)

            c.create_text(left_x, cy - 205, text="ALL-IN-ONE VERSION MATRIX", fill="#ffffff", font=("Segoe UI", 18, "bold"))
            c.create_text(left_x, cy - 180, text="VON PIXHACK v1.8 BIS PIX CLIENT v2.2 (26.3)", fill=CYAN, font=("Segoe UI", 9, "bold"))

            vy = cy - 142
            for idx, v in enumerate(VERSIONS):
                unlock_t = idx * 0.52
                ready = s4 >= unlock_t
                border_c = v["accent"] if ready else "#2c164f"
                bg_c = "#1b0d38" if ready else "#100622"
                c.create_rectangle(left_x - 215, vy - 18, left_x + 215, vy + 18, fill=bg_c, outline=border_c, width=2 if ready else 1)
                c.create_rectangle(left_x - 215, vy - 18, left_x - 208, vy + 18, fill=border_c, outline="")
                c.create_text(left_x - 194, vy, text=v["label"], fill="#ffffff" if ready else "#634f85", font=("Segoe UI", 10, "bold"), anchor="w")
                c.create_text(left_x + 80, vy, text=f"MC {v['mc']}", fill=v["accent"] if ready else "#513e70", font=("Segoe UI", 9, "bold"), anchor="w")
                status_mark = "✔ BEREIT" if ready else "•••"
                c.create_text(left_x + 202, vy, text=status_mark, fill=GREEN if ready else "#4b3969", font=("Segoe UI", 9, "bold"), anchor="e")
                vy += 44

            eq_y = cy + 148
            bar_count = 18
            total_eq_w = 410
            step_x = total_eq_w / bar_count
            eq_x0 = left_x - total_eq_w // 2
            for bi in range(bar_count):
                amp = 0.25 + 0.75 * abs(math.sin(t * 6.5 + bi * 0.55) * math.cos(t * 2.8 - bi * 0.25))
                bh = int(8 + amp * 34)
                bx = int(eq_x0 + bi * step_x)
                col = hex_lerp(ACCENT, CYAN, bi / max(1, bar_count - 1))
                c.create_rectangle(bx, eq_y - bh, bx + int(step_x - 6), eq_y, fill=col, outline="")

            skin_cy = int(cy - 18)
            ped_y = skin_cy + 126
            c.create_oval(right_x - 108, ped_y - 25, right_x + 108, ped_y + 25, outline=GREEN, width=2)
            c.create_oval(right_x - 74, ped_y - 16, right_x + 74, ped_y + 16, fill="#160830", outline=MAGENTA, width=2)
            if HAS_PIL and self.app.renderer_3d is not None:
                fr = self.app.renderer_3d.render_frame(
                    pose="lunging",
                    t=t * 4.5,
                    width=275,
                    height=285,
                    cam_yaw_deg=-26.0 + math.sin(s4 * 1.4) * 24.0,
                    cam_pitch_deg=10.0,
                )
                self.skin_photo_ref = ImageTk.PhotoImage(fr)
                c.create_image(right_x, skin_cy, image=self.skin_photo_ref)

            nw = max(110, min(250, len(pname) * 9 + 34))
            c.create_rectangle(right_x - nw // 2, skin_cy - 164, right_x + nw // 2, skin_cy - 138, fill="#15082c", outline=GREEN, width=2)
            c.create_text(right_x, skin_cy - 151, text=f"★ {pname}", fill="#ffffff", font=("Segoe UI", 11, "bold"))

            self._draw_progress_hud(c, w, h, cx, t, "AKT 4/5  •  VERIFIZIERE ALLE 6 PIX CLIENT VERSIONEN...")
            return

        # ==============================================================
        # AKT 5 (17.5s -> 27.5s): 3D PVP BOSS-KAMPF (DEIN SKIN GEWINNT!)
        # ==============================================================
        self._render_battle_act(c, w, h, cx, cy, t, t - 17.5, pname)


# ==============================================================================
# 3-SEKUNDEN CYBER SCHLIESS-ANIMATION (IN DEN EINSTELLUNGEN ABSCHALTBAR)
# ==============================================================================
class CinematicCloseOverlay:
    """
    3.0-Sekunden Cyber Power-Down Schliess-Animation beim Beenden von Pix Client v1:
      0.0s - 1.1s : Neon-Shutters fahren hinein, Energie-Partikel ziehen ins Zentrum, Logo + Ringe fahren herunter
      1.1s - 2.2s : Plasma-Kern komprimiert sich, "AUF WIEDERSEHEN, <Name>!" + Power-Down Balken (100% -> 0%)
      2.2s - 3.0s : Cyber-CRT Horizontal-Collapse zu leuchtender Linie -> Blitzpunkt -> Fenster schliesst sauber
    """
    DURATION = 3.0

    def __init__(self, app, on_done):
        self.app = app
        self.root = app.root
        self.on_done = on_done
        self.active = False
        self.start_t = 0.0
        self.overlay_frame = None
        self.canvas = None
        self.sparks = []
        self.logo_photo = None
        self._load_logo()

    def _load_logo(self):
        if not HAS_PIL:
            return
        p = resource_path("assets/intro_art.png")
        if not p.exists():
            return
        try:
            im = Image.open(p).convert("RGBA").resize((160, 160), Image.Resampling.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(im)
        except Exception:
            self.logo_photo = None

    def start(self):
        if self.active:
            return
        self.active = True
        self.start_t = time.perf_counter()

        self.sparks = [
            {
                "ang": (i / 36.0) * math.pi * 2.0 + random.uniform(-0.1, 0.1),
                "dist": random.uniform(0.35, 1.05),
                "size": random.choice([3, 4, 5]),
                "col": random.choice([CYAN, MAGENTA, ACCENT, "#ffffff"]),
            }
            for i in range(36)
        ]

        self.overlay_frame = tk.Frame(self.root, bg="#060210")
        self.overlay_frame.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.overlay_frame.lift()

        self.canvas = tk.Canvas(self.overlay_frame, bg="#060210", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Button-1>", self._skip_now)
        self.root.bind("<Escape>", self._skip_now)
        try:
            self.root.update_idletasks()
        except Exception:
            pass
        self._tick()

    def _skip_now(self, _e=None):
        if self.active:
            self.finish()

    def finish(self):
        if not self.active:
            return
        self.active = False
        try:
            self.root.unbind("<Escape>")
        except Exception:
            pass
        if self.on_done:
            self.on_done()

    def _tick(self):
        if not self.active or self.canvas is None:
            return
        elapsed = time.perf_counter() - self.start_t
        if elapsed >= self.DURATION:
            self.finish()
            return
        try:
            self._render(elapsed)
        except Exception:
            self.finish()
            return
        if self.active and self.canvas is not None:
            self.root.after(26, self._tick)

    def _render(self, t: float):
        c = self.canvas
        w = max(600, c.winfo_width())
        h = max(400, c.winfo_height())
        cx, cy = w // 2, h // 2
        pname = self.app.player_name_var.get().strip() or "Spieler"
        c.delete("all")

        # Phase 3 (2.2s -> 3.0s): CRT Cyber-Collapse zu einer einzigen leuchtenden Linie -> Lichtpunkt
        if t >= 2.2:
            p3 = min(1.0, (t - 2.2) / 0.8)
            c.configure(bg="#030108")
            if p3 < 0.55:
                # Vertikales Zusammenziehen in eine scharfe Neon-Linie
                sub = p3 / 0.55
                band_h = max(2, int((h * 0.42) * (1.0 - ease_in_out_cubic(sub))))
                c.create_rectangle(0, cy - band_h, w, cy + band_h, fill=hex_lerp("#160730", MAGENTA, sub * 0.7), outline="")
                c.create_line(0, cy - band_h, w, cy - band_h, fill=CYAN, width=2)
                c.create_line(0, cy + band_h, w, cy + band_h, fill=MAGENTA, width=2)
                c.create_line(0, cy, w, cy, fill="#ffffff", width=max(1, int(3 * sub)))
            else:
                # Horizontales Zusammenziehen in den zentralen Blitzpunkt
                sub = (p3 - 0.55) / 0.45
                line_half = max(0, int((w * 0.5) * (1.0 - ease_in_out_cubic(sub))))
                if line_half > 2:
                    c.create_line(cx - line_half, cy, cx + line_half, cy, fill=CYAN, width=5)
                    c.create_line(cx - line_half, cy, cx + line_half, cy, fill="#ffffff", width=2)
                dot_r = max(1, int(18 * (1.0 - sub)))
                c.create_oval(cx - dot_r * 2, cy - dot_r * 2, cx + dot_r * 2, cy + dot_r * 2, outline=MAGENTA, width=2)
                c.create_oval(cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r, fill="#ffffff", outline=CYAN, width=2)
            return

        # Phase 1 & 2 (0.0s -> 2.2s): Cyber Power-Down
        p = t / 2.2
        c.configure(bg="#060210")

        # Abdunkelnder Hintergrund-Glow
        r_bg = int(340 * (1.0 - p * 0.55))
        c.create_oval(cx - r_bg, cy - r_bg // 2, cx + r_bg, cy + r_bg // 2, fill=hex_lerp("#210945", "#0c041a", p), outline="")

        # Partikel werden ins Zentrum gesaugt
        rad_max = max(w, h) * 0.55
        pull = 1.0 - ease_in_out_cubic(p)
        for sp in self.sparks:
            ang = sp["ang"] - t * 2.2
            d = sp["dist"] * pull * rad_max
            px = cx + math.cos(ang) * d
            py = cy + math.sin(ang) * d * 0.65
            s = max(1, int(sp["size"] * (0.4 + 0.6 * pull)))
            c.create_rectangle(px - s, py - s, px + s, py + s, fill=sp["col"], outline="")

        # Gegenlaeufige Ringe fahren zusammen
        for base_r, spd, col in ((130, -2.5, MAGENTA), (156, 2.0, CYAN)):
            rr = max(18, int(base_r * (1.0 - p * 0.45)))
            ang = (t * spd * 90.0) % 360.0
            c.create_arc(cx - rr, cy - 35 - rr, cx + rr, cy - 35 + rr, start=ang, extent=115, style="arc", outline=col, width=3)
            c.create_arc(cx - rr, cy - 35 - rr, cx + rr, cy - 35 + rr, start=ang + 180, extent=95, style="arc", outline=ACCENT, width=2)

        if self.logo_photo and t < 1.85:
            c.create_image(cx, cy - 35, image=self.logo_photo)
        else:
            cr = max(10, int(44 * (1.0 - (t - 1.85) / 0.35))) if t >= 1.85 else 36
            c.create_oval(cx - cr, cy - 35 - cr, cx + cr, cy - 35 + cr, fill=MAGENTA, outline="#ffffff", width=2)

        # Cyber-Shutters fahren sanft von oben & unten ein
        sh_h = int((h * 0.14) * ease_in_out_cubic(min(1.0, t / 0.9)))
        c.create_rectangle(0, 0, w, sh_h, fill="#090416", outline="")
        c.create_line(0, sh_h, w, sh_h, fill=MAGENTA, width=2)
        c.create_rectangle(0, h - sh_h, w, h, fill="#090416", outline="")
        c.create_line(0, h - sh_h, w, h - sh_h, fill=CYAN, width=2)

        # Text & Power-Down Balken (100% -> 0%)
        c.create_text(cx + 2, cy + 90 + 2, text=f"AUF WIEDERSEHEN, {pname.upper()}!", fill="#471080", font=("Segoe UI", 22, "bold"))
        c.create_text(cx, cy + 90, text=f"AUF WIEDERSEHEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 22, "bold"))
        c.create_text(cx, cy + 124, text="PIX CLIENT FAEHRT HERUNTER...", fill=CYAN, font=("Segoe UI", 9, "bold"))

        bar_w = min(460, w - 160)
        bx1 = cx - bar_w // 2
        by1 = cy + 148
        bx2 = cx + bar_w // 2
        by2 = cy + 158
        rem = max(0.0, 1.0 - p)
        c.create_rectangle(bx1, by1, bx2, by2, fill="#140826", outline="#5a26a3", width=1)
        fw = int((bar_w - 4) * rem)
        if fw > 2:
            c.create_rectangle(bx1 + 2, by1 + 2, bx1 + 2 + fw, by2 - 2, fill=hex_lerp(RED, CYAN, rem), outline="")
        c.create_text(cx, by2 + 16, text="Klick / ESC zum sofortigen Schliessen", fill="#735c9e", font=("Segoe UI", 8))

class NeonPlayButton(tk.Canvas):
    def __init__(self, parent, text: str, command, height: int = 58):
        super().__init__(parent, height=height, bg=PANEL, highlightthickness=0, cursor="hand2")
        self.command = command
        self.btn_text = text
        self.hover = False
        self.pressed = False
        self.busy = False
        self.phase = 0.0
        self.progress = 0.0

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Configure>", lambda _e: self.redraw())

    def set_text(self, text: str):
        self.btn_text = text
        self.redraw()

    def set_busy(self, busy: bool, text: str = None, progress: float = 0.0):
        self.busy = busy
        if text is not None:
            self.btn_text = text
        self.progress = max(0.0, min(1.0, progress))
        self.configure(cursor="watch" if busy else "hand2")
        self.redraw()

    def _on_enter(self, _e):
        self.hover = True
        self.redraw()

    def _on_leave(self, _e):
        self.hover = False
        self.pressed = False
        self.redraw()

    def _on_press(self, _e):
        if not self.busy:
            self.pressed = True
            self.redraw()

    def _on_release(self, _e):
        was_pressed = self.pressed
        self.pressed = False
        self.redraw()
        if was_pressed and not self.busy and self.command:
            self.command()

    def tick(self, dt: float):
        self.phase = (self.phase + dt * 2.5) % (math.pi * 2.0)
        self.redraw()

    def redraw(self):
        w = max(20, self.winfo_width())
        h = max(20, self.winfo_height())
        self.delete("all")

        pulse = 0.5 + 0.5 * math.sin(self.phase)
        if self.busy:
            fill = hex_lerp("#5e24b8", "#9c3dff", pulse)
            outline = "#e0b3ff"
            txt_col = "#ffffff"
        elif self.pressed:
            fill = "#1ea866"
            outline = "#ffffff"
            txt_col = "#06190f"
        elif self.hover:
            fill = hex_lerp("#2ae386", "#64ffb5", 0.35 + 0.45 * pulse)
            outline = "#d8ffee"
            txt_col = "#06190f"
        else:
            fill = hex_lerp("#20c472", "#38e58d", pulse)
            outline = hex_lerp("#7333cc", "#85ffc4", 0.45 + 0.4 * pulse)
            txt_col = "#06190f"

        self._round_rect(2, 2, w - 2, h - 2, 14, fill=fill, outline=outline, width=2)

        sweep_x = int(((self.phase / (math.pi * 2.0)) * (w + 150)) - 75)
        self.create_polygon(
            sweep_x, 4,
            sweep_x + 42, 4,
            sweep_x + 14, h - 4,
            sweep_x - 28, h - 4,
            fill=hex_lerp(fill, "#ffffff", 0.28 if self.hover else 0.14),
            outline="",
        )

        if self.busy and self.progress > 0.0:
            pw = int((w - 16) * self.progress)
            self.create_rectangle(8, h - 8, 8 + pw, h - 4, fill="#38e58d", outline="")

        self.create_text(w // 2, h // 2, text=self.btn_text, fill=txt_col, font=("Segoe UI", 12, "bold"))

    def _round_rect(self, x1, y1, x2, y2, r, **kwargs):
        pts = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        return self.create_polygon(pts, smooth=True, **kwargs)


class PixClientLauncherApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"{APP_TITLE} {APP_VERSION} — The Next Generation")
        self.root.geometry("1200x710")
        self.root.minsize(1040, 640)
        self.root.configure(bg=BG)

        self._icon_refs = []
        self._set_crisp_window_icons()

        self.data_dir = get_launcher_data_dir()
        self.vault_dir = self.data_dir / "jars"
        self.fabric_cache_dir = self.data_dir / "fabric_cache"
        self.skin_cache_dir = self.data_dir / "raw_skins"
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        self.fabric_cache_dir.mkdir(parents=True, exist_ok=True)
        self.skin_cache_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = self.data_dir / "config.json"

        self.config = self.load_config()
        saved_theme = self.config.get("theme", "neon")
        if saved_theme not in THEMES:
            saved_theme = "neon"
        apply_global_theme(saved_theme)
        self.root.configure(bg=BG)

        self.selected_id = self.config.get("selected_version", VERSIONS[-1]["id"])
        if not any(v["id"] == self.selected_id for v in VERSIONS):
            self.selected_id = VERSIONS[-1]["id"]

        self.main_shell = None
        self.version_buttons = {}
        self.pose_buttons = {}
        self.highlight_labels = []
        self.pkg_col_widgets = {}

        self.theme_var = tk.StringVar(value=saved_theme)
        self.ram_var = tk.IntVar(value=int(self.config.get("ram_gb", 4)))
        self.fps_boost_var = tk.BooleanVar(value=bool(self.config.get("fps_boost", True)))
        self.auto_minimize_var = tk.BooleanVar(value=bool(self.config.get("auto_minimize", False)))
        self.auto_rotate_3d_var = tk.BooleanVar(value=bool(self.config.get("auto_rotate_3d", True)))
        self.close_anim_var = tk.BooleanVar(value=bool(self.config.get("close_anim", True)))
        self.close_overlay = None
        self._closing = False
        self.mc_dir_var = tk.StringVar(value=self.config.get("mc_dir", str(get_default_mc_dir())))
        self.custom_launcher_var = tk.StringVar(value=self.config.get("custom_launcher", ""))
        self.anim_enabled_var = tk.BooleanVar(value=bool(self.config.get("animations", True)))
        saved_intro_mode = self.config.get("intro_mode")
        if saved_intro_mode not in ("default", "always_30s", "none"):
            saved_intro_mode = "always_30s" if self.config.get("always_long_intro", False) else "default"
        self.intro_mode_var = tk.StringVar(value=saved_intro_mode)
        self.first_run_completed = bool(self.config.get("first_run_completed", False))

        default_player = self.config.get("player_name", "").strip()
        if not default_player:
            default_player = detect_mc_username(Path(self.mc_dir_var.get())) or "Steve"
        self.player_name_var = tk.StringVar(value=default_player)

        saved_pose = self.config.get("skin_pose", "default")
        if saved_pose not in {p[0] for p in SKIN_POSES}:
            saved_pose = "default"
        self.skin_pose_var = tk.StringVar(value=saved_pose)

        self.status_var = tk.StringVar(value="Bereit — waehle links deine Version und klicke auf START!")

        self.logo_small_photo = self._load_tk_image(resource_path("assets/logo_small.png"))
        self.logo_card_photo = self._load_tk_image(resource_path("assets/logo_card.png"))

        self.skin_pil_image = make_default_neon_skin() if HAS_PIL else None
        self.renderer_3d = MinecraftSkin3DRenderer(self.skin_pil_image) if HAS_PIL else None
        self.current_3d_photo = None

        self.skin_is_live = False
        self.skin_loading = False
        self.skin_status_note = ""
        self._skin_req_id = 0
        self._launching = False

        self.cam_yaw = -26.0
        self.cam_pitch = 10.0
        self.dragging_3d = False
        self.drag_last_x = 0
        self.drag_last_y = 0
        self.user_orbited = False

        self.window_focused = True
        self.anim_phase = 0.0
        self.pose_phase = 0.0
        self.last_anim_time = time.perf_counter()
        self.particles = self._init_particles(24)
        self.mouse_in_stage = False

        # Alte im Launcher eingegebene Codes automatisch entfernen (Lizenzen gelten nur ueber /code im Spiel!)
        self._purge_old_launcher_licenses()

        # Tiefen-Scan (liest fabric.mod.json auch in Unterordnern & ZIP-Artefakten!)
        self._import_local_jars(silent=True)

        self.build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close_requested)
        self.root.bind("<FocusIn>", lambda _e: setattr(self, "window_focused", True))
        self.root.bind("<FocusOut>", lambda _e: setattr(self, "window_focused", False))
        self.root.after(120, self._apply_win32_taskbar_icon)

        self.select_version(self.selected_id)

        self.intro = CinematicIntroOverlay(self)
        self.setup_overlay = None

        if not self.first_run_completed:
            # 1. Start: Einmalig exakten Minecraft-Namen abfragen -> dann 30s Epic-Startanimation!
            self.setup_overlay = FirstRunSetupOverlay(self, self._on_first_run_confirmed)
            self.root.after(40, self.setup_overlay.start)
        else:
            self.load_player_skin(force_refresh=False)
            mode = self.intro_mode_var.get()
            if self.anim_enabled_var.get() and mode != "none":
                if mode == "always_30s":
                    self.root.after(40, lambda: self.intro.start("30s"))
                else:
                    # Standard ab dem 2. Oeffnen: schnelles 6-Sekunden Intro!
                    self.root.after(40, lambda: self.intro.start("6s"))

        self._animation_loop()

    def _on_first_run_confirmed(self, exact_name: str):
        self.player_name_var.set(exact_name)
        self.first_run_completed = True
        self.save_config()
        # Sofort echten 3D-Skin im Hintergrund laden (waehrend des 30s Intros!)
        self.load_player_skin(force_refresh=True)
        self.set_status(f"Willkommen, {exact_name}! Dein 3D-Skin & Client werden geladen...", ok=True)
        if self.intro_mode_var.get() != "none":
            self.intro.start("30s")

    def on_intro_finished(self):
        self.draw_skin_stage()
        self.play_btn.redraw()

    def replay_intro(self):
        if hasattr(self, "intro") and not self.intro.active:
            self.intro.start("30s")

    # ------------------------------------------------------------------
    # SCHARFES WINDOWS TASKBAR & WINDOW ICON
    # ------------------------------------------------------------------
    def _set_crisp_window_icons(self):
        photos = []
        for sz in (256, 64, 48, 32, 16):
            p = resource_path(f"assets/icons/icon_{sz}.png")
            if p.exists():
                try:
                    photos.append(tk.PhotoImage(file=str(p)))
                except Exception:
                    pass
        if photos:
            self._icon_refs = photos
            try:
                self.root.iconphoto(True, *photos)
            except Exception:
                pass
        ico = resource_path("assets/pixclient.ico")
        if sys.platform == "win32" and ico.exists():
            try:
                self.root.iconbitmap(default=str(ico))
            except Exception:
                pass

    def _apply_win32_taskbar_icon(self):
        if sys.platform != "win32":
            return
        ico = resource_path("assets/pixclient.ico")
        if not ico.exists():
            return
        try:
            self.root.update_idletasks()
            user32 = ctypes.windll.user32
            hwnd = user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
            IMAGE_ICON = 1
            LR_LOADFROMFILE = 0x0010
            WM_SETICON = 0x0080
            hicon_big = user32.LoadImageW(0, str(ico), IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
            hicon_small = user32.LoadImageW(0, str(ico), IMAGE_ICON, 24, 24, LR_LOADFROMFILE)
            if hicon_big:
                user32.SendMessageW(hwnd, WM_SETICON, 1, hicon_big)
            if hicon_small:
                user32.SendMessageW(hwnd, WM_SETICON, 0, hicon_small)
        except Exception:
            pass

    def _load_tk_image(self, path: Path):
        if not path.exists():
            return None
        try:
            if HAS_PIL:
                return ImageTk.PhotoImage(Image.open(path))
            return tk.PhotoImage(file=str(path))
        except Exception:
            return None

    # ------------------------------------------------------------------
    # CONFIG
    # ------------------------------------------------------------------
    def load_config(self) -> dict:
        if self.config_path.exists():
            try:
                return json.loads(self.config_path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {
            "selected_version": VERSIONS[-1]["id"],
            "mc_dir": str(get_default_mc_dir()),
            "theme": "neon",
            "ram_gb": 4,
            "fps_boost": True,
            "auto_minimize": False,
            "auto_rotate_3d": True,
            "close_anim": True,
            "custom_launcher": "",
            "player_name": "",
            "skin_pose": "default",
            "animations": True,
            "first_run_completed": False,
            "intro_mode": "default",
            "jars": {},
        }

    def save_config(self):
        self.config["selected_version"] = self.selected_id
        self.config["mc_dir"] = self.mc_dir_var.get().strip()
        self.config["theme"] = self.theme_var.get()
        self.config["ram_gb"] = int(self.ram_var.get())
        self.config["fps_boost"] = bool(self.fps_boost_var.get())
        self.config["auto_minimize"] = bool(self.auto_minimize_var.get())
        self.config["auto_rotate_3d"] = bool(self.auto_rotate_3d_var.get())
        self.config["close_anim"] = bool(self.close_anim_var.get())
        self.config["custom_launcher"] = self.custom_launcher_var.get().strip()
        self.config["player_name"] = self.player_name_var.get().strip()
        self.config["skin_pose"] = self.skin_pose_var.get()
        self.config["animations"] = bool(self.anim_enabled_var.get())
        self.config["first_run_completed"] = bool(self.first_run_completed)
        self.config["intro_mode"] = self.intro_mode_var.get()
        self.config.pop("licenses", None)
        try:
            self.config_path.write_text(json.dumps(self.config, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def get_mc_dir(self) -> Path:
        return Path(self.mc_dir_var.get().strip() or str(get_default_mc_dir()))

    def get_version_info(self, vid: str) -> dict:
        for v in VERSIONS:
            if v["id"] == vid:
                return v
        return VERSIONS[-1]

    def set_status(self, msg: str, error: bool = False, ok: bool = False):
        self.status_var.set(msg)
        if hasattr(self, "status_lbl"):
            color = RED if error else (GREEN if ok else MUTED)
            self.status_lbl.configure(fg=color)

    # ------------------------------------------------------------------
    # UI AUFBAU (CLIPPING-FREI BEI JEDER WINDOWS-SKALIERUNG)
    # ------------------------------------------------------------------
    def rebuild_ui(self):
        """Baut die Oberflaeche sauber mit dem neu gewaehlten Theme neu auf (z. B. Dark Modus / Hell-Modus)."""
        apply_global_theme(self.theme_var.get())
        self.root.configure(bg=BG)
        if self.main_shell is not None:
            try:
                self.main_shell.destroy()
            except Exception:
                pass
            self.main_shell = None
        self.version_buttons = {}
        self.pose_buttons = {}
        self.highlight_labels = []
        self.pkg_col_widgets = {}
        self.build_ui()
        self.refresh_ui()
        self.draw_skin_stage()

    def build_ui(self):
        self.root.configure(bg=BG)
        shell = tk.Frame(self.root, bg=BG)
        shell.pack(fill="both", expand=True)
        self.main_shell = shell

        # 1. Header Bar
        header = tk.Frame(shell, bg=PANEL, height=76)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        top_btns = tk.Frame(header, bg=PANEL)
        top_btns.pack(side="right", padx=14, pady=18)
        self.make_btn(top_btns, "▶ 30s Intro", self.replay_intro, bg=CARD_HOVER, fg=CYAN).pack(side="left", padx=4)
        self.anim_btn = self.make_btn(top_btns, "Animationen: AN", self.toggle_animations, bg=CARD, fg=MAGENTA)
        self.anim_btn.pack(side="left", padx=4)
        self.make_btn(top_btns, "JARs suchen", lambda: self._import_local_jars(silent=False), bg=CARD, fg=GOLD).pack(side="left", padx=4)
        self.make_btn(top_btns, "Einstellungen", self.open_settings_dialog, bg=CARD, fg=TEXT).pack(side="left", padx=4)

        brand_wrap = tk.Frame(header, bg=PANEL)
        brand_wrap.pack(side="left", padx=16, pady=10)
        if self.logo_small_photo:
            tk.Label(brand_wrap, image=self.logo_small_photo, bg=PANEL).pack(side="left", padx=(0, 12))

        title_col = tk.Frame(brand_wrap, bg=PANEL)
        title_col.pack(side="left")
        t_row = tk.Frame(title_col, bg=PANEL)
        t_row.pack(anchor="w")
        tk.Label(t_row, text="PIX", bg=PANEL, fg=TEXT, font=("Segoe UI", 15, "bold")).pack(side="left")
        tk.Label(t_row, text=" CLIENT", bg=PANEL, fg=MAGENTA, font=("Segoe UI", 15, "bold")).pack(side="left")
        tk.Label(t_row, text=f"  {APP_VERSION}  •  Mods v1.8 – v2.2", bg=PANEL, fg=CYAN, font=("Segoe UI", 9, "bold")).pack(side="left", pady=(3, 0))
        tk.Label(title_col, text="THE NEXT GENERATION  •  TRUE 3D ENGINE", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(1, 0))

        tk.Frame(shell, bg=BORDER, height=2).pack(fill="x", side="top")

        # 2. Main 3-Column Grid
        body = tk.Frame(shell, bg=BG)
        body.pack(fill="both", expand=True, padx=12, pady=10)
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=0, minsize=250)
        body.grid_columnconfigure(1, weight=1, minsize=460)
        body.grid_columnconfigure(2, weight=0, minsize=320)

        # --- COLUMN 0: Version Switcher ---
        sidebar = tk.Frame(body, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(sidebar, text="VERSIONEN", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14, pady=(10, 4))

        for v in VERSIONS:
            card_wrap = tk.Frame(sidebar, bg=CARD, cursor="hand2", highlightbackground=BORDER_DIM, highlightthickness=1)
            card_wrap.pack(fill="x", padx=9, pady=3)

            accent_bar = tk.Frame(card_wrap, bg=BORDER_DIM, width=4)
            accent_bar.pack(side="left", fill="y")

            inner = tk.Frame(card_wrap, bg=CARD)
            inner.pack(side="left", fill="both", expand=True)

            top_row = tk.Frame(inner, bg=CARD)
            top_row.pack(fill="x", padx=9, pady=(6, 1))
            lbl_name = tk.Label(top_row, text=v["label"], bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"))
            lbl_name.pack(side="left")
            lbl_mc = tk.Label(top_row, text=v["mc"], bg=SUB_CARD, fg=v["accent"], font=("Segoe UI", 7, "bold"), padx=6, pady=1)
            lbl_mc.pack(side="right")

            lbl_sub = tk.Label(inner, text="Bereit", bg=CARD, fg=MUTED, font=("Segoe UI", 8))
            lbl_sub.pack(anchor="w", padx=9, pady=(0, 5))

            for w in (card_wrap, accent_bar, inner, top_row, lbl_name, lbl_mc, lbl_sub):
                w.bind("<Button-1>", lambda _e, vid=v["id"]: self.select_version(vid))
                w.bind("<Enter>", lambda _e, vid=v["id"]: self._hover_version(vid, True))
                w.bind("<Leave>", lambda _e, vid=v["id"]: self._hover_version(vid, False))

            self.version_buttons[v["id"]] = (card_wrap, accent_bar, inner, top_row, lbl_name, lbl_mc, lbl_sub)

        badge_box = tk.Frame(sidebar, bg=SUB_CARD, highlightbackground=BORDER, highlightthickness=1)
        badge_box.pack(side="bottom", fill="x", padx=9, pady=8)
        for feat in ("✔ Fabric + Client eingebaut", "✔ Echte 3D Skin-Engine", "✔ Anti-Timer-Kick gefixt"):
            tk.Label(badge_box, text=feat, bg=SUB_CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), anchor="w").pack(fill="x", padx=10, pady=2)

        # --- COLUMN 1: Hero Card + Status + PAKETE + 1-Click START ---
        center = tk.Frame(body, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        center.grid(row=0, column=1, sticky="nsew", padx=(0, 10))

        hero = tk.Frame(center, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        hero.pack(fill="x", padx=14, pady=(12, 8))

        if self.logo_card_photo:
            tk.Label(hero, image=self.logo_card_photo, bg=CARD).pack(side="left", padx=12, pady=10)

        hero_txt = tk.Frame(hero, bg=CARD)
        hero_txt.pack(side="left", fill="both", expand=True, padx=(4, 12), pady=8)

        self.det_mc_badge = tk.Label(hero_txt, text="", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), padx=9, pady=2)
        self.det_mc_badge.pack(anchor="w")

        self.det_title = tk.Label(hero_txt, text="", bg=CARD, fg=TEXT, font=("Segoe UI", 14, "bold"), anchor="w")
        self.det_title.pack(anchor="w", pady=(3, 0))

        self.det_desc = tk.Label(hero_txt, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 8), justify="left", anchor="w")
        self.det_desc.pack(fill="x", pady=(3, 0))
        hero_txt.bind("<Configure>", lambda e: self.det_desc.configure(wraplength=max(180, e.width - 12)))

        chips_row = tk.Frame(center, bg=PANEL)
        chips_row.pack(fill="x", padx=14, pady=(0, 7))
        for _ in range(3):
            chip = tk.Label(
                chips_row, text="", bg=SUB_CARD, fg=TEXT,
                font=("Segoe UI", 8, "bold"), padx=8, pady=4,
                highlightbackground=BORDER, highlightthickness=1
            )
            chip.pack(side="left", expand=True, fill="x", padx=3)
            self.highlight_labels.append(chip)

        # Status & Lizenz Card
        info_card = tk.Frame(center, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        info_card.pack(fill="x", padx=14, pady=(0, 8))

        r_fab = tk.Frame(info_card, bg=CARD)
        r_fab.pack(fill="x", padx=12, pady=(8, 4))
        tk.Label(r_fab, text="Fabric Paket:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), width=12, anchor="w").pack(side="left")
        self.fabric_auto_lbl = tk.Label(r_fab, text="", bg=CARD, fg=GREEN, font=("Segoe UI", 8, "bold"), anchor="w")
        self.fabric_auto_lbl.pack(side="left", fill="x", expand=True)

        tk.Frame(info_card, bg=BORDER_DIM, height=1).pack(fill="x", padx=12)

        r_jar = tk.Frame(info_card, bg=CARD)
        r_jar.pack(fill="x", padx=12, pady=4)
        tk.Label(r_jar, text="Client-Datei:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), width=12, anchor="w").pack(side="left")
        self.make_btn(r_jar, "JAR / ZIP...", self.import_mod_jar, bg=CARD_HOVER, fg=TEXT).pack(side="right")
        self.jar_status_lbl = tk.Label(r_jar, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        self.jar_status_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8))

        tk.Frame(info_card, bg=BORDER_DIM, height=1).pack(fill="x", padx=12)

        r_lic = tk.Frame(info_card, bg=CARD)
        r_lic.pack(fill="x", padx=12, pady=(4, 8))
        tk.Label(r_lic, text="Lizenz:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), width=12, anchor="w").pack(side="left")
        self.make_btn(r_lic, "Ordner", self.open_current_instance_dir, bg=SUB_CARD, fg=CYAN).pack(side="right")
        self.lic_status_lbl = tk.Label(r_lic, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        self.lic_status_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8))

        # --- PAKETE CARD (Individualisiert pro Version + Shop-Link!) ---
        pkg_card = tk.Frame(center, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        pkg_card.pack(fill="both", expand=True, padx=14, pady=(0, 8))

        pkg_head = tk.Frame(pkg_card, bg=SUB_CARD)
        pkg_head.pack(fill="x")
        self.pkg_title_lbl = tk.Label(
            pkg_head, text="PAKETE", bg=SUB_CARD, fg=TEXT,
            font=("Segoe UI", 9, "bold"), padx=10, pady=5
        )
        self.pkg_title_lbl.pack(side="left")
        self.pkg_sub_lbl = tk.Label(
            pkg_head, text="Free • Premium • Ultra Pass", bg=SUB_CARD, fg=MUTED,
            font=("Segoe UI", 8, "bold"), padx=10, pady=5
        )
        self.pkg_sub_lbl.pack(side="right")

        pkg_grid = tk.Frame(pkg_card, bg=CARD)
        pkg_grid.pack(fill="both", expand=True, padx=8, pady=(6, 4))
        pkg_grid.grid_rowconfigure(0, weight=1)

        col_specs = [
            ("free", "FREE", GREEN),
            ("premium", "PREMIUM", GOLD),
            ("ultra", "ULTRA PASS", CYAN),
        ]
        for ci, (ckey, ctitle, ccol) in enumerate(col_specs):
            pkg_grid.grid_columnconfigure(ci, weight=1, uniform="pkgcol")
            col_frame = tk.Frame(pkg_grid, bg=SUB_CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
            col_frame.grid(row=0, column=ci, sticky="nsew", padx=3, pady=2)

            top_strip = tk.Frame(col_frame, bg=ccol, height=3)
            top_strip.pack(fill="x")

            hdr_lbl = tk.Label(col_frame, text=ctitle, bg=SUB_CARD, fg=ccol, font=("Segoe UI", 9, "bold"), anchor="w")
            hdr_lbl.pack(fill="x", padx=8, pady=(5, 2))

            body_lbl = tk.Label(
                col_frame, text="", bg=SUB_CARD, fg=TEXT,
                font=("Segoe UI", 8), justify="left", anchor="nw"
            )
            body_lbl.pack(fill="both", expand=True, padx=8, pady=(0, 6))
            col_frame.bind("<Configure>", lambda e, bl=body_lbl: bl.configure(wraplength=max(110, e.width - 18)))

            self.pkg_col_widgets[ckey] = (col_frame, top_strip, hdr_lbl, body_lbl, ccol)

        # Shop Footer inside PAKETE card
        shop_bar = tk.Frame(pkg_card, bg=SUB_CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        shop_bar.pack(fill="x", padx=8, pady=(2, 7))

        self.make_btn(shop_bar, "Shop oeffnen ↗", self.open_shop_url, bg=ACCENT, fg="#ffffff").pack(side="right", padx=6, pady=4)
        shop_txt = tk.Frame(shop_bar, bg=SUB_CARD)
        shop_txt.pack(side="left", fill="x", expand=True, padx=8, pady=4)
        tk.Label(shop_txt, text="Alle Lizenzen erwerben unter:", bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left")
        shop_link = tk.Label(
            shop_txt, text=f"  {SHOP_URL}", bg=SUB_CARD, fg=CYAN,
            font=("Segoe UI", 8, "bold underline"), cursor="hand2"
        )
        shop_link.pack(side="left")
        shop_link.bind("<Button-1>", lambda _e: self.open_shop_url())

        # Bottom 1-Click START Bar
        action_bar = tk.Frame(center, bg=PANEL)
        action_bar.pack(fill="x", side="bottom", padx=14, pady=(2, 12))

        self.play_btn = NeonPlayButton(action_bar, "▶  START", self.launch_selected, height=54)
        self.play_btn.pack(fill="x")

        self.hint_lbl = tk.Label(
            action_bar,
            text="Klicke auf START — Fabric Loader, Fabric API & dein Profil-Logo werden automatisch eingerichtet. Lizenzen loest du im Spiel per /code ein.",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 8), justify="center"
        )
        self.hint_lbl.pack(fill="x", pady=(6, 0))
        action_bar.bind("<Configure>", lambda e: self.hint_lbl.configure(wraplength=max(220, e.width - 10)))

        # --- COLUMN 2: TRUE 3D Skin Viewport ---
        right_panel = tk.Frame(body, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        right_panel.grid(row=0, column=2, sticky="nsew")

        stage_head = tk.Frame(right_panel, bg=PANEL)
        stage_head.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(stage_head, text="ECHTER 3D SKIN", bg=PANEL, fg=MAGENTA, font=("Segoe UI", 9, "bold")).pack(side="left")
        self.skin_state_lbl = tk.Label(stage_head, text="LIVE 3D", bg=SUB_CARD, fg=GREEN, font=("Segoe UI", 7, "bold"), padx=7, pady=2)
        self.skin_state_lbl.pack(side="right")

        self.stage_w = 294
        self.stage_h = 370
        self.stage_canvas = tk.Canvas(
            right_panel, width=self.stage_w, height=self.stage_h,
            bg=STAGE_BG, highlightthickness=1, highlightbackground=BORDER, cursor="fleur"
        )
        self.stage_canvas.pack(padx=12, pady=4)
        self.stage_canvas.bind("<Enter>", lambda _e: setattr(self, "mouse_in_stage", True))
        self.stage_canvas.bind("<Leave>", self._on_stage_leave)
        self.stage_canvas.bind("<ButtonPress-1>", self._on_drag_start)
        self.stage_canvas.bind("<B1-Motion>", self._on_drag_move)
        self.stage_canvas.bind("<ButtonRelease-1>", self._on_drag_end)
        self.stage_canvas.bind("<Double-Button-1>", self._reset_3d_camera)

        pose_row = tk.Frame(right_panel, bg=PANEL)
        pose_row.pack(fill="x", padx=12, pady=(4, 6))
        for idx, (pose_key, pose_label) in enumerate(SKIN_POSES):
            pose_row.grid_columnconfigure(idx, weight=1, uniform="pose")
            pb = tk.Button(
                pose_row, text=pose_label, command=lambda p=pose_key: self.set_skin_pose(p),
                bg=CARD, fg=MUTED, font=("Segoe UI", 7, "bold"),
                relief="flat", cursor="hand2", padx=2, pady=5
            )
            pb.grid(row=0, column=idx, sticky="ew", padx=2)
            self.pose_buttons[pose_key] = pb

        name_box = tk.Frame(right_panel, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        name_box.pack(fill="x", padx=12, pady=(2, 10))
        tk.Label(name_box, text="Minecraft-Name (Ziehen = 360° Drehen):", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=9, pady=(6, 2))
        n_row = tk.Frame(name_box, bg=CARD)
        n_row.pack(fill="x", padx=8, pady=(0, 8))
        self.make_btn(n_row, "Laden", self.apply_player_name, bg=ACCENT, fg="#ffffff").pack(side="right", padx=(6, 0))
        name_entry = tk.Entry(
            n_row, textvariable=self.player_name_var, bg=INPUT_BG, fg=TEXT,
            insertbackground=CYAN, relief="flat", font=("Segoe UI", 9, "bold")
        )
        name_entry.pack(side="left", fill="x", expand=True, ipady=5)
        name_entry.bind("<Return>", lambda _e: self.apply_player_name())

        status_bar = tk.Frame(shell, bg=SUB_CARD, height=28, highlightbackground=BORDER_DIM, highlightthickness=1)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)
        self.status_lbl = tk.Label(status_bar, textvariable=self.status_var, bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8))
        self.status_lbl.pack(side="left", padx=12)

    def open_shop_url(self):
        try:
            webbrowser.open(SHOP_URL)
            self.set_status("Shop geoeffnet: printo-shop.com/collections/pix-hacks", ok=True)
        except Exception as e:
            self.set_status(f"Konnte Browser nicht oeffnen: {e}", error=True)

    def make_btn(self, parent, text, cmd, bg=CARD, fg=TEXT):
        return tk.Button(
            parent, text=text, command=cmd, bg=bg, fg=fg,
            activebackground=CARD_HOVER, activeforeground=fg,
            font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=9, pady=4
        )

    # ------------------------------------------------------------------
    # INTERAKTIVE 3D-KAMERA & HAUPT-ANIMATION
    # ------------------------------------------------------------------
    def _init_particles(self, count: int):
        pts = []
        colors = [ACCENT, MAGENTA, CYAN, "#8c38ff", "#ff80ff"]
        for _ in range(count):
            pts.append({
                "x": random.uniform(14, 280),
                "y": random.uniform(36, 320),
                "vy": random.uniform(15.0, 38.0),
                "vx": random.uniform(-7.0, 7.0),
                "size": random.choice([2, 3, 4, 5]),
                "color": random.choice(colors),
                "is_cube": random.random() < 0.35,
                "phase": random.uniform(0, math.pi * 2),
            })
        return pts

    def _on_drag_start(self, event):
        self.dragging_3d = True
        self.drag_last_x = event.x
        self.drag_last_y = event.y

    def _on_drag_move(self, event):
        if not self.dragging_3d:
            return
        dx = event.x - self.drag_last_x
        dy = event.y - self.drag_last_y
        self.drag_last_x = event.x
        self.drag_last_y = event.y
        self.cam_yaw = (self.cam_yaw + dx * 0.9) % 360.0
        self.cam_pitch = max(-35.0, min(40.0, self.cam_pitch + dy * 0.55))
        self.user_orbited = True
        self.draw_skin_stage()

    def _on_drag_end(self, _event):
        self.dragging_3d = False

    def _on_stage_leave(self, _event):
        self.mouse_in_stage = False
        self.dragging_3d = False

    def _reset_3d_camera(self, _event=None):
        self.cam_yaw = -26.0
        self.cam_pitch = 10.0
        self.user_orbited = False
        self.draw_skin_stage()

    def toggle_animations(self):
        self.anim_enabled_var.set(not self.anim_enabled_var.get())
        self.save_config()
        self.refresh_ui()
        if not self.anim_enabled_var.get():
            self.draw_skin_stage()

    def _animation_loop(self):
        now = time.perf_counter()
        dt = min(0.08, max(0.005, now - self.last_anim_time))
        self.last_anim_time = now

        overlay_busy = (
            (hasattr(self, "intro") and self.intro.active)
            or (hasattr(self, "setup_overlay") and self.setup_overlay is not None and self.setup_overlay.active)
            or (hasattr(self, "close_overlay") and self.close_overlay is not None and self.close_overlay.active)
        )
        if overlay_busy or not self.anim_enabled_var.get() or not self.window_focused:
            self.root.after(200 if overlay_busy else 450, self._animation_loop)
            return

        self.anim_phase = (self.anim_phase + dt * 2.3) % (math.pi * 200.0)
        pose = self.skin_pose_var.get()
        speed = 5.4 if pose == "lunging" else (5.0 if pose == "marching" else 2.2)
        self.pose_phase = (self.pose_phase + dt * speed) % (math.pi * 200.0)

        if not self.dragging_3d and not self.user_orbited and self.auto_rotate_3d_var.get():
            if pose == "head":
                self.cam_yaw = -22.0 + math.sin(self.anim_phase * 0.55) * 32.0
                self.cam_pitch = 10.0 + math.sin(self.anim_phase * 0.7) * 6.0
            else:
                self.cam_yaw = -24.0 + math.sin(self.anim_phase * 0.45) * 18.0
                self.cam_pitch = 9.0 + math.cos(self.anim_phase * 0.35) * 3.0

        for p in self.particles:
            p["y"] -= p["vy"] * dt
            p["x"] += (p["vx"] + math.sin(self.anim_phase + p["phase"]) * 7.0) * dt
            if p["y"] < 24 or p["x"] < 8 or p["x"] > self.stage_w - 8:
                p["y"] = float(self.stage_h - 32)
                p["x"] = random.uniform(14, self.stage_w - 14)

        self.draw_skin_stage()
        self.play_btn.tick(dt)
        self.root.after(38, self._animation_loop)

    def draw_skin_stage(self):
        c = self.stage_canvas
        w, h = self.stage_w, self.stage_h
        cx = w // 2
        c.delete("all")

        pulse = 0.5 + 0.5 * math.sin(self.anim_phase * 1.1)
        aura_outer = hex_lerp("#190734", "#320e68", pulse)
        aura_inner = hex_lerp("#290c54", "#571aa0", pulse)

        c.create_oval(cx - 132, 36, cx + 132, 304, fill="#0e051f", outline="")
        c.create_oval(cx - 98, 64, cx + 98, 270, fill=aura_outer, outline="")
        c.create_oval(cx - 64, 96, cx + 64, 232, fill=aura_inner, outline="")

        for p in self.particles:
            px, py, s = int(p["x"]), int(p["y"]), p["size"]
            if p["is_cube"]:
                c.create_rectangle(px - s, py - s, px + s, py + s, fill=p["color"], outline="#f6dcff", width=1)
            else:
                c.create_oval(px - s // 2, py - s // 2, px + s // 2, py + s // 2, fill=p["color"], outline="")

        ped_y = 300
        ring_col1 = hex_lerp(ACCENT, MAGENTA, pulse)
        ring_col2 = hex_lerp(CYAN, ACCENT, 1.0 - pulse)

        rx1 = 94 + int(3 * math.sin(self.anim_phase * 1.4))
        ry1 = 23 + int(1.5 * math.cos(self.anim_phase * 1.4))
        c.create_oval(cx - rx1, ped_y - ry1, cx + rx1, ped_y + ry1, outline=ring_col1, width=2)

        rx2 = 64 + int(2 * math.cos(self.anim_phase * 1.8))
        c.create_oval(cx - rx2, ped_y - 15, cx + rx2, ped_y + 15, fill="#160830", outline=ring_col2, width=2)

        for offset in (0.0, math.pi):
            ang = self.anim_phase * 1.6 + offset
            ox = cx + math.cos(ang) * rx1
            oy = ped_y + math.sin(ang) * ry1
            c.create_oval(ox - 4, oy - 4, ox + 4, oy + 4, fill="#ffffff", outline=MAGENTA, width=1)

        bob = math.sin(self.anim_phase * 1.3) * 3.0
        shadow_r = int(38 - bob * 0.7)
        c.create_oval(cx - shadow_r, ped_y - 8, cx + shadow_r, ped_y + 8, fill="#070210", outline="")

        pose = self.skin_pose_var.get()
        if HAS_PIL and self.renderer_3d is not None:
            pil_frame = self.renderer_3d.render_frame(
                pose=pose,
                t=self.pose_phase,
                width=264,
                height=274,
                cam_yaw_deg=self.cam_yaw,
                cam_pitch_deg=self.cam_pitch,
            )
            self.current_3d_photo = ImageTk.PhotoImage(pil_frame)
            c.create_image(cx, int(172 + bob), image=self.current_3d_photo)

        pname = self.player_name_var.get().strip() or "Spieler"
        tag_y = 20
        tag_w = max(84, min(244, len(pname) * 8 + 28))
        c.create_rectangle(cx - tag_w // 2, tag_y - 11, cx + tag_w // 2, tag_y + 11, fill="#130726", outline=ACCENT, width=1)
        c.create_text(cx, tag_y, text=pname, fill="#ffffff", font=("Segoe UI", 9, "bold"))

        pose_name = dict(SKIN_POSES).get(pose, "Stehend")
        if self.skin_loading:
            bottom_txt = f"Lade 3D Skin '{pname}'..."
            col = CYAN
        elif self.skin_status_note:
            bottom_txt = f"{self.skin_status_note}  •  3D {pose_name}"
            col = GOLD
        else:
            bottom_txt = f"3D Live: {pose_name}  •  Ziehen = 360°"
            col = GREEN
        c.create_rectangle(8, h - 26, w - 8, h - 5, fill="#110622", outline="#3c1b6e", width=1)
        c.create_text(cx, h - 15, text=bottom_txt, fill=col, font=("Segoe UI", 8, "bold"))

    # ------------------------------------------------------------------
    # RAW 64x64 SKIN LOADER
    # ------------------------------------------------------------------
    def apply_player_name(self):
        name = self.player_name_var.get().strip()
        if not name:
            return
        self.save_config()
        self.load_player_skin(force_refresh=True)

    def set_skin_pose(self, pose: str):
        self.skin_pose_var.set(pose)
        self.pose_phase = 0.0
        self.user_orbited = False
        self.cam_yaw = -32.0 if pose in ("lunging", "crouching") else -26.0
        self.cam_pitch = 11.0
        self.save_config()
        self.refresh_ui()
        self.draw_skin_stage()

    def load_player_skin(self, force_refresh: bool = False):
        if not HAS_PIL:
            return
        name = self.player_name_var.get().strip()
        if not name:
            return
        safe_key = "".join(ch for ch in name.lower() if ch.isalnum() or ch == "_") or "steve"
        cache_file = self.skin_cache_dir / f"{safe_key}.png"

        self._skin_req_id += 1
        req_id = self._skin_req_id

        if cache_file.exists() and not force_refresh:
            if self._apply_raw_skin_bytes(cache_file.read_bytes()):
                self.skin_loading = False
                self.skin_is_live = True
                self.skin_status_note = ""
                self.skin_state_lbl.configure(text="LIVE 3D", fg=GREEN)
                self.draw_skin_stage()
                return

        self.skin_loading = True
        self.skin_status_note = ""
        self.skin_state_lbl.configure(text="LADE...", fg=GOLD)
        self.draw_skin_stage()

        def worker():
            raw_bytes = self._download_raw_skin_png(name)
            if raw_bytes:
                try:
                    cache_file.write_bytes(raw_bytes)
                except Exception:
                    pass
                self.root.after(0, lambda: self._finish_skin_load(req_id, raw_bytes, name))
            else:
                self.root.after(0, lambda: self._fail_skin_load(req_id, name))

        threading.Thread(target=worker, daemon=True).start()

    def _download_raw_skin_png(self, name: str):
        q_name = urllib.parse.quote(name)
        for url in (f"https://mc-heads.net/skin/{q_name}", f"https://minotar.net/skin/{q_name}"):
            try:
                data = http_get_bytes(url, timeout=10)
                if data and len(data) > 120:
                    im = Image.open(io.BytesIO(data))
                    if im.width == 64 and im.height in (32, 64):
                        return data
            except Exception:
                continue

        try:
            prof = http_get_json(f"https://api.mojang.com/users/profiles/minecraft/{q_name}", timeout=10)
            uuid = prof.get("id")
            if uuid:
                sess = http_get_json(f"https://sessionserver.mojang.com/session/minecraft/profile/{uuid}", timeout=10)
                for prop in sess.get("properties", []):
                    if prop.get("name") == "textures" and prop.get("value"):
                        decoded = json.loads(base64.b64decode(prop["value"]).decode("utf-8"))
                        skin_url = decoded.get("textures", {}).get("SKIN", {}).get("url")
                        if skin_url:
                            data = http_get_bytes(skin_url, timeout=12)
                            if data and len(data) > 120:
                                return data
        except Exception:
            pass
        return None

    def _apply_raw_skin_bytes(self, raw_bytes: bytes) -> bool:
        try:
            img = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
            if img.width < 32 or img.height < 32:
                return False
            self.skin_pil_image = img
            self.renderer_3d = MinecraftSkin3DRenderer(img)
            return True
        except Exception:
            return False

    def _finish_skin_load(self, req_id: int, raw_bytes: bytes, name: str):
        if req_id != self._skin_req_id:
            return
        self.skin_loading = False
        if self._apply_raw_skin_bytes(raw_bytes):
            self.skin_is_live = True
            self.skin_status_note = ""
            self.skin_state_lbl.configure(text="LIVE 3D", fg=GREEN)
            self.set_status(f"Echter 3D-Skin fuer '{name}' geladen! Ziehe mit der Maus zum 360°-Drehen.", ok=True)
        else:
            self.skin_status_note = "Neon-Skin"
            self.skin_state_lbl.configure(text="3D NEON", fg=GOLD)
        self.draw_skin_stage()

    def _fail_skin_load(self, req_id: int, name: str):
        if req_id != self._skin_req_id:
            return
        self.skin_loading = False
        self.skin_is_live = False
        self.skin_pil_image = make_default_neon_skin()
        self.renderer_3d = MinecraftSkin3DRenderer(self.skin_pil_image)
        self.skin_status_note = "Offline"
        self.skin_state_lbl.configure(text="3D NEON", fg=MAGENTA)
        self.draw_skin_stage()

    # ------------------------------------------------------------------
    # FABRIC LOADER + FABRIC API AUTO-INSTALLER (MODRINTH + MAVEN FALLBACK)
    # ------------------------------------------------------------------
    def _load_fabric_manifest(self) -> dict:
        mf = resource_path("assets/fabric/manifest.json")
        if mf.exists():
            try:
                return json.loads(mf.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {}

    def has_bundled_fabric_for(self, mc_ver: str) -> bool:
        return (
            resource_path(f"assets/fabric/profile-{mc_ver}.json").exists()
            and resource_path(f"assets/fabric/fabric-api-{mc_ver}.jar").exists()
        )

    def find_installed_fabric_version(self, mc_ver: str):
        versions_dir = self.get_mc_dir() / "versions"
        if not versions_dir.exists():
            return None
        matches = []
        suffix = f"-{mc_ver}"
        for entry in versions_dir.iterdir():
            if entry.is_dir() and entry.name.startswith("fabric-loader-") and entry.name.endswith(suffix):
                if (entry / f"{entry.name}.json").exists():
                    matches.append(entry.name)
        if not matches:
            return None
        matches.sort(reverse=True)
        return matches[0]

    def ensure_fabric_loader_installed(self, vinfo: dict) -> str:
        mc_ver = vinfo["mc"]
        existing = self.find_installed_fabric_version(mc_ver)
        if existing:
            return existing

        mc_dir = self.get_mc_dir()
        versions_dir = mc_dir / "versions"
        versions_dir.mkdir(parents=True, exist_ok=True)
        profile_data = None

        bundled_json = resource_path(f"assets/fabric/profile-{mc_ver}.json")
        if bundled_json.exists():
            try:
                profile_data = json.loads(bundled_json.read_text(encoding="utf-8"))
            except Exception:
                profile_data = None

        cached_json = self.fabric_cache_dir / f"profile-{mc_ver}.json"
        if profile_data is None and cached_json.exists():
            try:
                profile_data = json.loads(cached_json.read_text(encoding="utf-8"))
            except Exception:
                profile_data = None

        if profile_data is None:
            loader_ver = vinfo.get("fallback_loader", "0.19.5")
            try:
                meta_list = http_get_json(f"https://meta.fabricmc.net/v2/versions/loader/{urllib.parse.quote(mc_ver)}?limit=1", timeout=12)
                if isinstance(meta_list, list) and meta_list and meta_list[0].get("loader", {}).get("version"):
                    loader_ver = meta_list[0]["loader"]["version"]
            except Exception:
                pass
            prof_url = f"https://meta.fabricmc.net/v2/versions/loader/{urllib.parse.quote(mc_ver)}/{urllib.parse.quote(loader_ver)}/profile/json"
            raw_json = http_get_bytes(prof_url, timeout=15)
            profile_data = json.loads(raw_json.decode("utf-8"))
            try:
                cached_json.write_bytes(raw_json)
            except Exception:
                pass

        version_id = profile_data.get("id") or f"fabric-loader-{vinfo.get('fallback_loader', '0.19.5')}-{mc_ver}"
        target_dir = versions_dir / version_id
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / f"{version_id}.json").write_text(json.dumps(profile_data, indent=2), encoding="utf-8")
        return version_id

    def ensure_fabric_api_jar(self, mc_ver: str):
        manifest = self._load_fabric_manifest()
        nice_name = manifest.get(mc_ver, {}).get("api_filename", f"fabric-api-{mc_ver}.jar")

        bundled_api = resource_path(f"assets/fabric/fabric-api-{mc_ver}.jar")
        if bundled_api.exists():
            return bundled_api, nice_name

        cached_api = self.fabric_cache_dir / f"fabric-api-{mc_ver}.jar"
        if cached_api.exists() and cached_api.stat().st_size > 10_000:
            return cached_api, nice_name

        # 1. Modrinth API
        try:
            q = urllib.parse.urlencode({"loaders": '["fabric"]', "game_versions": json.dumps([mc_ver])})
            versions = http_get_json(f"https://api.modrinth.com/v2/project/P7dR8mSH/version?{q}", timeout=15)
            if isinstance(versions, list) and versions:
                files = versions[0].get("files") or []
                chosen = next((f for f in files if f.get("primary")), files[0] if files else None)
                if chosen and chosen.get("url"):
                    data = http_get_bytes(chosen["url"], timeout=35)
                    if data and len(data) > 10_000:
                        cached_api.write_bytes(data)
                        return cached_api, chosen.get("filename", f"fabric-api-{mc_ver}.jar")
        except Exception:
            pass

        # 2. Offizielles Fabric Maven Fallback (100% stabil fuer 1.21.11, 26.2 & 26.3!)
        try:
            xml = http_get_bytes("https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/maven-metadata.xml", timeout=15).decode("utf-8", errors="ignore")
            suffix = f"+{mc_ver}</version>"
            matches = []
            for part in xml.split("<version>")[1:]:
                if suffix in part:
                    ver = part.split("</version>", 1)[0].strip()
                    if ver.endswith(f"+{mc_ver}"):
                        matches.append(ver)
            if matches:
                best = matches[-1]
                jar_url = f"https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/{best}/fabric-api-{best}.jar"
                data = http_get_bytes(jar_url, timeout=40)
                if data and len(data) > 10_000:
                    cached_api.write_bytes(data)
                    return cached_api, f"fabric-api-{best}.jar"
        except Exception:
            pass

        return None, nice_name

    # ------------------------------------------------------------------
    # CLIENT-JARS (BUNDLED + DEEP AUTO-SCANNER FUER JARS & GITHUB-ZIPS)
    # ------------------------------------------------------------------
    def get_bundled_mod_jar(self, vid: str):
        p = resource_path(f"assets/bundled_mods/{vid}.jar")
        if p.exists() and p.stat().st_size > 5_000:
            return p
        return None

    def get_stored_mod_jar(self, vid: str):
        p = self.config.get("jars", {}).get(vid)
        if p and Path(p).exists():
            return Path(p)
        return self.get_bundled_mod_jar(vid)

    def _store_jar_bytes_for(self, vid: str, filename: str, raw_bytes: bytes):
        dest_dir = self.vault_dir / vid
        dest_dir.mkdir(parents=True, exist_ok=True)
        for old in dest_dir.glob("*.jar"):
            old.unlink(missing_ok=True)
        dest = dest_dir / filename
        dest.write_bytes(raw_bytes)
        self.config.setdefault("jars", {})[vid] = str(dest)

    def _store_jar_for(self, vid: str, src: Path):
        self._store_jar_bytes_for(vid, src.name, src.read_bytes())

    def _import_local_jars(self, silent: bool = True) -> int:
        """
        Tiefen-Scanner: durchsucht .minecraft/mods, .minecraft/pixclient_instances,
        Downloads (inkl. Unterordner & GitHub-Artefakt-.zip Dateien!) und Desktop.
        Liest fabric.mod.json direkt aus jeder .jar fuer 100% exakte Zuordnung!
        """
        found = 0
        mc_dir = self.get_mc_dir()
        scan_roots = [
            (mc_dir / "mods", 1),
            (mc_dir / "pixclient_instances", 2),
            (Path.home() / "Downloads", 2),
            (Path.home() / "Desktop", 1),
        ]

        jar_candidates = []
        zip_candidates = []

        for base_dir, max_depth in scan_roots:
            if not base_dir.exists():
                continue
            for root_str, dirs, files in os.walk(base_dir):
                rel_depth = len(Path(root_str).relative_to(base_dir).parts)
                if rel_depth >= max_depth:
                    dirs[:] = []
                for fn in files:
                    low = fn.lower()
                    if "sources" in low or "fabric-api" in low:
                        continue
                    fp = Path(root_str) / fn
                    if low.endswith(".jar") and ("pix" in low):
                        jar_candidates.append(fp)
                    elif low.endswith(".zip") and ("pix" in low) and ("jar" in low or "1.21" in low or "v1.8" in low or "v2." in low):
                        if fp.stat().st_size < 15_000_000:
                            zip_candidates.append(fp)

        # 1. Direkte .jar Dateien pruefen (via fabric.mod.json!)
        for jar in jar_candidates:
            try:
                raw = jar.read_bytes()
                vid = inspect_pix_jar_bytes(raw, jar.name)
                if vid and not self.get_stored_mod_jar(vid):
                    self._store_jar_bytes_for(vid, jar.name, raw)
                    found += 1
            except Exception:
                continue

        # 2. GitHub-Artefakt-.zip Dateien in Downloads durchsuchen & .jar automatisch extrahieren!
        for zpath in zip_candidates:
            try:
                with zipfile.ZipFile(zpath, "r") as zf:
                    for name in zf.namelist():
                        low = name.lower()
                        if low.endswith(".jar") and "sources" not in low and "fabric-api" not in low:
                            raw = zf.read(name)
                            inner_name = Path(name).name
                            vid = inspect_pix_jar_bytes(raw, zpath.name + " " + inner_name)
                            if vid and not self.get_stored_mod_jar(vid):
                                self._store_jar_bytes_for(vid, inner_name, raw)
                                found += 1
            except Exception:
                continue

        if found > 0:
            self.save_config()
        if not silent:
            self.refresh_ui()
            if found > 0:
                self.set_status(f"{found} Client-JAR(s) automatisch gefunden & eingebunden!", ok=True)
            else:
                self.set_status("Keine weiteren PixHack/PixClient JARs oder Artefakt-ZIPs gefunden.")
        return found

    def import_mod_jar(self) -> bool:
        vinfo = self.get_version_info(self.selected_id)
        path = filedialog.askopenfilename(
            title=f"Waehle eine .jar (oder GitHub Artefakt-.zip) fuer {vinfo['label']}",
            filetypes=[("Minecraft Mod JAR / ZIP", "*.jar *.zip"), ("Alle Dateien", "*.*")]
        )
        if not path:
            return False
        src = Path(path)
        if src.suffix.lower() == ".zip":
            try:
                with zipfile.ZipFile(src, "r") as zf:
                    jars = [n for n in zf.namelist() if n.lower().endswith(".jar") and "sources" not in n.lower()]
                    if not jars:
                        messagebox.showwarning("Keine JAR im ZIP", "In dieser ZIP-Datei wurde keine kompilierte .jar gefunden.")
                        return False
                    inner = jars[0]
                    self._store_jar_bytes_for(self.selected_id, Path(inner).name, zf.read(inner))
                    self.save_config()
                    self.refresh_ui()
                    self.set_status(f"{Path(inner).name} aus ZIP extrahiert & fuer {vinfo['label']} verknuepft!", ok=True)
                    return True
            except Exception as exc:
                messagebox.showerror("ZIP-Fehler", f"Konnte ZIP nicht oeffnen: {exc}")
                return False

        self._store_jar_for(self.selected_id, src)
        self.save_config()
        self.refresh_ui()
        self.set_status(f"{src.name} fuer {vinfo['label']} verknuepft!", ok=True)
        return True

    # ------------------------------------------------------------------
    # UI REFRESH
    # ------------------------------------------------------------------
    def _hover_version(self, vid: str, entering: bool):
        if vid == self.selected_id:
            return
        card_wrap, accent_bar, inner, top_row, lbl_name, _lbl_mc, lbl_sub = self.version_buttons[vid]
        bg_col = "#221140" if entering else CARD
        for w in (card_wrap, inner, top_row, lbl_name, lbl_sub):
            w.configure(bg=bg_col)

    def select_version(self, vid: str):
        self.selected_id = vid
        self.save_config()
        self.refresh_ui()
        self.draw_skin_stage()

    def get_instance_dir(self, vid: str) -> Path:
        return self.get_mc_dir() / "pixclient_instances" / vid

    def on_close_requested(self):
        """Spielt beim Schliessen optional die 3-Sekunden Cyber-Schliess-Animation ab."""
        if self._closing:
            try:
                self.root.destroy()
            except Exception:
                pass
            return
        self._closing = True
        self.save_config()

        if self.close_anim_var.get() and self.anim_enabled_var.get():
            try:
                if hasattr(self, "intro") and self.intro.active:
                    self.intro.finish()
                if hasattr(self, "setup_overlay") and self.setup_overlay is not None and self.setup_overlay.active:
                    self.setup_overlay.close()
                self.close_overlay = CinematicCloseOverlay(self, self._destroy_window_safe)
                self.close_overlay.start()
                return
            except Exception:
                pass
        self._destroy_window_safe()

    def _destroy_window_safe(self):
        try:
            self.root.destroy()
        except Exception:
            pass

    def _purge_old_launcher_licenses(self):
        """
        Entfernt automatisch alle Lizenzen, die zuvor ueber den alten Launcher-Button eingegeben wurden.
        Nur echte Lizenzen, die im Spiel per /code eingeloest wurden, bleiben bestehen.
        """
        old_lics = self.config.get("licenses")
        if not isinstance(old_lics, dict) or not old_lics:
            if "licenses" in self.config:
                self.config.pop("licenses", None)
                self.save_config()
            return

        # Sammle alle Tokens, die damals ueber den Launcher gespeichert wurden
        launcher_tokens = set()
        for entry in old_lics.values():
            if isinstance(entry, dict):
                tok = str(entry.get("token", "")).strip()
                if tok:
                    launcher_tokens.add(tok)

        # Loesche alle .dat Dateien in Instanzen, deren Token aus dem Launcher stammt
        for v in VERSIONS:
            cfg_dir = self.get_instance_dir(v["id"]) / "config"
            if not cfg_dir.exists():
                continue
            for fname in v["license_files"]:
                fp = cfg_dir / fname
                if not fp.exists():
                    continue
                try:
                    lines = fp.read_text(encoding="utf-8", errors="ignore").splitlines()
                    first_tok = lines[0].strip() if lines else ""
                    if first_tok in launcher_tokens:
                        fp.unlink(missing_ok=True)
                except Exception:
                    pass

        self.config.pop("licenses", None)
        self.save_config()

    def _parse_tier_from_token(self, token: str) -> str:
        t = (token or "").strip()
        if ":OWNER2:" in t or ":OWNER:" in t:
            return "OWNER"
        if ":ULTRA:" in t:
            return "ULTRA PASS"
        if ":PREMIUM:" in t or (t.startswith("1.8.0:") and len(t) > 20):
            return "PREMIUM"
        return "FREE"

    def detect_ingame_package(self, vinfo: dict):
        """
        Liest das im Spiel per /code freigeschaltete Paket aus der echten .dat Datei.
        Rueckgabe: (tier_code, display_text) — tier_code ist 'FREE', 'PREMIUM', 'ULTRA PASS' oder 'OWNER'.
        """
        dirs_to_check = [
            self.get_instance_dir(vinfo["id"]) / "config",
            self.get_mc_dir() / "config",
        ]
        for d in dirs_to_check:
            if not d.exists():
                continue
            for fname in vinfo["license_files"]:
                fp = d / fname
                if fp.exists():
                    try:
                        lines = fp.read_text(encoding="utf-8", errors="ignore").splitlines()
                        first_line = lines[0].strip() if lines else ""
                        tier = self._parse_tier_from_token(first_line)
                        if tier != "FREE":
                            act = ""
                            if len(lines) > 1 and lines[1].strip().startswith("ACTIVATED:"):
                                act = " • " + lines[1].strip()[len("ACTIVATED:"):].strip()
                            return tier, f"✔ Dein Paket: {tier} (im Spiel freigeschaltet{act})"
                    except Exception:
                        continue
        return "FREE", "FREE — Im Spiel per /code freischalten"

    def refresh_ui(self):
        if self.anim_enabled_var.get():
            self.anim_btn.configure(text="Animationen: AN", fg=MAGENTA)
        else:
            self.anim_btn.configure(text="Animationen: AUS", fg=MUTED)

        for v in VERSIONS:
            vid = v["id"]
            card_wrap, accent_bar, inner, top_row, lbl_name, _lbl_mc, lbl_sub = self.version_buttons[vid]
            bundled = self.get_bundled_mod_jar(vid)
            jar = self.get_stored_mod_jar(vid)
            is_sel = (vid == self.selected_id)
            bg_col = CARD_HOVER if is_sel else CARD
            border_col = v["accent"] if is_sel else BORDER_DIM
            card_wrap.configure(bg=bg_col, highlightbackground=border_col, highlightthickness=2 if is_sel else 1)
            accent_bar.configure(bg=v["accent"] if is_sel else BORDER_DIM)
            inner.configure(bg=bg_col)
            top_row.configure(bg=bg_col)
            lbl_name.configure(bg=bg_col, fg=TEXT)
            if bundled and jar == bundled:
                lbl_sub.configure(bg=bg_col, text="✔ Direkt integriert", fg=GREEN)
            elif jar:
                lbl_sub.configure(bg=bg_col, text=f"✔ Bereit ({jar.name})", fg=GREEN)
            else:
                lbl_sub.configure(bg=bg_col, text="• JAR / ZIP waehlen", fg=MUTED)

        cur_pose = self.skin_pose_var.get()
        for pk, b in self.pose_buttons.items():
            if pk == cur_pose:
                b.configure(bg=MAGENTA, fg="#ffffff")
            else:
                b.configure(bg=CARD, fg=MUTED)

        vinfo = self.get_version_info(self.selected_id)
        self.det_mc_badge.configure(text=f"MINECRAFT {vinfo['mc']}  •  FABRIC ALL-IN-ONE")
        self.det_title.configure(text=vinfo["label"], fg=vinfo["accent"])
        self.det_desc.configure(text=vinfo["desc"])

        for idx, chip in enumerate(self.highlight_labels):
            txt = vinfo["highlights"][idx] if idx < len(vinfo["highlights"]) else ""
            chip.configure(text=f"✦ {txt}")

        if self.has_bundled_fabric_for(vinfo["mc"]):
            self.fabric_auto_lbl.configure(text=f"✔ Fabric Loader & API fuer MC {vinfo['mc']} fest integriert", fg=GREEN)
        else:
            self.fabric_auto_lbl.configure(text=f"✔ Auto-Setup fuer MC {vinfo['mc']} beim Start", fg=CYAN)

        bundled = self.get_bundled_mod_jar(self.selected_id)
        mod_jar = self.get_stored_mod_jar(self.selected_id)
        if bundled and mod_jar == bundled:
            self.jar_status_lbl.configure(text=f"✔ Fest in der .exe integriert ({mod_jar.name})", fg=GREEN)
        elif mod_jar:
            self.jar_status_lbl.configure(text=f"✔ Bereit ({mod_jar.name})", fg=GREEN)
        else:
            self.jar_status_lbl.configure(text="Fehlt noch — klicke 'JAR / ZIP...'", fg=GOLD)

        # Echtes im Spiel eingeloestes Paket anzeigen!
        active_tier, lic_text = self.detect_ingame_package(vinfo)
        lic_col = (CYAN if active_tier in ("ULTRA PASS", "OWNER") else (GOLD if active_tier == "PREMIUM" else MUTED))
        self.lic_status_lbl.configure(text=lic_text, fg=lic_col)

        # Individualisierte PAKETE fuer genau die ausgewaehlte Version + Markierung des aktiven Pakets!
        self.pkg_title_lbl.configure(text=f"PAKETE — {vinfo['label'].upper()}")
        if active_tier != "FREE":
            self.pkg_sub_lbl.configure(text=f"★ AKTIVES PAKET: {active_tier}", fg=GREEN)
        elif vinfo.get("has_ultra", True):
            self.pkg_sub_lbl.configure(text=f"PixVault-{vinfo['mod_ver']}  •  Free / Premium / Ultra Pass", fg=CYAN)
        else:
            self.pkg_sub_lbl.configure(text=f"PixVault-{vinfo['mod_ver']}  •  Free & Premium (Ultra ab v2.0)", fg=GOLD)

        active_col_key = (
            "ultra" if active_tier in ("ULTRA PASS", "OWNER") and vinfo.get("has_ultra", True)
            else ("premium" if active_tier in ("PREMIUM", "OWNER") else "free")
        )
        pkgs = vinfo.get("packages", {})
        for ckey, (col_frame, top_strip, hdr_lbl, body_lbl, ccol) in self.pkg_col_widgets.items():
            items = pkgs.get(ckey, [])
            is_dim_ultra = (ckey == "ultra" and not vinfo.get("has_ultra", True))
            is_active_pkg = (ckey == active_col_key) and not is_dim_ultra
            bullet = "• " if is_dim_ultra else "✔ "
            body_lbl.configure(
                text="\n".join(f"{bullet}{it}" for it in items),
                fg=MUTED if is_dim_ultra else TEXT
            )
            base_hdr = "ULTRA PASS (ab v2.0)" if is_dim_ultra else ("ULTRA PASS" if ckey == "ultra" else ckey.upper())
            if is_active_pkg:
                tag = f"★ {active_tier}" if (active_tier == "OWNER" and ckey in ("ultra", "premium")) else "★ AKTIV"
                hdr_lbl.configure(text=f"{base_hdr}  [{tag}]", fg=ccol)
                col_frame.configure(highlightbackground=ccol, highlightthickness=2)
            else:
                hdr_lbl.configure(text=base_hdr, fg=MUTED if is_dim_ultra else ccol)
                col_frame.configure(highlightbackground=BORDER_DIM, highlightthickness=1)
            top_strip.configure(bg=BORDER_DIM if is_dim_ultra else ccol)

        if not self._launching:
            self.play_btn.set_text(f"▶  START  —  {vinfo['label'].upper()}")

    # ------------------------------------------------------------------
    # 1-KLICK START
    # ------------------------------------------------------------------
    def launch_selected(self):
        if self._launching:
            return
        vinfo = self.get_version_info(self.selected_id)

        if not self.get_stored_mod_jar(self.selected_id):
            self._import_local_jars(silent=True)
        if not self.get_stored_mod_jar(self.selected_id):
            if not self.import_mod_jar():
                self.set_status("Start abgebrochen: Bitte zuerst deine Client-.jar oder Artefakt-.zip waehlen.", error=True)
                return

        mc_dir = self.get_mc_dir()
        if not mc_dir.exists():
            messagebox.showerror(
                ".minecraft nicht gefunden",
                f"Der Ordner existiert nicht:\n{mc_dir}\n\nDu kannst den Pfad oben unter 'Einstellungen' anpassen."
            )
            return

        self._launching = True
        self.play_btn.set_busy(True, "RICHTE FABRIC LOADER EIN...", 0.25)
        self.set_status(f"Richte Fabric Loader fuer Minecraft {vinfo['mc']} ein...")

        def worker():
            try:
                fabric_id = self.ensure_fabric_loader_installed(vinfo)
                self.root.after(0, lambda: (
                    self.play_btn.set_busy(True, "KOPIERE FABRIC API & PIX CLIENT...", 0.60),
                    self.set_status(f"Fabric Loader '{fabric_id}' bereit — kopiere Client & Fabric API...")
                ))

                api_path, api_filename = self.ensure_fabric_api_jar(vinfo["mc"])

                inst_dir = self.get_instance_dir(vinfo["id"])
                mods_dir = inst_dir / "mods"
                cfg_dir = inst_dir / "config"
                mods_dir.mkdir(parents=True, exist_ok=True)
                cfg_dir.mkdir(parents=True, exist_ok=True)
                try:
                    (cfg_dir / "pixclient_launcher.dat").write_text(APP_VERSION, encoding="utf-8")
                except Exception:
                    pass

                mod_jar = self.get_stored_mod_jar(vinfo["id"])
                for old in mods_dir.glob("*.jar"):
                    low = old.name.lower()
                    if "pixhack" in low or "pixclient" in low or "fabric-api" in low or low.startswith("v1.") or low.startswith("v2."):
                        old.unlink(missing_ok=True)
                if mod_jar and mod_jar.exists():
                    out_mod_name = f"{vinfo['brand'].lower().replace(' ', '')}-{vinfo['id']}.jar"
                    shutil.copy2(mod_jar, mods_dir / out_mod_name)
                if api_path and api_path.exists():
                    shutil.copy2(api_path, mods_dir / api_filename)

                global_cfg = mc_dir / "config"
                if global_cfg.exists():
                    for lf in vinfo["license_files"]:
                        src_lic = global_cfg / lf
                        dst_lic = cfg_dir / lf
                        if src_lic.exists() and not dst_lic.exists():
                            shutil.copy2(src_lic, dst_lic)
                for shared_file in ("servers.dat", "options.txt"):
                    src_f = mc_dir / shared_file
                    dst_f = inst_dir / shared_file
                    if src_f.exists() and not dst_f.exists():
                        try:
                            shutil.copy2(src_f, dst_f)
                        except Exception:
                            pass

                self.root.after(0, lambda: (
                    self.play_btn.set_busy(True, "OEFFNE MINECRAFT LAUNCHER...", 0.88),
                    self.set_status("Trage Pix Client Profil & Logo im Minecraft Launcher ein...")
                ))
                self.update_all_launcher_profiles(mc_dir, vinfo, fabric_id, inst_dir)

                launched = self.start_minecraft_launcher()
                self.root.after(0, lambda: self._finish_launch(vinfo, fabric_id, api_path is not None, launched))
            except Exception as exc:
                self.root.after(0, lambda: self._fail_launch(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_launch(self, vinfo: dict, fabric_id: str, has_api: bool, launched: bool):
        self._launching = False
        self.play_btn.set_busy(False, f"▶  START  —  {vinfo['label'].upper()}", 0.0)
        self.refresh_ui()
        api_note = "inkl. Fabric API" if has_api else "ohne Fabric API (offline)"
        if launched:
            self.set_status(
                f"Minecraft Launcher gestartet! Waehle '{vinfo['label']} [MC {vinfo['mc']}]' ({api_note}) und klicke auf Spielen.",
                ok=True
            )
            if self.auto_minimize_var.get():
                try:
                    self.root.after(700, self.root.iconify)
                except Exception:
                    pass
        else:
            self.set_status(f"Profil '{vinfo['label']}' fertig ({fabric_id}) — bitte Minecraft Launcher starten.", ok=True)
            messagebox.showinfo(
                "Bereit zum Spielen",
                f"{vinfo['label']} ({fabric_id}) wurde vollstaendig eingerichtet!\n\n"
                f"Oeffne jetzt den Minecraft Launcher und waehle '{vinfo['label']} [MC {vinfo['mc']}]'."
            )

    def _fail_launch(self, err_msg: str):
        self._launching = False
        vinfo = self.get_version_info(self.selected_id)
        self.play_btn.set_busy(False, f"▶  START  —  {vinfo['label'].upper()}", 0.0)
        self.set_status(f"Fehler beim Einrichten: {err_msg}", error=True)
        messagebox.showerror("Start-Fehler", f"Konnte Fabric / Profil nicht einrichten:\n\n{err_msg}")

    def _get_mc_profile_icon_data_uri(self) -> str:
        for rel in ("assets/mc_profile_icon.png", "assets/logo_card.png", "assets/icons/icon_64.png"):
            p = resource_path(rel)
            if p.exists():
                try:
                    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
                    return f"data:image/png;base64,{b64}"
                except Exception:
                    pass
        return "Amethyst_Block"

    def update_all_launcher_profiles(self, mc_dir: Path, vinfo: dict, fabric_id: str, inst_dir: Path):
        candidates = [
            mc_dir / "launcher_profiles.json",
            mc_dir / "launcher_profiles_microsoft_store.json",
        ]
        ram_gb = int(self.ram_var.get())
        profile_key = f"pixclient_{vinfo['id'].replace('.', '_')}"
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        icon_uri = self._get_mc_profile_icon_data_uri()
        jvm_extra = f" {FPS_BOOST_FLAGS}" if self.fps_boost_var.get() else ""

        for pf in candidates:
            if not pf.exists():
                continue
            backup = pf.with_suffix(".pixclient.bak")
            if not backup.exists():
                try:
                    shutil.copy2(pf, backup)
                except Exception:
                    pass
            try:
                data = json.loads(pf.read_text(encoding="utf-8"))
            except Exception:
                continue

            profiles = data.setdefault("profiles", {})
            profiles[profile_key] = {
                "name": f"{vinfo['label']} [MC {vinfo['mc']}]",
                "type": "custom",
                "created": profiles.get(profile_key, {}).get("created", now_iso),
                "lastUsed": now_iso,
                "icon": icon_uri,
                "lastVersionId": fabric_id,
                "gameDir": str(inst_dir),
                "javaArgs": f"-Xmx{ram_gb}G -Xms{min(ram_gb, 2)}G -Dpixclient.launcher.version={APP_VERSION}{jvm_extra}",
            }
            if "selectedProfile" in data:
                data["selectedProfile"] = profile_key
            pf.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def start_minecraft_launcher(self) -> bool:
        custom = self.custom_launcher_var.get().strip()
        if custom and Path(custom).exists():
            try:
                subprocess.Popen([custom], close_fds=True)
                return True
            except Exception:
                pass

        if sys.platform == "win32":
            candidates = [
                Path(r"C:\XboxGames\Minecraft Launcher\Content\Minecraft.exe"),
                Path(r"C:\Program Files (x86)\Minecraft Launcher\MinecraftLauncher.exe"),
                Path(r"C:\Program Files\Minecraft Launcher\MinecraftLauncher.exe"),
            ]
            for c in candidates:
                if c.exists():
                    try:
                        subprocess.Popen([str(c)], close_fds=True)
                        return True
                    except Exception:
                        pass
            try:
                subprocess.Popen(
                    ["explorer.exe", r"shell:AppsFolder\Microsoft.4297127D64EC6_8wekyb3d8bbwe!Minecraft"],
                    close_fds=True
                )
                return True
            except Exception:
                return False
        return False

    # ------------------------------------------------------------------
    # ORDNER & KOMPAKTES 2-SPALTEN EINSTELLUNGSFENSTER (KEIN SCROLLEN NOETIG, SPEICHERN IMMER FIX!)
    # ------------------------------------------------------------------
    def open_current_instance_dir(self):
        d = self.get_instance_dir(self.selected_id)
        d.mkdir(parents=True, exist_ok=True)
        self.open_folder(d)

    def open_folder(self, path: Path):
        path.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform == "win32":
                os.startfile(str(path))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except Exception as e:
            self.set_status(f"Ordner konnte nicht geoeffnet werden: {e}", error=True)

    def open_settings_dialog(self):
        win = tk.Toplevel(self.root)
        win.title(f"Pix Client Launcher {APP_VERSION} — Einstellungen")
        win.geometry("880x475")
        win.minsize(780, 440)
        win.configure(bg=PANEL)
        win.transient(self.root)
        win.grab_set()

        prev_theme = self.theme_var.get()

        def reset_first_run():
            self.first_run_completed = False
            self.save_config()
            win.destroy()
            self.setup_overlay = FirstRunSetupOverlay(self, self._on_first_run_confirmed)
            self.setup_overlay.start()

        def save_and_close():
            theme_changed = (self.theme_var.get() != prev_theme)
            self.save_config()
            win.destroy()
            if theme_changed:
                self.rebuild_ui()
                t_name = THEMES.get(self.theme_var.get(), {}).get("name", self.theme_var.get())
                self.set_status(f"Einstellungen gespeichert — Design gewechselt zu: {t_name}", ok=True)
            else:
                self.refresh_ui()
                self.set_status("Einstellungen gespeichert.", ok=True)

        # WICHTIG: Untere Button-Leiste ZUERST mit side="bottom" packen!
        # Dadurch bleibt der SPEICHERN-Button bei JEDER Fenstergroesse & Windows-Skalierung 100% sichtbar!
        footer_sep = tk.Frame(win, bg=BORDER, height=2)
        footer_sep.pack(fill="x", side="bottom")
        footer = tk.Frame(win, bg=SUB_CARD, height=58)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        self.make_btn(footer, "Mod-Tresor", lambda: self.open_folder(self.vault_dir), bg=CARD, fg=CYAN).pack(side="left", padx=(14, 6), pady=12)
        self.make_btn(footer, "Ersteinrichtung neu", reset_first_run, bg=CARD, fg=MAGENTA).pack(side="left", padx=4, pady=12)
        self.make_btn(footer, "✔  SPEICHERN", save_and_close, bg=GREEN, fg="#06190f").pack(side="right", padx=(6, 14), pady=12)
        self.make_btn(footer, "Abbrechen", win.destroy, bg=CARD, fg=MUTED).pack(side="right", padx=4, pady=12)

        # 2-Spalten-Raster fuer alle Optionen (kompakt, passt ohne Scrollen auf jeden Bildschirm!)
        grid = tk.Frame(win, bg=PANEL)
        grid.pack(fill="both", expand=True, padx=14, pady=12)
        grid.grid_columnconfigure(0, weight=1, uniform="setcol")
        grid.grid_columnconfigure(1, weight=1, uniform="setcol")
        grid.grid_rowconfigure(0, weight=1)

        left_col = tk.Frame(grid, bg=PANEL)
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        right_col = tk.Frame(grid, bg=PANEL)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        # --- LINKE SPALTE: Design + Start-/Schliess-Animation ---
        theme_box = tk.Frame(left_col, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        theme_box.pack(fill="x", pady=(0, 8))
        tk.Label(theme_box, text="Design & Farbschema (Dark Modus / Hell / Neon):", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(8, 4))
        t_grid = tk.Frame(theme_box, bg=CARD)
        t_grid.pack(fill="x", padx=8, pady=(0, 8))
        for idx, (tkey, tdata) in enumerate(THEMES.items()):
            tk.Radiobutton(
                t_grid, text=tdata["name"], variable=self.theme_var, value=tkey,
                bg=CARD, fg=TEXT, selectcolor=INPUT_BG,
                activebackground=CARD, activeforeground=ACCENT,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).grid(row=idx // 2, column=idx % 2, sticky="w", padx=6, pady=2)

        intro_box = tk.Frame(left_col, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        intro_box.pack(fill="both", expand=True)
        tk.Label(intro_box, text="Start- & Schliess-Animation:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(8, 4))

        intro_options = [
            ("default", "Standard: 1. Mal 30s Intro, ab 2. Mal 6s Intro", CYAN),
            ("always_30s", "Immer 30-Sekunden Epic-Intro beim Oeffnen", MAGENTA),
            ("none", "Gar kein Intro beim Oeffnen", MUTED),
        ]
        for val, label, col in intro_options:
            tk.Radiobutton(
                intro_box, text=label, variable=self.intro_mode_var, value=val,
                bg=CARD, fg=col, selectcolor=INPUT_BG,
                activebackground=CARD, activeforeground=col,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(anchor="w", padx=12, pady=2)

        tk.Frame(intro_box, bg=BORDER_DIM, height=1).pack(fill="x", padx=12, pady=6)
        tk.Checkbutton(
            intro_box,
            text="3-Sekunden Cyber Schliess-Animation beim Beenden",
            variable=self.close_anim_var,
            bg=CARD, fg=GOLD, selectcolor=INPUT_BG,
            activebackground=CARD, activeforeground=GOLD,
            font=("Segoe UI", 8, "bold"), cursor="hand2"
        ).pack(anchor="w", padx=12, pady=(0, 8))

        # --- RECHTE SPALTE: RAM, Performance & Pfade ---
        perf_box = tk.Frame(right_col, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        perf_box.pack(fill="x", pady=(0, 8))
        tk.Label(perf_box, text="Performance, RAM & Komfort:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(8, 4))

        ram_row = tk.Frame(perf_box, bg=CARD)
        ram_row.pack(fill="x", padx=10, pady=(0, 6))
        tk.Label(ram_row, text="RAM:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(2, 6))
        for gb in (2, 4, 6, 8, 12, 16):
            tk.Radiobutton(
                ram_row, text=f"{gb}G", variable=self.ram_var, value=gb,
                bg=CARD, fg=CYAN, selectcolor=INPUT_BG,
                activebackground=CARD, activeforeground=CYAN,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(side="left", padx=2)

        for var, txt in (
            (self.fps_boost_var, "FPS-Boost JVM-Flags aktivieren"),
            (self.auto_minimize_var, "Launcher nach Minecraft-Start minimieren"),
            (self.auto_rotate_3d_var, "3D-Skin auf der Buehne automatisch drehen"),
        ):
            tk.Checkbutton(
                perf_box, text=txt, variable=var,
                bg=CARD, fg=TEXT, selectcolor=INPUT_BG,
                activebackground=CARD, activeforeground=TEXT,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(anchor="w", padx=12, pady=2)
        tk.Frame(perf_box, bg=CARD, height=6).pack()

        path_box = tk.Frame(right_col, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        path_box.pack(fill="both", expand=True)
        tk.Label(path_box, text=".minecraft Ordner:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(8, 2))
        r1 = tk.Frame(path_box, bg=CARD)
        r1.pack(fill="x", padx=12, pady=(0, 8))
        tk.Entry(r1, textvariable=self.mc_dir_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat").pack(side="left", fill="x", expand=True, ipady=4)
        self.make_btn(r1, "Waehlen...", lambda: self.pick_dir(self.mc_dir_var), bg=SUB_CARD, fg=TEXT).pack(side="left", padx=(6, 0))

        tk.Label(path_box, text="Eigener Launcher .exe (optional, leer = Offizieller Launcher):", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(2, 2))
        r2 = tk.Frame(path_box, bg=CARD)
        r2.pack(fill="x", padx=12, pady=(0, 8))
        tk.Entry(r2, textvariable=self.custom_launcher_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat").pack(side="left", fill="x", expand=True, ipady=4)
        self.make_btn(r2, "Waehlen...", lambda: self.pick_exe(self.custom_launcher_var), bg=SUB_CARD, fg=TEXT).pack(side="left", padx=(6, 0))

    def pick_dir(self, var: tk.StringVar):
        d = filedialog.askdirectory(initialdir=var.get() or str(Path.home()))
        if d:
            var.set(d)

    def pick_exe(self, var: tk.StringVar):
        f = filedialog.askopenfilename(filetypes=[("Windows Programm", "*.exe"), ("Alle Dateien", "*.*")])
        if f:
            var.set(f)

def main():
    init_windows_hidpi_and_appid()
    root = tk.Tk()
    PixClientLauncherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
