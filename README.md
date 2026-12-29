# TermStyle Pro

**Make Termux beautiful in 30 seconds** — 91 themes and 20 fonts, fully offline, zero dependencies.

```bash
pkg install -y python git && git clone https://github.com/ruhul-amin-xxl/termstyle-pro && cd termstyle-pro && ./install.sh && termstyle
```

Pick a theme with the arrow keys, then press Enter.

**The ultimate Termux styling tool** — interactive menu, **91 themes**,
**20 fonts bundled fully offline**, prompt styles, cursor styles,
extra-keys presets, backup/restore. Pure Python standard library,
zero dependencies, no obfuscated scripts — every line readable.

Just run:

```bash
termstyle
```

Arrow keys + Enter, live color preview of the highlighted theme,
`f` favorite, `/` search, `Tab` fonts, `r` random, `q` quit.
(No curses? A numbered menu appears instead.)

## TermStyle Pro vs tstyle

| Feature | tstyle | TermStyle Pro |
|---|---|---|
| Interactive menu | ✅ basic | ✅ curses TUI, live preview, search, favorites |
| Themes | bundled schemes | **91** (Dracula, Nord, Tokyo Night, Catppuccin ×4, Gruvbox, Rose Pine, Everforest, Kanagawa, Nightfox family, Modus, Flexoki, Cyberpunk, Hacker, Amber CRT…) |
| Fonts | bundled in 18 MB core tarball | **20 bundled offline** in `assets/fonts/`, no download ever needed |
| Fully offline | ✅ | ✅ themes + fonts + prompts all offline |
| Truecolor preview | ❌ | ✅ swatches + full prompt/code preview |
| Search / filter dark-light | ❌ | ✅ |
| Favorites | ❌ | ✅ |
| Random theme | ❌ | ✅ |
| Prompt styles (bash/zsh) | ❌ | ✅ 6 presets, safe marker block in `.bashrc`/`.zshrc` |
| Cursor styles | ❌ | ✅ block/underline/bar + blinking |
| Extra-keys presets | ❌ | ✅ default/compact/developer/none |
| Custom theme creator | ❌ | ✅ from hex palette |
| Export / import theme JSON | ❌ | ✅ |
| Backup & exact restore | ❌ | ✅ colors, font, termux.properties |
| Doctor / health check | ❌ | ✅ |
| Scriptable CLI | ❌ menu only | ✅ every feature is a command too |
| Source | obfuscated setup script | ✅ plain readable Python, tests, CI |
| Tests | ❌ | ✅ 11 unit tests |

## Install (Termux, one line)

```bash
pkg install -y python git && git clone https://github.com/ruhul-amin-xxl/termstyle-pro && cd termstyle-pro && ./install.sh && termstyle
```

`install.sh` is a short readable script: pip-installs the package
(with a pip-less fallback into `~/.local/share/termstyle-pro`).

## Usage

```bash
termstyle                      # interactive TUI menu
termstyle list                 # 91 themes with truecolor swatches
termstyle list --light         # light only / --dark / --favorites / <search>
termstyle preview dracula      # full preview
termstyle apply "Tokyo Night"
termstyle random --dark
termstyle favorite nord
termstyle fonts                # 20 fonts, all offline bundled
termstyle font hack            # apply instantly, no download
termstyle prompt list          # powerline minimal hacker rainbow two-line emoji
termstyle prompt powerline     # bash (add --shell zsh for zsh)
termstyle prompt remove
termstyle cursor list          # block underline bar blinking-*
termstyle cursor blinking-bar
termstyle keys developer       # default compact developer none
termstyle current
termstyle export nord && termstyle import nord.json
termstyle create "My Theme" "#101418" "#e6edf3" "#58a6ff" "#ff7b72" "#3fb950" "#d29922" "#58a6ff" "#bc8cff" "#39c5cf"
termstyle restore              # exact original colors/font/properties
termstyle doctor
```

## How it works

Termux reads `~/.termux/colors.properties`, `~/.termux/font.ttf` and
`~/.termux/termux.properties` (cursor + extra-keys). TermStyle Pro
writes those after backing up your originals to
`~/.config/termstyle/backup/`, then runs `termux-reload-settings`
when available. Prompt styles live in a clearly marked block in
`.bashrc`/`.zshrc` (original backed up once, `prompt remove` deletes
only that block). Fonts ship in `assets/fonts/` — see
[assets/fonts/LICENSES.md](assets/fonts/LICENSES.md); a download
fallback from termux-styling remains if a bundled file is missing.

## Development

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE). Bundled fonts keep their upstream
licenses (mostly SIL OFL / Apache 2.0), see `assets/fonts/LICENSES.md`.
