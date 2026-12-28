"""TermStyle Pro CLI."""
from __future__ import annotations
import argparse, json, random, shutil, sys
from pathlib import Path
from . import __version__
from .themes import THEMES, get_theme, validate_theme, theme_from_palette, slugify
from .fonts import FONTS, get_font
from . import core, extras

def all_themes() -> dict:
    merged = dict(THEMES)
    merged.update(core.custom_themes())
    return merged

def find_theme(name: str):
    return get_theme(name) or core.custom_themes().get(name.strip().lower()) or \
        next((t for t in core.custom_themes().values() if slugify(t["name"]) == slugify(name)), None)

def cmd_list(args) -> int:
    themes = sorted(all_themes().values(), key=lambda t: t["name"].lower())
    if args.mode:
        themes = [t for t in themes if t.get("mode") == args.mode]
    if args.search:
        q = args.search.lower()
        themes = [t for t in themes if q in t["name"].lower()]
    state = core.load_state()
    favs = set(state.get("favorites", []))
    if args.favorites:
        themes = [t for t in themes if t["name"] in favs]
    for t in themes:
        star = "*" if t["name"] in favs else " "
        cur = " (current)" if state.get("theme") == t["name"] else ""
        print(f"{star} {t['name']:<24} {t.get('mode','dark'):<5} {core.swatches(t)}{cur}")
    print(f"\n{len(themes)} theme(s)")
    return 0

def cmd_apply(args) -> int:
    theme = find_theme(args.theme)
    if not theme:
        print(f"Unknown theme: {args.theme}. Try: termstyle list", file=sys.stderr); return 1
    path = core.apply_theme(theme)
    print(core.preview_text(theme))
    print(f"Applied '{theme['name']}' -> {path}")
    if not shutil.which("termux-reload-settings"):
        print("Note: termux-reload-settings not found; restart Termux to see changes.")
    return 0

def cmd_preview(args) -> int:
    theme = find_theme(args.theme)
    if not theme:
        print(f"Unknown theme: {args.theme}", file=sys.stderr); return 1
    print(core.preview_text(theme))
    return 0

def cmd_random(args) -> int:
    themes = list(all_themes().values())
    if args.mode:
        themes = [t for t in themes if t.get("mode") == args.mode]
    theme = random.choice(themes)
    core.apply_theme(theme)
    print(core.preview_text(theme))
    print(f"Random theme applied: {theme['name']}")
    return 0

def cmd_favorite(args) -> int:
    theme = find_theme(args.theme)
    if not theme:
        print(f"Unknown theme: {args.theme}", file=sys.stderr); return 1
    state = core.load_state()
    favs = state.get("favorites", [])
    if theme["name"] in favs:
        favs.remove(theme["name"]); print(f"Removed favorite: {theme['name']}")
    else:
        favs.append(theme["name"]); print(f"Favorited: {theme['name']}")
    state["favorites"] = favs; core.save_state(state)
    return 0

def cmd_fonts(args) -> int:
    state = core.load_state()
    for f in FONTS:
        cached = bool(core.bundled_font_path(f)) or (core.cache_dir() / f["file"]).exists()
        cur = " (current)" if state.get("font") == f["name"] else ""
        print(f"{f['name']:<24} {'offline bundled' if core.bundled_font_path(f) else 'cached' if cached else 'download on apply'}{cur}")
    print(f"\n{len(FONTS)} font(s)")
    return 0

def cmd_font(args) -> int:
    font = get_font(args.font)
    if not font:
        print(f"Unknown font: {args.font}. Try: termstyle fonts", file=sys.stderr); return 1
    try:
        path = core.resolve_font(font)
    except Exception as exc:
        print(f"Font unavailable: {exc}", file=sys.stderr); return 1
    core.apply_font_file(path, font["name"])
    src = "bundled offline" if core.bundled_font_path(font) else f"cached at {path}"
    print(f"Applied font '{font['name']}' ({src})")
    print("Sample: 0O 1lI {}[]() -> != >=  The quick brown fox 0123456789")
    return 0

