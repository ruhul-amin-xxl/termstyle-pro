"""Built-in color themes for TermStyle Pro (original palettes / well-known schemes)."""
from __future__ import annotations
import re

HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

def _lighten(hex_color: str, amount: float = 0.22) -> str:
    r, g, b = (int(hex_color[i:i+2], 16) for i in (1, 3, 5))
    r = round(r + (255 - r) * amount); g = round(g + (255 - g) * amount); b = round(b + (255 - b) * amount)
    return f"#{r:02x}{g:02x}{b:02x}"

def luminance(hex_color: str) -> float:
    r, g, b = (int(hex_color[i:i+2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

# name, background, foreground, [black, red, green, yellow, blue, magenta, cyan, white]
_RAW = [
 ("Dracula","#282a36","#f8f8f2",["#21222c","#ff5555","#50fa7b","#f1fa8c","#bd93f9","#ff79c6","#8be9fd","#f8f8f2"]),
 ("Nord","#2e3440","#d8dee9",["#3b4252","#bf616a","#a3be8c","#ebcb8b","#81a1c1","#b48ead","#88c0d0","#e5e9f0"]),
 ("Solarized Dark","#002b36","#839496",["#073642","#dc322f","#859900","#b58900","#268bd2","#d33682","#2aa198","#eee8d5"]),
 ("Solarized Light","#fdf6e3","#657b83",["#073642","#dc322f","#859900","#b58900","#268bd2","#d33682","#2aa198","#93a1a1"]),
 ("Gruvbox Dark","#282828","#ebdbb2",["#282828","#cc241d","#98971a","#d79921","#458588","#b16286","#689d6a","#a89984"]),
 ("Gruvbox Light","#fbf1c7","#3c3836",["#fbf1c7","#cc241d","#98971a","#d79921","#458588","#b16286","#689d6a","#7c6f64"]),
 ("Tokyo Night","#1a1b26","#c0caf5",["#15161e","#f7768e","#9ece6a","#e0af68","#7aa2f7","#bb9af7","#7dcfff","#a9b1d6"]),
 ("Tokyo Day","#e1e2e7","#3760bf",["#b4b5b9","#f52a65","#587539","#8c6c3e","#2e7de9","#9854f1","#007197","#6172b0"]),
 ("Catppuccin Mocha","#1e1e2e","#cdd6f4",["#45475a","#f38ba8","#a6e3a1","#f9e2af","#89b4fa","#f5c2e7","#94e2d5","#bac2de"]),
 ("Catppuccin Latte","#eff1f5","#4c4f69",["#5c5f77","#d20f39","#40a02b","#df8e1d","#1e66f5","#ea76cb","#179299","#acb0be"]),
 ("Catppuccin Frappe","#303446","#c6d0f5",["#51576d","#e78284","#a6d189","#e5c890","#8caaee","#f4b8e4","#81c8be","#b5bfe2"]),
 ("Catppuccin Macchiato","#24273a","#cad3f5",["#494d64","#ed8796","#a6da95","#eed49f","#8aadf4","#f5bde6","#8bd5ca","#b8c0e0"]),
 ("One Dark","#282c34","#abb2bf",["#282c34","#e06c75","#98c379","#e5c07b","#61afef","#c678dd","#56b6c2","#abb2bf"]),
 ("One Light","#fafafa","#383a42",["#383a42","#e45649","#50a14f","#c18401","#4078f2","#a626a4","#0184bc","#a0a1a7"]),
 ("Monokai","#272822","#f8f8f2",["#272822","#f92672","#a6e22e","#f4bf75","#66d9ef","#ae81ff","#a1efe4","#f8f8f2"]),
 ("Ayu Dark","#0b0e14","#bfbdb6",["#01060e","#ea6c73","#91b362","#f9af4f","#53bdfa","#fae994","#90e1c6","#c7c7c7"]),
 ("Ayu Light","#fafafa","#5c6773",["#5c6773","#f07171","#86b300","#f2ae49","#399ee6","#a37acc","#4cbf99","#828c99"]),
 ("Material Ocean","#0f111a","#8f93a2",["#1a1c25","#ff5370","#c3e88d","#ffcb6b","#82aaff","#c792ea","#89ddff","#eeffff"]),
 ("Material Palenight","#292d3e","#a6accd",["#292d3e","#f07178","#c3e88d","#ffcb6b","#82aaff","#c792ea","#89ddff","#d0d0d0"]),
 ("Night Owl","#011627","#d6deeb",["#011627","#ef5350","#22da6e","#addb67","#82aaff","#c792ea","#21c7a8","#ffffff"]),
 ("Synthwave 84","#262335","#f92aad",["#241b2f","#fe4450","#72f1b8","#fede5d","#36f9f6","#ff7edb","#f97e72","#ffffff"]),
 ("Cyberpunk Neon","#0d0221","#00ff9f",["#0d0221","#ff2975","#00ff9f","#f5d300","#00c2ff","#b967ff","#05ffa1","#ffffff"]),
 ("Hacker Green","#000000","#00ff41",["#000000","#ff003c","#00ff41","#ccff00","#008f11","#00b386","#00e5ff","#d0ffd0"]),
 ("Amber CRT","#1a1000","#ffb000",["#1a1000","#ff5500","#ffb000","#ffd700","#cc8800","#ff7700","#ffcc66","#ffe6b3"]),
 ("Rose Pine","#191724","#e0def4",["#26233a","#eb6f92","#31748f","#f6c177","#9ccfd8","#c4a7e7","#ebbcba","#e0def4"]),
 ("Rose Pine Dawn","#faf4ed","#575279",["#f2e9e1","#b4637a","#286983","#ea9d34","#56949f","#907aa9","#d7827e","#575279"]),
 ("Everforest Dark","#2d353b","#d3c6aa",["#343f44","#e67e80","#a7c080","#dbbc7f","#7fbbb3","#d699b6","#83c092","#d3c6aa"]),
 ("Everforest Light","#fdf6e3","#5c6a72",["#efebd4","#f85552","#8da101","#dfa000","#3a94c5","#df69ba","#35a77c","#5c6a72"]),
 ("Kanagawa","#1f1f28","#dcd7ba",["#16161d","#c34043","#76946a","#c0a36e","#7e9cd8","#957fb8","#6a9589","#c8c093"]),
 ("Oxocarbon","#161616","#f2f4f8",["#262626","#ee5396","#42be65","#ffe97b","#33b1ff","#ff7eb6","#3ddbd9","#dde1e6"]),
 ("Github Dark","#0d1117","#c9d1d9",["#484f58","#ff7b72","#3fb950","#d29922","#58a6ff","#bc8cff","#39c5cf","#b1bac4"]),
 ("Github Light","#ffffff","#24292f",["#24292f","#cf222e","#116329","#4d2d00","#0969da","#8250df","#1b7c83","#6e7781"]),
 ("Ubuntu","#300a24","#eeeeec",["#2e3436","#cc0000","#4e9a06","#c4a000","#3465a4","#75507b","#06989a","#d3d7cf"]),
 ("Arch Blue","#0c141f","#c7d5e0",["#0c141f","#e06c75","#98c379","#e5c07b","#1793d1","#c678dd","#56b6c2","#ffffff"]),
 ("Dracula Pro","#22212c","#f8f8f2",["#17161d","#ff9580","#8aff80","#ffff80","#9580ff","#ff80bf","#80ffea","#f8f8f2"]),
 ("Cobalt2","#193549","#ffffff",["#193549","#ff628c","#3ad900","#ffc600","#0088ff","#fb94ff","#80fcff","#ffffff"]),
 ("Palenight","#292d3e","#959dcb",["#292d3e","#f07178","#c3e88d","#ffcb6b","#82aaff","#c792ea","#89ddff","#ffffff"]),
 ("Snazzy","#282a36","#eff0eb",["#282a36","#ff5c57","#5af78e","#f3f99d","#57c7ff","#ff6ac1","#9aedfe","#f1f1f0"]),
 ("Base16 Default Dark","#181818","#d8d8d8",["#181818","#ab4642","#a1b56c","#f7ca88","#7cafc2","#ba8baf","#86c1b9","#d8d8d8"]),
 ("Base16 Default Light","#f8f8f8","#383838",["#383838","#ab4642","#a1b56c","#f7ca88","#7cafc2","#ba8baf","#86c1b9","#b8b8b8"]),
 ("Tomorrow Night","#1d1f21","#c5c8c6",["#1d1f21","#cc6666","#b5bd68","#f0c674","#81a2be","#b294bb","#8abeb7","#c5c8c6"]),
 ("Tomorrow","#ffffff","#4d4d4c",["#4d4d4c","#c82829","#718c00","#eab700","#4271ae","#8959a8","#3e999f","#d6d6d6"]),
 ("Zenburn","#3f3f3f","#dcdccc",["#3f3f3f","#cc9393","#7f9f7f","#f0dfaf","#8cd0d3","#dc8cc3","#93e0e3","#dcdccc"]),
 ("Iceberg","#161821","#c6c8d1",["#161821","#e27878","#b4be82","#e2a478","#84a0c6","#a093c7","#89b8c2","#c6c8d1"]),
 ("Moonlight","#212337","#c8d3f5",["#212337","#ff757f","#c3e88d","#ffc777","#82aaff","#c099ff","#86e1fc","#c8d3f5"]),
 ("Vesper","#101010","#ffffff",["#101010","#f5a191","#90b99f","#e6b99d","#aca1cf","#e29eca","#ea83a5","#ffffff"]),
]

def _make(name, bg, fg, colors):
    bright = [_lighten(c, 0.18 if i else 0.35) for i, c in enumerate(colors)]
    return {
        "name": name, "background": bg, "foreground": fg, "cursor": colors[4],
        "colors": colors + bright,
        "mode": "light" if luminance(bg) > 0.55 else "dark",
    }

THEMES = {t["name"].lower(): t for t in (_make(*r) for r in _RAW)}

def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")

def get_theme(name: str):
    key = name.strip().lower()
    if key in THEMES:
        return THEMES[key]
    for t in THEMES.values():
        if slugify(t["name"]) == slugify(name):
            return t
    return None

def validate_theme(theme: dict) -> list[str]:
    errors = []
    for field in ("name", "background", "foreground", "cursor"):
        if not theme.get(field):
            errors.append(f"missing {field}")
    for field in ("background", "foreground", "cursor"):
        if theme.get(field) and not HEX_RE.match(str(theme[field])):
            errors.append(f"{field} must be #rrggbb")
    colors = theme.get("colors") or []
    if len(colors) != 16:
        errors.append("colors must contain exactly 16 entries")
    for c in colors:
        if not HEX_RE.match(str(c)):
            errors.append(f"invalid color {c!r}")
    return errors

def theme_from_palette(name: str, palette: list[str]) -> dict:
    """Build a theme from 4+ hex colors: bg, fg, accent, then ANSI colors."""
    if len(palette) < 4:
        raise ValueError("need at least 4 colors: background foreground accent color...")
    for c in palette:
        if not HEX_RE.match(c):
            raise ValueError(f"invalid hex color: {c}")
    bg, fg, accent = palette[0], palette[1], palette[2]
    rest = palette[3:]
    base = [bg] + (rest * 8)[:7]
    theme = _make(name, bg, fg, base)
    theme["cursor"] = accent
    return theme

# --- v2 expansion: 40 more themes (total 86) ---
_EXTRA = [
 ("Ayu Mirage","#1f2430","#cbccc6",["#191e2a","#f28779","#bae67e","#ffd580","#73d0ff","#d4bfff","#95e6cb","#cbccc6"]),
 ("Bluloco Dark","#282c34","#abb2bf",["#282c34","#e06c75","#98c379","#e5c07b","#61afef","#c678dd","#56b6c2","#abb2bf"]),
 ("Bluloco Light","#f9f9f9","#383a42",["#383a42","#e45649","#50a14f","#c18401","#4078f2","#a626a4","#0184bc","#a0a1a7"]),
 ("Challenger Deep","#1e1c31","#cbe3e7",["#100e23","#ff8080","#95ffa4","#ffe9aa","#91ddff","#c991e1","#aaffe4","#cbe3e7"]),
 ("City Lights","#1d252c","#a0b3c5",["#1d252c","#d95468","#8bd49c","#ebbf83","#539afc","#b62d65","#70e1e8","#a0b3c5"]),
 ("Darktooth","#282828","#fdf4c1",["#1d2021","#fb4934","#b8bb26","#fabd2f","#83a598","#d3869b","#8ec07c","#ebdbb2"]),
 ("Doom One","#282c34","#bbc2cf",["#1b2229","#ff6c6b","#98be65","#ecbe7b","#51afef","#c678dd","#46d9ff","#bbc2cf"]),
 ("Dracula Alucard","#fffbeb","#1f1f1f",["#f5f0e6","#cb3a2a","#14710a","#846e15","#644ac9","#a3144d","#036a96","#6c664b"]),
 ("Edge Dark","#2c2e34","#c5cdd9",["#2c2e34","#ec7279","#a0c980","#deb974","#6cb6eb","#d38aea","#5dbbc1","#c5cdd9"]),
 ("Edge Light","#fafafa","#4b505b",["#e8e8e8","#d05858","#608e32","#be7e05","#5079bf","#b05ccc","#398eac","#4b505b"]),
 ("Embark","#1e1c31","#cbe3e7",["#100e23","#f48fb1","#a1efd3","#ffe6b3","#91ddff","#d4bfff","#87dfeb","#cbe3e7"]),
 ("Fairyfloss","#5a5475","#f8f8f2",["#4a4465","#ffb8d1","#c2ffdf","#ffea00","#b8d7ff","#e6b3ff","#ae81ff","#f8f8f2"]),
 ("Flexoki Dark","#100f0f","#cecdc3",["#282726","#d14d41","#879a39","#d0a215","#4385be","#ce5d97","#3aa99f","#cecdc3"]),
 ("Flexoki Light","#fffcf0","#100f0f",["#e6e4d9","#af3029","#66800b","#ad8301","#205ea6","#a02f6f","#24837b","#6f6e69"]),
 ("Horizon","#1c1e26","#cbced0",["#16161c","#e95678","#29d398","#fab795","#26bbd9","#ee64ac","#59e1e3","#cbced0"]),
 ("Horizon Bright","#fdf0ed","#1c1e26",["#f9e6e0","#e95678","#29d398","#f09383","#26bbd9","#ee64ac","#59e1e3","#6c6f93"]),
 ("Jellybeans","#151515","#e8e8d3",["#151515","#cf6a4c","#99ad6a","#d8ad4c","#597bc5","#a037b0","#71b9f8","#e8e8d3"]),
 ("Laserwave","#27212e","#ffffff",["#27212e","#ff5874","#74dfc4","#ffcc8a","#40b4c4","#b381c5","#64e1cc","#ffffff"]),
 ("Material Darker","#212121","#eeffff",["#212121","#f07178","#c3e88d","#ffcb6b","#82aaff","#c792ea","#89ddff","#eeffff"]),
 ("Material Lighter","#fafafa","#90a4ae",["#fafafa","#e53935","#91b859","#f6a434","#6182b8","#7c4dff","#39adb5","#90a4ae"]),
 ("Melange Dark","#292522","#ece1d7",["#34302c","#d47766","#85b695","#ebc06d","#a3a9ce","#cf9bc2","#89b3b6","#ece1d7"]),
 ("Melange Light","#f1f1f1","#54433a",["#e9e1db","#bf0021","#3a684a","#a06d00","#465aa4","#904180","#3d6568","#54433a"]),
 ("Modus Vivendi","#000000","#ffffff",["#1e1e1e","#ff5f59","#44bc44","#d0bc00","#2fafff","#feacd0","#00d3d0","#ffffff"]),
 ("Modus Operandi","#ffffff","#000000",["#f0f0f0","#a60000","#006800","#6f5500","#0031a9","#721045","#005e8b","#000000"]),
 ("Nightfox","#192330","#cdcecf",["#393b44","#c94f6d","#81b29a","#dbc074","#719cd6","#9d79d6","#63cdcf","#dfdfe0"]),
 ("Dayfox","#f6f2ee","#3d2b5a",["#e7d2be","#a5222f","#396847","#ac5402","#2848a9","#6e33ce","#287980","#3d2b5a"]),
 ("Dawnfox","#faf4ed","#575279",["#f2e9e1","#b4637a","#618774","#ea9d34","#286983","#907aa9","#56949f","#575279"]),
 ("Duskfox","#232136","#e0def4",["#393552","#eb6f92","#a3be8c","#f6c177","#569fba","#c4a7e7","#9ccfd8","#e0def4"]),
 ("Nordic","#242933","#d8dee9",["#3b4252","#bf616a","#a3be8c","#ebcb8b","#81a1c1","#b48ead","#88c0d0","#e5e9f0"]),
 ("Onenord","#2e3440","#d8dee9",["#3b4252","#bf616a","#a3be8c","#ebcb8b","#81a1c1","#b48ead","#88c0d0","#e5e9f0"]),
 ("Papercolor Dark","#1c1c1c","#d0d0d0",["#1c1c1c","#af005f","#5faf00","#d7af5f","#5fafd7","#8080d7","#d7875f","#d0d0d0"]),
 ("Papercolor Light","#eeeeee","#444444",["#eeeeee","#af0000","#008700","#5f8700","#0087af","#8700af","#005f87","#444444"]),
 ("Poimandres","#1b1e28","#a6accd",["#1b1e28","#d0679d","#5de4c7","#fffac2","#89ddff","#fcc5e9","#add7ff","#ffffff"]),
 ("Rasmus","#1a1a1a","#d1d1d1",["#333333","#ff968c","#87c38f","#e0c186","#81a2be","#b294bb","#8abeb7","#d1d1d1"]),
 ("Seoul256","#3a3a3a","#d0d0d0",["#4e4e4e","#d68787","#5f865f","#d8af5f","#85add4","#d7afaf","#87afaf","#d0d0d0"]),
 ("Sonokai","#2c2e34","#e2e2e3",["#33353f","#fc5d7c","#9ed072","#e7c664","#76cce0","#b39df3","#f39660","#e2e2e3"]),
 ("Srcery","#1c1b19","#fce8c3",["#1c1b19","#ef2f27","#519f50","#fbb829","#2c78bf","#e02c6d","#0aaeb3","#baa67f"]),
 ("Tender","#282828","#eeeeee",["#282828","#f43753","#c9d05c","#ffc24b","#b3deef","#d3b987","#73cef4","#eeeeee"]),
 ("Tokyonight Storm","#24283b","#c0caf5",["#1d202f","#f7768e","#9ece6a","#e0af68","#7aa2f7","#bb9af7","#7dcfff","#a9b1d6"]),
 ("Vscode Dark","#1e1e1e","#cccccc",["#000000","#cd3131","#0dbc79","#e5e510","#2472c8","#bc3fbc","#11a8cd","#e5e5e5"]),
 ("Vscode Light","#ffffff","#333333",["#000000","#cd3131","#00bc00","#949800","#0451a5","#bc05bc","#0598bc","#555555"]),
 ("Wombat","#242424","#f6f3e8",["#242424","#e5786d","#95e454","#cae682","#8ac6f2","#e7a0ff","#9cd8f7","#f6f3e8"]),
 ("Xcode Dark","#292a30","#dfdfe0",["#414453","#ff8170","#78c2b3","#d9c97c","#4eb0cc","#ff7ab2","#b281eb","#dfdfe0"]),
 ("Xcode Light","#ffffff","#262626",["#c7c7cc","#d12f1b","#3e8087","#78492a","#0f68a0","#ad3da4","#804fb8","#262626"]),
 ("Yoru","#0e1016","#cdd6f4",["#1a1d29","#f38ba8","#a6e3a1","#f9e2af","#89b4fa","#f5c2e7","#94e2d5","#bac2de"]),
]
for _r in _EXTRA:
    _t = _make(*_r)
    THEMES[_t["name"].lower()] = _t
