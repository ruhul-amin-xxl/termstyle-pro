"""Interactive menu: curses TUI with numbered-menu fallback (stdlib only)."""
from __future__ import annotations
import random, sys
from .themes import THEMES
from .fonts import FONTS, get_font
from . import core, extras


def _all_themes():
    merged = dict(THEMES); merged.update(core.custom_themes())
    return sorted(merged.values(), key=lambda t: t["name"].lower())


def _apply_font(name):
    font = get_font(name)
    path = core.resolve_font(font)
    core.apply_font_file(path, font["name"])
    return f"Font applied: {font['name']} (offline bundled)" if core.bundled_font_path(font) else f"Font applied: {font['name']}"


# ---------- numbered fallback (also used in tests / non-tty) ----------
def numbered_menu(input_fn=input, print_fn=print) -> int:
    while True:
        state = core.load_state()
        print_fn("\n=== TermStyle Pro ===")
        print_fn(f"Theme: {state.get('theme','none')}  Font: {state.get('font','none')}  "
                 f"Prompt: {state.get('prompt','none')}")
        print_fn("1) Browse themes   2) Fonts   3) Random theme   4) Favorites")
        print_fn("5) Prompt styles   6) Cursor & extra-keys   7) Search themes")
        print_fn("8) Restore original   0) Exit")
        choice = input_fn("Choose: ").strip()
        if choice == "0":
            return 0
        elif choice == "1":
            _pick_theme(_all_themes(), input_fn, print_fn)
        elif choice == "2":
            for i, f in enumerate(FONTS, 1):
                tag = "offline" if core.bundled_font_path(f) else "download"
                print_fn(f"{i:2}) {f['name']:<24} [{tag}]")
            sel = input_fn("Font number (0=back): ").strip()
            if sel.isdigit() and 1 <= int(sel) <= len(FONTS):
                print_fn(_apply_font(FONTS[int(sel)-1]["name"]))
        elif choice == "3":
            theme = random.choice(_all_themes())
            core.apply_theme(theme); print_fn(core.preview_text(theme))
            print_fn(f"Random theme applied: {theme['name']}")
        elif choice == "4":
            favs = set(state.get("favorites", []))
            _pick_theme([t for t in _all_themes() if t["name"] in favs], input_fn, print_fn)
        elif choice == "5":
            names = list(extras.PROMPTS)
            for i, n in enumerate(names, 1):
                print_fn(f"{i}) {n:<12} {extras.PROMPTS[n]['desc']}")
            sel = input_fn("Prompt number (0=back): ").strip()
            if sel.isdigit() and 1 <= int(sel) <= len(names):
                shell = input_fn("Shell [bash/zsh]: ").strip() or "bash"
                extras.apply_prompt(names[int(sel)-1], shell)
                print_fn("Prompt applied. Restart shell or: source ~/.bashrc")
        elif choice == "6":
            print_fn("Cursors: " + ", ".join(extras.CURSORS))
            c = input_fn("Cursor (blank=skip): ").strip()
            if c:
                extras.apply_cursor(c); print_fn(f"Cursor: {c}")
            print_fn("Extra-keys: " + ", ".join(extras.EXTRA_KEYS))
            k = input_fn("Extra-keys preset (blank=skip): ").strip()
            if k:
                extras.apply_extra_keys(k); print_fn(f"Extra-keys: {k}")
        elif choice == "7":
            q = input_fn("Search: ").strip().lower()
            _pick_theme([t for t in _all_themes() if q in t["name"].lower()], input_fn, print_fn)
        elif choice == "8":
            print_fn("Restored: " + ", ".join(core.restore_originals()))
        else:
            print_fn("Invalid choice.")


def _pick_theme(themes, input_fn, print_fn):
    if not themes:
        print_fn("No themes here yet."); return
    favs = set(core.load_state().get("favorites", []))
    for i, t in enumerate(themes, 1):
        star = "*" if t["name"] in favs else " "
        print_fn(f"{i:2}){star} {t['name']:<24} {t.get('mode','dark'):<5} {core.swatches(t)}")
    sel = input_fn("Theme number (0=back, f<number>=favorite): ").strip()
    fav = sel.startswith("f")
    num = sel[1:] if fav else sel
    if num.isdigit() and 1 <= int(num) <= len(themes):
        theme = themes[int(num)-1]
        if fav:
            state = core.load_state(); fl = state.get("favorites", [])
            (fl.remove if theme["name"] in fl else fl.append)(theme["name"])
            state["favorites"] = fl; core.save_state(state)
            print_fn(f"Favorite toggled: {theme['name']}")
        else:
            core.apply_theme(theme); print_fn(core.preview_text(theme))
            print_fn(f"Applied: {theme['name']}")