def cmd_restore(args) -> int:
    restored = core.restore_originals()
    state = core.load_state(); state.pop("theme", None); state.pop("font", None); core.save_state(state)
    print("Restored original: " + (", ".join(restored) if restored else "nothing to restore"))
    return 0

def cmd_export(args) -> int:
    theme = find_theme(args.theme)
    if not theme:
        print(f"Unknown theme: {args.theme}", file=sys.stderr); return 1
    out = Path(args.output or f"{slugify(theme['name'])}.json")
    out.write_text(json.dumps(theme, indent=2) + "\n")
    print(f"Exported '{theme['name']}' -> {out}")
    return 0

def cmd_import(args) -> int:
    try:
        theme = json.loads(Path(args.file).read_text())
    except Exception as exc:
        print(f"Cannot read theme file: {exc}", file=sys.stderr); return 1
    errors = validate_theme(theme)
    if errors:
        print("Invalid theme: " + "; ".join(errors), file=sys.stderr); return 1
    theme.setdefault("mode", "dark")
    core.save_custom_theme(theme)
    print(f"Imported custom theme '{theme['name']}'. Apply with: termstyle apply \"{theme['name']}\"")
    return 0

def cmd_create(args) -> int:
    try:
        theme = theme_from_palette(args.name, args.colors)
    except ValueError as exc:
        print(str(exc), file=sys.stderr); return 1
    core.save_custom_theme(theme)
    print(core.preview_text(theme))
    print(f"Created custom theme '{theme['name']}'. Apply with: termstyle apply \"{theme['name']}\"")
    return 0

def cmd_doctor(args) -> int:
    checks = []
    checks.append(("Python", sys.version.split()[0], True))
    checks.append(("Home", str(core.home()), core.home().exists()))
    checks.append(("Termux dir", str(core.termux_dir()), True))
    checks.append(("termux-reload-settings", shutil.which("termux-reload-settings") or "not found (restart Termux after apply)", bool(shutil.which("termux-reload-settings"))))
    checks.append(("Built-in themes", str(len(THEMES)), len(THEMES) >= 80))
    checks.append(("Custom themes", str(len(core.custom_themes())), True))
    checks.append(("Fonts in manifest", str(len(FONTS)), len(FONTS) >= 10))
    cached = list(core.cache_dir().glob("*.ttf")) if core.cache_dir().exists() else []
    checks.append(("Cached fonts", str(len(cached)), True))
    bundled = sum(1 for f in FONTS if core.bundled_font_path(f))
    checks.append(("Bundled offline fonts", f"{bundled}/{len(FONTS)}", bundled >= 20))
    checks.append(("Prompt styles", str(len(extras.PROMPTS)), True))
    checks.append(("Cursor styles", str(len(extras.CURSORS)), True))
    checks.append(("Extra-keys presets", str(len(extras.EXTRA_KEYS)), True))
    state = core.load_state()
    checks.append(("Current theme", state.get("theme", "none"), True))
    checks.append(("Current font", state.get("font", "none"), True))
    checks.append(("Backup", "present" if (core.backup_dir() / ".done").exists() else "not yet (created on first apply)", True))
    for name, value, ok in checks:
        print(f"[{'ok' if ok else '!!'}] {name}: {value}")
    return 0

def cmd_current(args) -> int:
    state = core.load_state()
    print(f"Theme: {state.get('theme', 'none')}")
    print(f"Font:  {state.get('font', 'none')}")
    print(f"Prompt: {state.get('prompt', 'none')}")
    print(f"Cursor: {state.get('cursor', 'none')}  Extra-keys: {state.get('extra_keys', 'none')}")
    print(f"Favorites: {', '.join(state.get('favorites', [])) or 'none'}")
    return 0

def cmd_prompt(args) -> int:
    if args.style == "list":
        for n, p in extras.PROMPTS.items():
            print(f"{n:<12} {p['desc']}")
        return 0
    if args.style == "remove":
        extras.remove_prompt(args.shell); print("Prompt block removed."); return 0
    try:
        rc = extras.apply_prompt(args.style, args.shell)
    except ValueError as exc:
        print(str(exc), file=sys.stderr); return 1
    print(f"Prompt '{args.style}' applied to {rc}. Restart shell or: source {rc}")
    return 0

