"""Font manifest: downloaded on demand from the termux-styling project."""
from __future__ import annotations

_BASE = "https://raw.githubusercontent.com/termux/termux-styling/master/app/src/main/assets/fonts"

_NAMES = [
    "Anonymous-Pro", "DejaVu-Sans-Mono", "Fantasque-Sans-Mono", "Fira-Code",
    "Fira-Mono", "Go-Mono", "Hack", "Hermit", "Inconsolata", "Iosevka",
    "Liberation-Mono", "Meslo", "Monofur", "Monoid", "OpenDyslexic",
    "Roboto-Mono", "Source-Code-Pro", "Terminus", "Ubuntu-Mono", "Victor-Mono",
]

FONTS = [
    {"name": n, "file": f"{n}.ttf", "url": f"{_BASE}/{n}.ttf", "sha256": None}
    for n in _NAMES
]

def get_font(name: str):
    key = name.strip().lower().replace(" ", "-").replace("_", "-")
    for f in FONTS:
        if f["name"].lower() == key:
            return f
    for f in FONTS:
        if key in f["name"].lower():
            return f
    return None
