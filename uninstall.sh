#!/usr/bin/bash
set -euo pipefail
rm -rf ~/.local/share/dfr-creator ~/.local/bin/dfr-creator
rm -f ~/.local/share/applications/dfr-creator.desktop
rm -f ~/.local/share/icons/hicolor/scalable/apps/dfr-creator.svg
# Sonst zeigt der alte Cache weiter auf das gelöschte Icon
gtk-update-icon-cache -f -t ~/.local/share/icons/hicolor 2>/dev/null || true
update-desktop-database ~/.local/share/applications 2>/dev/null || true
sudo rm -f /usr/local/libexec/dfr-studio-helper
echo "DFR Creator entfernt. /etc/tiny-dfr bleibt unverändert."
