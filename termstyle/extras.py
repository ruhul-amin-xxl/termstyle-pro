"""Prompt styles, cursor styles and Termux extra-keys presets (v2)."""
from __future__ import annotations
import re
from pathlib import Path
from . import core

MARK_START = "# >>> termstyle prompt >>>"
MARK_END = "# <<< termstyle prompt <<<"

PROMPTS = {
    "powerline": {
        "desc": "Segmented powerline-style prompt with git branch",
        "bash": r'''PS1='\[\e[48;5;33m\e[97m\] \u@\h \[\e[48;5;238m\e[38;5;33m\]\[\e[97m\] \w $(git branch --show-current 2>/dev/null | sed "s/.*/  &/") \[\e[0m\e[38;5;238m\]\[\e[0m\] ' ''',
        "zsh": r'''PROMPT='%K{33}%F{15} %n@%m %K{238}%F{33}%F{15} %~ $(git branch --show-current 2>/dev/null | sed "s/.*/  &/") %k%F{238}%f ' ''',
    },
    "minimal": {
        "desc": "Clean two-color minimal prompt",
        "bash": r"""PS1='\[\e[36m\]\w\[\e[0m\] \[\e[32m\]❯\[\e[0m\] '""",
        "zsh": r"""PROMPT='%F{cyan}%~%f %F{green}❯%f '""",
    },
    "hacker": {
        "desc": "Green-on-black hacker prompt with exit status",
        "bash": r"""PS1='\[\e[1;32m\][\u@\h \W]\$\[\e[0m\] '""",
        "zsh": r"""PROMPT='%B%F{green}[%n@%m %1~]%#%f%b '""",
    },
    "rainbow": {
        "desc": "Rainbow path prompt",
        "bash": r"""PS1='\[\e[31m\]\u\[\e[33m\]@\[\e[32m\]\h \[\e[34m\]\w \[\e[35m\]❯\[\e[0m\] '""",
        "zsh": r"""PROMPT='%F{red}%n%F{yellow}@%F{green}%m %F{blue}%~ %F{magenta}❯%f '""",
    },
    "two-line": {
        "desc": "Two-line prompt, full path on top, input below",
        "bash": r"""PS1='\[\e[34m\]╭─ \u@\h \[\e[36m\]\w\n\[\e[34m\]╰─❯\[\e[0m\] '""",
        "zsh": r"""PROMPT='%F{blue}╭─ %n@%m %F{cyan}%~
%F{blue}╰─❯%f '""",
    },
    "emoji": {
        "desc": "Playful emoji prompt",
        "bash": r"""PS1='🐸 \[\e[36m\]\w\[\e[0m\] ❯ '""",
        "zsh": r"""PROMPT='🐸 %F{cyan}%~%f ❯ '""",
    },
}

CURSORS = {
    "block": "block", "underline": "underline", "bar": "bar",
    "blinking-block": "block", "blinking-underline": "underline", "blinking-bar": "bar",
}

EXTRA_KEYS = {
    "default": "extra-keys = [['ESC','/','-','HOME','UP','END','PGUP'],['TAB','CTRL','ALT','LEFT','DOWN','RIGHT','PGDN']]",
    "compact": "extra-keys = [['ESC','TAB','CTRL','ALT','LEFT','UP','DOWN','RIGHT']]",
    "developer": "extra-keys = [['ESC','{','}','[',']','(',')','/'],['TAB','CTRL','ALT','-','_','=','|','\\\\'],['HOME','END','PGUP','PGDN','LEFT','UP','DOWN','RIGHT']]",
    "none": "extra-keys = []",
}


def _rc_path(shell: str) -> Path:
    return core.home() / (".zshrc" if shell == "zsh" else ".bashrc")


def apply_prompt(name: str, shell: str = "bash") -> Path:
    key = name.strip().lower()
    if key not in PROMPTS:
        raise ValueError(f"unknown prompt style: {name}")
    if shell not in ("bash", "zsh"):
        raise ValueError("shell must be bash or zsh")
    rc = _rc_path(shell)
    core.backup_originals()
    # one-time backup of rc next to it
    bak = rc.parent / (rc.name + ".termstyle.bak")
    if rc.exists() and not bak.exists():
        bak.write_text(rc.read_text())
    text = rc.read_text() if rc.exists() else ""
    block = f"{MARK_START}\n{PROMPTS[key][shell]}\n{MARK_END}\n"
    pattern = re.compile(re.escape(MARK_START) + r".*?" + re.escape(MARK_END) + r"\n?", re.S)
    if pattern.search(text):
        text = pattern.sub(lambda m: block, text)
    else:
        if text and not text.endswith("\n"):
            text += "\n"
        text += block
    rc.write_text(text)
    state = core.load_state(); state["prompt"] = key; state["prompt_shell"] = shell
    core.save_state(state)
    return rc


def remove_prompt(shell: str = "bash") -> Path:
    rc = _rc_path(shell)
    if rc.exists():
        pattern = re.compile(re.escape(MARK_START) + r".*?" + re.escape(MARK_END) + r"\n?", re.S)
        rc.write_text(pattern.sub("", rc.read_text()))
    return rc


def _properties_path() -> Path:
    return core.termux_dir() / "termux.properties"


def _set_property(key: str, line: str) -> Path:
    core.backup_originals()
    core.termux_dir().mkdir(parents=True, exist_ok=True)
    path = _properties_path()
    lines = path.read_text().splitlines() if path.exists() else []
    out, replaced = [], False
    for ln in lines:
        if ln.strip().startswith(key) and "=" in ln and not ln.strip().startswith("#"):
            if not replaced:
                out.append(line); replaced = True
            continue
        out.append(ln)
    if not replaced:
        out.append(line)
    path.write_text("\n".join(out) + "\n")
    core.reload_settings()
    return path


def apply_cursor(name: str) -> Path:
    key = name.strip().lower()
    if key not in CURSORS:
        raise ValueError(f"unknown cursor style: {name}")
    blink = "true" if key.startswith("blinking") else "false"
    path = _set_property("terminal-cursor-style", f"terminal-cursor-style = {CURSORS[key]}")
    _set_property("terminal-cursor-blink-rate",
                  f"terminal-cursor-blink-rate = {'500' if blink == 'true' else '0'}")
    state = core.load_state(); state["cursor"] = key; core.save_state(state)
    return path


def apply_extra_keys(name: str) -> Path:
    key = name.strip().lower()
    if key not in EXTRA_KEYS:
        raise ValueError(f"unknown extra-keys preset: {name}")
    path = _set_property("extra-keys", EXTRA_KEYS[key])
    state = core.load_state(); state["extra_keys"] = key; core.save_state(state)
    return path
