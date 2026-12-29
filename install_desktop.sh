#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Works from the source tree after build.sh, or from the unpacked Linux release.
if [[ -x dist/ray-nova ]]; then BIN=dist/ray-nova
elif [[ -x ray-nova ]]; then BIN=ray-nova
else echo 'No executable found; run bash build.sh first.' >&2; exit 1; fi
APP_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/ray-nova"
DESKTOP_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
ICON_ROOT="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor"
mkdir -p "$APP_DIR" "$DESKTOP_DIR" "$ICON_ROOT/scalable/apps" "$ICON_ROOT/128x128/apps"
install -m 755 "$BIN" "$APP_DIR/ray-nova"
install -m 644 assets/ray-nova.svg "$ICON_ROOT/scalable/apps/ray-nova.svg"
install -m 644 assets/ray-nova.png "$ICON_ROOT/128x128/apps/ray-nova.png"
# Escape reserved characters for the quoted Desktop Entry Exec token.
exec_path=$(printf '%s' "$APP_DIR/ray-nova" | sed -e 's/\\/\\\\\\\\/g' -e 's/"/\\\\"/g' -e 's/\$/\\\\$/g' -e 's/`/\\\\`/g' -e 's/%/%%/g')
cat > "$DESKTOP_DIR/ray-nova.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Ray Nova
Comment=Retro arcade space combat
Exec="$exec_path"
Icon=ray-nova
Terminal=false
Categories=Game;ArcadeGame;
DESKTOP
if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database "$DESKTOP_DIR" || true; fi
echo "Installed Ray Nova: $DESKTOP_DIR/ray-nova.desktop"