def cmd_cursor(args) -> int:
    if args.style == "list":
        print("\n".join(extras.CURSORS)); return 0
    try:
        extras.apply_cursor(args.style)
    except ValueError as exc:
        print(str(exc), file=sys.stderr); return 1
    print(f"Cursor style: {args.style}")
    return 0

def cmd_keys(args) -> int:
    if args.preset == "list":
        print("\n".join(extras.EXTRA_KEYS)); return 0
    try:
        extras.apply_extra_keys(args.preset)
    except ValueError as exc:
        print(str(exc), file=sys.stderr); return 1
    print(f"Extra-keys preset: {args.preset}")
    return 0

def cmd_menu(args) -> int:
    from .tui import launch
    return launch()

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="termstyle", description="TermStyle Pro - Termux font & color scheme changer")
    p.add_argument("--version", action="version", version=f"termstyle {__version__}")
    sub = p.add_subparsers(dest="command")

    s = sub.add_parser("list", help="list themes with truecolor swatches")
    s.add_argument("--dark", dest="mode", action="store_const", const="dark")
    s.add_argument("--light", dest="mode", action="store_const", const="light")
    s.add_argument("--favorites", action="store_true")
    s.add_argument("search", nargs="?", help="filter by name")
    s.set_defaults(func=cmd_list)

    s = sub.add_parser("apply", help="apply a theme"); s.add_argument("theme"); s.set_defaults(func=cmd_apply)
    s = sub.add_parser("preview", help="preview a theme"); s.add_argument("theme"); s.set_defaults(func=cmd_preview)
    s = sub.add_parser("random", help="apply a random theme")
    s.add_argument("--dark", dest="mode", action="store_const", const="dark")
    s.add_argument("--light", dest="mode", action="store_const", const="light")
    s.set_defaults(func=cmd_random)
    s = sub.add_parser("favorite", help="toggle favorite"); s.add_argument("theme"); s.set_defaults(func=cmd_favorite)
    s = sub.add_parser("fonts", help="list fonts"); s.set_defaults(func=cmd_fonts)
    s = sub.add_parser("font", help="download (once) and apply a font"); s.add_argument("font"); s.set_defaults(func=cmd_font)
    s = sub.add_parser("restore", help="restore original colors/font"); s.set_defaults(func=cmd_restore)
    s = sub.add_parser("export", help="export theme JSON"); s.add_argument("theme"); s.add_argument("-o", "--output"); s.set_defaults(func=cmd_export)
    s = sub.add_parser("import", help="import theme JSON"); s.add_argument("file"); s.set_defaults(func=cmd_import)
    s = sub.add_parser("create", help="create theme: name bg fg accent color1 color2 ...")
    s.add_argument("name"); s.add_argument("colors", nargs="+"); s.set_defaults(func=cmd_create)
    s = sub.add_parser("doctor", help="check setup"); s.set_defaults(func=cmd_doctor)
    s = sub.add_parser("current", help="show current theme/font"); s.set_defaults(func=cmd_current)
    s = sub.add_parser("menu", help="interactive menu (default when no command)")
    s.set_defaults(func=cmd_menu)
    s = sub.add_parser("prompt", help="prompt style: list|<style>|remove")
    s.add_argument("style"); s.add_argument("--shell", default="bash", choices=["bash", "zsh"])
    s.set_defaults(func=cmd_prompt)
    s = sub.add_parser("cursor", help="cursor style: list|<style>")
    s.add_argument("style"); s.set_defaults(func=cmd_cursor)
    s = sub.add_parser("keys", help="extra-keys preset: list|<preset>")
    s.add_argument("preset"); s.set_defaults(func=cmd_keys)
    return p

def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        from .tui import launch
        return launch()
    return args.func(args)

if __name__ == "__main__":
    raise SystemExit(main())
