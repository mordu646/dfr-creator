# DFR Creator

[English](README.md) | **Deutsch**

Icons erstellen und das Layout der Touch Bar auf MacBooks unter Linux bearbeiten. Eine GTK4/Libadwaita-App für [tiny-dfr](https://github.com/WhatAmISupposedToPutHere/tiny-dfr).

## Funktionen

- **Bild → SVG**: PNG/JPG/… per potrace in ein weißes SVG umwandeln (Schwellwert, Invertieren, Rand, Fleckenfilter)
- **Drag & Drop, Strg+V, mehrere Dateien**: Bilder ins Fenster ziehen oder einfügen; mehrere Bilder werden je ein SVG in einem Ordner deiner Wahl
- **Text/Glyph → SVG**: Buchstaben, Symbole und Nerd-Font-Glyphen, per Zeichen, Code oder Namenssuche
- **Layout-Editor**: beide Tastenlisten (Primary und Media) bearbeiten, Tasten umsortieren, hinzufügen, ändern oder löschen. Kommentare und alle übrigen Einstellungen der `config.toml` bleiben erhalten
- **Testmodus**: ein Layout 10 Sekunden auf der echten Touch Bar ausprobieren. Ohne „Behalten“ kommt das alte von selbst zurück
- **Galerie**: alle installierten Icons ansehen, suchen, nach benutzt/unbenutzt filtern, umbenennen (das Layout zieht mit), exportieren oder löschen
- **Ein-Klick-Installation**: schreibt das SVG nach `/etc/tiny-dfr` und startet tiny-dfr neu
- **Backups**: bei jedem Schreiben entsteht ein Backup, jedes lässt sich im Menü wiederherstellen
- Ausgabegröße 24–128 px, Live-Vorschau in Touch-Bar-Größe
- Kopiert fertige `config.toml`-Zeilen in die Zwischenablage
- Deutsche und englische Oberfläche, eingebaute Hilfe (F1)

Getestet auf Fedora 45 (T2-Linux), MacBook Pro 13" 2020 (A2251).

## Screenshots

| Bild → SVG | Text/Glyph → SVG |
|---|---|
| ![Bild → SVG](docs/screenshots/png-to-svg.png) | ![Text/Glyph → SVG](docs/screenshots/font-to-svg.png) |
| **Galerie** | **Layout-Editor** |
| ![Galerie](docs/screenshots/gallery.png) | ![Layout-Editor](docs/screenshots/layout-editor.png) |

**Testmodus: ohne „Behalten“ kommt das alte Layout zurück**

<img src="docs/screenshots/test-mode.png" alt="Testmodus" width="600">

## Voraussetzungen

- Linux mit [tiny-dfr](https://github.com/WhatAmISupposedToPutHere/tiny-dfr) als Touch-Bar-Dienst
- Fedora (das Installationsskript nutzt `dnf`)
- `pkexec` (polkit) zum Schreiben nach `/etc/tiny-dfr`

## Installation

### Fedora-Paket (COPR)

```bash
sudo dnf copr enable mordu/dfr-creator
sudo dnf install dfr-creator
```

Wer den DFR Creator vorher mit `install.sh` installiert hat, führt zuerst `./uninstall.sh` aus. Sonst startet weiter die alte Kopie im Home-Verzeichnis.

### Aus dem Quellcode

```bash
git clone https://github.com/mordu646/dfr-creator.git
cd dfr-creator
./install.sh
```

Das Skript installiert fehlende Pakete per dnf (`python3-gobject gobject-introspection gtk4 libadwaita librsvg2-tools python3-pillow potrace tiny-dfr`), legt die App unter `~/.local` ab und einen kleinen Helper unter `/usr/local/libexec`, der per pkexec Dateien nach `/etc/tiny-dfr` schreibt.

Starten über das Anwendungsmenü („DFR Creator“).

Deinstallation: `sudo dnf remove dfr-creator` (Paket) oder `./uninstall.sh` (Quellcode)

## Benutzung

1. **Bild → SVG** oder **Text/Glyph → SVG** wählen, Größe einstellen, Vorschau prüfen.
2. Icon-Namen eingeben und **Speichern unter…** oder **In /etc/tiny-dfr installieren** klicken.
3. Im Reiter **Layout** das Icon einer Taste zuweisen, bei Bedarf mit **10 s testen** ausprobieren, dann **Speichern & installieren**.
4. Mit **tiny-dfr neu starten** übernehmen.

## Fehlerbehebung

- **Touch Bar defekt oder leer nach einer Änderung:** Menü → *Backups wiederherstellen…* und das letzte funktionierende wählen. Ein Backup wird nur wiederhergestellt, wenn seine `config.toml` gültig ist.
- **Touch Bar nach einem Test nicht in Ordnung:** `sudo /usr/libexec/dfr-studio-helper test-revert` (bei Installation aus dem Quellcode `/usr/local/libexec/…`) oder den Mac neu starten. Der Test ändert `/etc/tiny-dfr` erst nach „Behalten“.
- **Backups liegen in** `/etc/tiny-dfr/backup`.

## Sicherheit

Der Helper akzeptiert nur Dateinamen der Form `[A-Za-z0-9_-]+.svg` (beim Umbenennen, Löschen und Wiederherstellen auch `.png`) und `config.toml`, legt vor dem Überschreiben, Umbenennen oder Löschen ein Backup in `/etc/tiny-dfr/backup` an und läuft nur nach Passwortabfrage.

## Autor

mordu – [wiki.mordulab.bid](https://wiki.mordulab.bid)

## Lizenz

MIT
