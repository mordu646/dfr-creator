# DFR Creator

[English](README.md) | **Deutsch**

GTK4/Libadwaita-Tool, das Icons für die Touch Bar von MacBooks unter Linux erstellt ([tiny-dfr](https://github.com/WhatAmISupposedToPutHere/tiny-dfr)).

- **Bild → SVG**: PNG/JPG/… per potrace in ein weißes SVG umwandeln
- **Text/Glyph → SVG**: Buchstaben, Symbole und Nerd-Font-Glyphen (Suche oder Code)
- Einstellbare Ausgabegröße (24–128 px), Standard 24×24
- Live-Vorschau in Touch-Bar-Größe
- Ein Klick: installieren nach `/etc/tiny-dfr` (mit Backup) und tiny-dfr neu starten
- Kopiert fertige `config.toml`-Zeilen in die Zwischenablage
- Deutsch und Englisch, eingebaute Anleitung (F1)

Getestet auf Fedora 45 (T2-Linux), MacBook Pro 13" 2020 (A2251).

## Screenshots

| Bild → SVG | Text/Glyph → SVG |
|---|---|
| ![Bild → SVG](docs/screenshots/png-to-svg.png) | ![Text/Glyph → SVG](docs/screenshots/font-to-svg.png) |

![Layout-Editor](docs/screenshots/layout-editor.png)

## Installation

```bash
git clone https://github.com/mordu646/dfr-creator.git
cd dfr-creator
./install.sh
```

Das Skript installiert fehlende Pakete per dnf (`python3-gobject gtk4 libadwaita librsvg2-tools python3-pillow potrace tiny-dfr`), legt die App nach `~/.local` und einen kleinen Helper nach `/usr/local/libexec`, der per pkexec die Dateien in `/etc/tiny-dfr` schreibt.

Entfernen: `./uninstall.sh`

## Sicherheit

Der Helper nimmt nur Dateinamen der Form `[A-Za-z0-9_-]+.svg` und `config.toml` an, legt vor dem Überschreiben ein Backup in `/etc/tiny-dfr/backup` an und läuft nur nach Passwortabfrage.

## Autor

mordu – [wiki.mordulab.bid](https://wiki.mordulab.bid)

## Lizenz

MIT
