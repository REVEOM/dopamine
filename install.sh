#!/usr/bin/env bash
# Dopamine Install Script

set -e

echo "=== Dopamine Kurulumu ==="
echo "Bağımlılıklar kontrol ediliyor..."

# 1. Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Hata: Python3 yüklü değil."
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

echo "✅ Dopamine başarıyla kuruldu!"
echo ""
echo "Kullanım:"
echo "1. Uygulama menüsünden 'Dopamine' bularak çalıştırabilirsiniz."
echo "2. Terminalden 'dopamine' yazarak başlatabilirsiniz."
echo "3. Kısayol ayarlamak için masaüstü ortamınızın ayarlarından 'dopamine --toggle' komutuna bir tuş atayabilirsiniz."
