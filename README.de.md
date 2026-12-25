<p align="center">
  <img src="data/dfr-creator.svg" width="96" alt="Icon des DFR Creators">
</p>

# DFR Creator

Der **DFR Creator** erstellt Icons und bearbeitet das Layout der Touch Bar auf MacBooks unter Linux. Er ist eine GTK4/Libadwaita-App für [tiny-dfr](https://github.com/WhatAmISupposedToPutHere/tiny-dfr), den Dienst, der die Touch Bar ansteuert.

🇬🇧 [English version](README.md) · 📖 [Wiki](https://wiki.mordulab.bid) · 📦 [COPR](https://copr.fedorainfracloud.org/coprs/mordu/dfr-creator/)

> **Unabhängiges Community-Projekt**, kein Teil von tiny-dfr.
> Getestet auf Fedora 45 (T2-Linux) mit einem MacBook Pro 13" 2020 (A2251).

<p align="center">
  <img src="docs/screenshots/layout-editor.png" width="640" alt="DFR Creator mit dem Layout-Editor">
</p>

## Installation

Für Fedora 43, 44, 45 und Rawhide (x86_64):

```bash
sudo dnf copr enable mordu/dfr-creator
sudo dnf install dfr-creator
```

Öffne danach **DFR Creator** im App-Menü. Die Oberfläche gibt es auf Deutsch und Englisch, <kbd>F1</kbd> öffnet die eingebaute Hilfe.

## Benutzung

1. Wähle **Bild → SVG** oder **Text/Glyph → SVG**, stelle die Größe ein und prüfe die Vorschau.
2. Gib einen Icon-Namen ein und klicke auf **Speichern unter…** oder **In /etc/tiny-dfr installieren**.
3. Weise das Icon im Reiter **Layout** einer Taste zu, probiere es bei Bedarf mit **10 s testen** aus und klicke dann auf **Speichern & installieren**.
4. Übernimm die Änderungen mit **tiny-dfr neu starten**.

| Funktion | Was sie macht |
|---|---|
| **Bild → SVG** | Macht aus PNG, JPG und anderen Bildern ein weißes SVG, mit Schwellwert, Invertieren, Rand und Fleckenfilter |
| **Text/Glyph → SVG** | Macht aus Buchstaben, Symbolen und Nerd-Font-Glyphen Icons, per Zeichen, Code oder Namenssuche |
| **Layout** | Bearbeitet beide Tastenlisten (Primary und Media): umsortieren, hinzufügen, ändern oder löschen. Kommentare und alle übrigen Einstellungen der `config.toml` bleiben erhalten |
| **10 s testen** | Zeigt ein Layout auf der echten Touch Bar. Ohne **Behalten** kommt das alte von selbst zurück |
| **Galerie** | Zeigt alle installierten Icons: suchen, nach benutzt oder unbenutzt filtern, umbenennen (das Layout zieht mit), exportieren oder löschen |

### Gut zu wissen

- **Mehrere Bilder auf einmal:** Zieh sie ins Fenster oder füge sie mit <kbd>Strg</kbd>+<kbd>V</kbd> ein. Aus jedem wird ein eigenes SVG in einem Ordner deiner Wahl.
- **Größe:** 24 bis 128 px, mit Live-Vorschau in Touch-Bar-Größe.
- **Von Hand bearbeiten:** Die App kopiert fertige `config.toml`-Zeilen in die Zwischenablage.
- **Backups:** Bei jedem Schreiben nach `/etc/tiny-dfr` entsteht ein Backup. Jedes lässt sich im Menü wiederherstellen.

<details>
<summary><b>Weitere Screenshots</b></summary>

| Bild → SVG | Text/Glyph → SVG |
|---|---|
| ![Bild → SVG](docs/screenshots/png-to-svg.png) | ![Text/Glyph → SVG](docs/screenshots/font-to-svg.png) |
| **Galerie** | **Testmodus** |
| ![Galerie](docs/screenshots/gallery.png) | ![Testmodus](docs/screenshots/test-mode.png) |

</details>

## Entfernen

```bash
sudo dnf remove dfr-creator
sudo dnf copr remove mordu/dfr-creator
```

Deine Icons, dein Layout und die Backups in `/etc/tiny-dfr` bleiben erhalten.

## Hilfe bei Problemen

**Die Touch Bar ist nach einer Änderung defekt oder leer.** Öffne das Menü, wähle **Backups wiederherstellen…** und nimm das letzte funktionierende. Ein Backup wird nur wiederhergestellt, wenn seine `config.toml` gültig ist. Die Backups liegen in `/etc/tiny-dfr/backup`.

**Die Touch Bar stimmt nach einem Test nicht.** Starte den Mac neu oder führe `sudo /usr/libexec/dfr-studio-helper test-revert` aus (bei Installation aus dem Repo `/usr/local/libexec/…`). Der Test ändert `/etc/tiny-dfr` erst, wenn du auf **Behalten** klickst.

**Es startet weiter eine alte Version.** Dann hast du den DFR Creator früher mit `install.sh` installiert. Entferne diese Kopie aus deinem Home-Verzeichnis, indem du im geklonten Ordner `./uninstall.sh` ausführst. Das COPR-Paket bleibt dabei erhalten.

**Etwas anderes?** Melde es gern als [Issue](https://github.com/mordu646/dfr-creator/issues), am besten mit deiner `config.toml` und der Ausgabe aus dem Terminal.

<details>
<summary><b>Ohne COPR: direkt aus dem Repo installieren</b></summary>

Nutze entweder diesen Weg oder COPR, nicht beides.

```bash
git clone https://github.com/mordu646/dfr-creator.git
cd dfr-creator
./install.sh
```

Der Installer ergänzt fehlende Pakete per `dnf` (`python3-gobject gobject-introspection gtk4 libadwaita librsvg2-tools python3-pillow potrace tiny-dfr`). Die App legt er unter `~/.local` ab, einen kleinen Helper unter `/usr/local/libexec`.

- **Aktualisieren:** im geklonten Ordner `git pull` und danach wieder `./install.sh`
- **Entfernen:** `./uninstall.sh`

</details>

<details>
<summary><b>Was im Hintergrund passiert</b></summary>

- Die App selbst läuft ohne Root-Rechte. Nur ein kleiner Helper schreibt nach `/etc/tiny-dfr`, gestartet über `pkexec` nach einer Passwortabfrage.
- Der Helper akzeptiert nur `config.toml` und Dateinamen der Form `[A-Za-z0-9_-]+.svg` (beim Umbenennen, Löschen und Wiederherstellen auch `.png`).
- Bevor er etwas überschreibt, umbenennt oder löscht, legt er ein Backup in `/etc/tiny-dfr/backup` an.
- Bilder werden mit `potrace` in SVG umgewandelt.

</details>

## Lizenz

[MIT](LICENSE) © mordu

---
by **mordu** · [wiki.mordulab.bid](https://wiki.mordulab.bid)
