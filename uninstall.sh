#!/usr/bin/bash
set -euo pipefail
rm -rf ~/.local/share/dfr-creator ~/.local/bin/dfr-creator
rm -f ~/.local/share/applications/dfr-creator.desktop
rm -f ~/.local/share/icons/hicolor/scalable/apps/dfr-creator.svg
sudo rm -f /usr/local/libexec/dfr-studio-helper
echo "DFR Creator entfernt. /etc/tiny-dfr bleibt unverändert."
