#!/usr/bin/bash
# DFR Creator installieren (Benutzer-Installation + Helper in /usr/local/libexec)
set -euo pipefail
cd "$(dirname "$0")"

echo "==> Abhängigkeiten prüfen"
need=()
for p in python3-gobject gobject-introspection gtk4 libadwaita librsvg2-tools python3-pillow potrace tiny-dfr; do
    rpm -q "$p" >/dev/null 2>&1 || need+=("$p")
done
if ((${#need[@]})); then
    echo "Installiere: ${need[*]}"
    sudo dnf install -y "${need[@]}"
fi

echo "==> Programm installieren"
APP=~/.local/share/dfr-creator
rm -rf "$APP"
mkdir -p "$APP" ~/.local/bin ~/.local/share/applications ~/.local/share/icons/hicolor/scalable/apps
cp -r dfr_studio "$APP/"
find "$APP" -name '*.bak*' -delete
find "$APP" -name '__pycache__' -type d -exec rm -rf {} +

cat > ~/.local/bin/dfr-creator << LAUNCH
#!/usr/bin/bash
export PYTHONPATH="$APP\${PYTHONPATH:+:\$PYTHONPATH}"
exec python3 -m dfr_studio.launcher "\$@"
LAUNCH
chmod +x ~/.local/bin/dfr-creator

cp data/dfr-creator.svg ~/.local/share/icons/hicolor/scalable/apps/dfr-creator.svg

cat > ~/.local/share/applications/dfr-creator.desktop << DESK
[Desktop Entry]
Type=Application
Name=DFR Creator
Comment=Touch-Bar-Icons für tiny-dfr erstellen
Exec=$HOME/.local/bin/dfr-creator
Icon=dfr-creator
Terminal=false
Categories=Graphics;Utility;
DESK

echo "==> Helper installieren (sudo)"
sudo install -D -m 0755 -o root -g root helper/dfr-studio-helper /usr/local/libexec/dfr-studio-helper

gtk-update-icon-cache -f -t ~/.local/share/icons/hicolor 2>/dev/null || true
update-desktop-database ~/.local/share/applications 2>/dev/null || true

echo
echo "Fertig. Start: DFR Creator im Anwendungsmenü oder 'dfr-creator'"