# ---------- curses TUI ----------
def curses_menu() -> int:
    import curses

    def hex_to_curses(hex_color):
        r, g, b = (int(hex_color[i:i+2], 16) for i in (1, 3, 5))
        def q(v): return 0 if v < 48 else 1 if v < 115 else (v - 35) // 40
        return 16 + 36 * q(r) + 6 * q(g) + q(b)

    def run(stdscr):
        curses.curs_set(0)
        if curses.has_colors():
            curses.start_color(); curses.use_default_colors()
        themes = _all_themes()
        view, idx, offset, mode = themes, 0, 0, "themes"
        msg = "↑/↓ move  Enter apply  f favorite  / search  Tab fonts  r random  q quit"
        while True:
            stdscr.erase()
            h, w = stdscr.getmaxyx()
            title = " TermStyle Pro — themes " if mode == "themes" else " TermStyle Pro — fonts "
            stdscr.addstr(0, 0, title[:w-1], curses.A_BOLD | curses.A_REVERSE)
            items = view if mode == "themes" else FONTS
            favs = set(core.load_state().get("favorites", []))
            body_h = max(1, h - 9)
            if idx < offset: offset = idx
            if idx >= offset + body_h: offset = idx - body_h + 1
            for row, item in enumerate(items[offset:offset+body_h]):
                i = offset + row
                if mode == "themes":
                    star = "*" if item["name"] in favs else " "
                    label = f"{'>' if i==idx else ' '}{star} {item['name']:<24} {item.get('mode','dark')}"
                else:
                    tag = "offline" if core.bundled_font_path(item) else "download"
                    label = f"{'>' if i==idx else ' '}  {item['name']:<24} [{tag}]"
                attr = curses.A_REVERSE if i == idx else curses.A_NORMAL
                stdscr.addstr(1 + row, 0, label[:w-1], attr)
                if mode == "themes" and curses.has_colors():
                    x = min(len(label) + 1, w - 18)
                    for j, c in enumerate(item["colors"][:8]):
                        try:
                            curses.init_pair(10 + j, -1, hex_to_curses(c))
                            stdscr.addstr(1 + row, x + j * 2, "  ", curses.color_pair(10 + j))
                        except curses.error:
                            pass
            # live preview of highlighted theme
            if mode == "themes" and items:
                t = items[idx]
                py = h - 7
                stdscr.addstr(py, 0, f" Preview: {t['name']} "[:w-1], curses.A_BOLD)
                for j, line in enumerate([
                        f" user@termux:~/projects $ ls",
                        f" src/  README.md  error.log",
                        f" def hello(): return \"world\"  # {t['background']} bg"]):
                    if py + 1 + j < h - 2:
                        stdscr.addstr(py + 1 + j, 0, line[:w-1])
                        if curses.has_colors():
                            for k, c in enumerate(t["colors"][:8]):
                                try:
                                    curses.init_pair(20 + k, -1, hex_to_curses(c))
                                    stdscr.addstr(py + 4, 1 + k * 2, "  ", curses.color_pair(20 + k))
                                except curses.error:
                                    pass
            stdscr.addstr(h - 1, 0, msg[:w-1], curses.A_DIM)
            stdscr.refresh()
            key = stdscr.getch()
            if key in (ord("q"), 27):
                return 0
            elif key in (curses.KEY_DOWN, ord("j")):
                idx = min(idx + 1, len(items) - 1) if items else 0
            elif key in (curses.KEY_UP, ord("k")):
                idx = max(idx - 1, 0)
            elif key == curses.KEY_NPAGE:
                idx = min(idx + body_h, len(items) - 1) if items else 0
            elif key == curses.KEY_PPAGE:
                idx = max(idx - body_h, 0)
            elif key == ord("\t"):
                mode = "fonts" if mode == "themes" else "themes"; idx = offset = 0
            elif key == ord("r") and mode == "themes":
                theme = random.choice(themes); core.apply_theme(theme)
                msg = f"Applied random: {theme['name']}   (q quit)"
            elif key == ord("f") and mode == "themes" and items:
                name = items[idx]["name"]; state = core.load_state()
                fl = state.get("favorites", [])
                (fl.remove if name in fl else fl.append)(name)
                state["favorites"] = fl; core.save_state(state)
                msg = f"Favorite toggled: {name}"
            elif key == ord("/") and mode == "themes":
                curses.echo(); curses.curs_set(1)
                stdscr.addstr(h - 1, 0, "Search: " + " " * (w - 10))
                try:
                    q = stdscr.getstr(h - 1, 8, 30).decode().strip().lower()
                except Exception:
                    q = ""
                curses.noecho(); curses.curs_set(0)
                view = [t for t in themes if q in t["name"].lower()] or themes
                idx = offset = 0
            elif key in (curses.KEY_ENTER, 10, 13) and items:
                if mode == "themes":
                    core.apply_theme(items[idx])
                    msg = f"Applied: {items[idx]['name']}   (q quit)"
                else:
                    msg = _apply_font(items[idx]["name"]) + "   (q quit)"

    return curses.wrapper(run)


def launch() -> int:
    if sys.stdin.isatty() and sys.stdout.isatty():
        try:
            import curses  # noqa
            return curses_menu()
        except Exception:
            pass
    return numbered_menu()
