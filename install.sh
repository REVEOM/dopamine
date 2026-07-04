#!/usr/bin/env bash
# Dopamine Install Script

set -e

echo "=== Dopamine Installation ==="
echo "Checking dependencies..."

# 1. Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python3 is not installed."
    exit 1
fi

# 2. Kurulum Dizinleri
INSTALL_DIR=$(pwd)
BIN_DIR="$HOME/.local/bin"
APP_DIR="$HOME/.local/share/applications"

mkdir -p "$BIN_DIR"
mkdir -p "$APP_DIR"

# 3. Kısayol (CLI command)
CLI_SCRIPT="$BIN_DIR/dopamine"
echo "#!/usr/bin/env bash" > "$CLI_SCRIPT"
echo "python3 \"$INSTALL_DIR/dopamine.py\" \"\$@\"" >> "$CLI_SCRIPT"
chmod +x "$CLI_SCRIPT"

# 4. .desktop dosyasını kopyala ve yolları düzelt
DESKTOP_FILE="$APP_DIR/dopamine.desktop"
cp "$INSTALL_DIR/dopamine.desktop" "$DESKTOP_FILE"

# Replace Exec paths with absolute paths
sed -i "s|Exec=bash -c 'cd \"\$(dirname \"%k\")\" && python3 dopamine.py'|Exec=python3 $INSTALL_DIR/dopamine.py|g" "$DESKTOP_FILE"
sed -i "s|Exec=bash -c 'cd \"\$(dirname \"%k\")\" && python3 dopamine.py --toggle'|Exec=python3 $INSTALL_DIR/dopamine.py --toggle|g" "$DESKTOP_FILE"
# Replace Icon with absolute path to our active icon
sed -i "s|Icon=utilities-system-monitor|Icon=$INSTALL_DIR/assets/icon_active.svg|g" "$DESKTOP_FILE"

echo "✅ Dopamine installed successfully!"
echo ""
echo "Usage:"
echo "1. Launch 'Dopamine' from your application menu."
echo "2. Run 'dopamine' from the terminal."
echo "3. To set up a keyboard shortcut, bind a key to 'dopamine --toggle' in your desktop environment's settings."
