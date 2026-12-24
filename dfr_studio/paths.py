"""Pfad zum Root-Helper, je nach Installationsart."""
# RPM: Paket liegt unter /usr/lib, Helper in /usr/libexec.
# install.sh: Paket liegt im Home, Helper in /usr/local/libexec.
if __file__.startswith("/usr/lib"):
    HELPER = "/usr/libexec/dfr-studio-helper"
else:
    HELPER = "/usr/local/libexec/dfr-studio-helper"
