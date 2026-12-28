#!/data/data/com.termux/files/usr/bin/sh
# TermStyle Pro one-line installer (Termux + any Linux)
# Usage: curl -fsSL <raw-install-url> | sh   OR   ./install.sh
set -e
cd "$(dirname "$0")" 2>/dev/null || true
if command -v pkg >/dev/null 2>&1; then pkg install -y python >/dev/null 2>&1 || true; fi
PY=$(command -v python3 || command -v python)
"$PY" -m pip install --user . 2>/dev/null || "$PY" -m pip install . || {
  # pip-less fallback: install into ~/.local/share and shim on PATH
  DEST="$HOME/.local/share/termstyle-pro"; mkdir -p "$DEST" "$HOME/.local/bin"
  cp -r termstyle assets "$DEST/" 2>/dev/null || cp -r termstyle "$DEST/"
  printf '#!/bin/sh\nexec python3 -m termstyle "$@"\n' > "$HOME/.local/bin/termstyle"
  chmod +x "$HOME/.local/bin/termstyle"
  echo "Installed (fallback) to $DEST — ensure ~/.local/bin is on PATH"
}
echo "Installed. Run: termstyle   (interactive menu)"
