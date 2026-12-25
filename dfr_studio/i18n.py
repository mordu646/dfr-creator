"""Einfache Übersetzung DE -> EN für DFR Creator."""
import json
import locale
import os
from pathlib import Path

SETTINGS = Path.home() / ".config/dfr-creator/settings.json"

EN = {
    "Backups wiederherstellen…": "Restore backups…",
    "Backups wiederherstellen": "Restore backups",
    "Keine Backups vorhanden": "No backups available",
    "Wiederherstellen": "Restore",
    "Wiederhergestellt: ": "Restored: ",
    "config.toml ungültig – nichts wiederhergestellt: ": "config.toml invalid – nothing restored: ",
    "Backup nicht gefunden: ": "Backup not found: ",
    "Bild → SVG": "Image → SVG",
    "Text/Glyph → SVG": "Text/Glyph → SVG",
    "Glyphen suchen…": "Search glyphs…",
    "Schriften verwalten…": "Manage fonts…",
    "Über DFR Creator": "About DFR Creator",
    "Layout": "Layout",
    "Änderungen verwerfen": "Discard changes",
    "Layout-Änderungen verwerfen?": "Discard layout changes?",
    "Das geänderte Layout ist noch nicht gespeichert.": "The changed layout has not been saved yet.",
    "Verwerfen": "Discard",
    "Speichern & installieren": "Save & install",
    "config.toml nicht lesbar": "config.toml not readable",
    "Primär": "Primary",
    "Media": "Media",
    "Taste hinzufügen": "Add key",
    "Taste bearbeiten": "Edit key",
    "Abbrechen": "Cancel",
    "Übernehmen": "Apply",
    "Typ": "Type",
    "Text / Icon-Name": "Text / icon name",
    "Aktion (Kombination: LeftCtrl+LeftAlt+P)": "Action (combo: LeftCtrl+LeftAlt+P)",
    "Wert und Aktion dürfen nicht leer sein": "Value and action must not be empty",
    "Ungültiger Icon-Name: ": "Invalid icon name: ",
    "Ungültige Taste: ": "Invalid key: ",
    "⚠ Icon nicht gefunden": "⚠ Icon not found",
    "Nach oben": "Move up",
    "Nach unten": "Move down",
    "Bearbeiten": "Edit",
    "Entfernen": "Remove",
    "Ebene ist leer: ": "Layer is empty: ",
    "Layout gespeichert, tiny-dfr neu gestartet": "Layout saved, tiny-dfr restarted",
    "Sprache": "Language",
    "Menü": "Menu",
    "In /etc/tiny-dfr installieren": "Install to /etc/tiny-dfr",
    "config.toml bearbeiten": "Edit config.toml",
    "tiny-dfr neu starten": "Restart tiny-dfr",
    "Bild vektorisieren": "Vectorize image",
    "PNG, JPG, … – dunkles Motiv auf hellem Grund": "PNG, JPG, … – dark motif on light background",
    "Öffnen…": "Open…",
    "Datei": "File",
    "öffnen, ins Fenster ziehen oder Strg+V": "open, drop into the window or press Ctrl+V",
    "Kein Bild in der Zwischenablage": "No image on the clipboard",
    "Bild aus der Zwischenablage": "Image from clipboard",
    "Zielordner für {} SVGs wählen": "Choose target folder for {} SVGs",
    "Ordner ist nicht lokal erreichbar": "Folder is not available locally",
    "Wandle {} Bilder um …": "Converting {} images …",
    "{} SVGs gespeichert in {}": "{} SVGs saved to {}",
    "{} übersprungen (Format nicht unterstützt): {}": "{} skipped (unsupported format): {}",
    "{} fehlgeschlagen:": "{} failed:",
    "Kein Motiv gefunden – Schwellwert ändern oder --invert nutzen.":
        "No motif found – change the threshold or use --invert.",
    "Schwellwert": "Threshold",
    "Invertieren": "Invert",
    "Motiv ist hell auf dunklem Grund": "Motif is light on dark background",
    "Rand": "Padding",
    "Größe": "Size",
    "Kantenlänge des SVG": "Edge length of the SVG",
    "Flecken-Filter": "Speckle filter",
    "Text, Symbol oder Nerd-Font-Glyph": "Text, symbol or Nerd Font glyph",
    "z. B. „A“, „⏻“, ein Nerd-Font-Zeichen oder Code wie f4bc":
        "e.g. “A”, “⏻”, a Nerd Font character or code like f4bc",
    "Text / Glyph": "Text / Glyph",
    "Schrift": "Font",
    "{} installieren": "Install {}",
    "Schriften vom System hinzufügen/entfernen": "Add/remove system fonts",
    "Fett": "Bold",
    "Glyphen suchen": "Search glyphs",
    "Nerd-Font-Glyphen": "Nerd Font glyphs",
    "Suchen, anklicken, fertig (Strg+G)": "Search, click, done (Ctrl+G)",
    "Touch-Bar-Größe": "Touch Bar size",
    "Icon-Name": "Icon name",
    "Speichern unter…": "Save as…",
    "Schriften verwalten": "Manage fonts",
    "Schrift suchen…": "Search font…",
    "Aktivierte Schriften erscheinen im Dropdown.": "Enabled fonts appear in the dropdown.",
    "Mindestens eine Schrift muss bleiben": "At least one font must remain",
    "Lade {} …": "Downloading {} …",
    "Download fehlgeschlagen: ": "Download failed: ",
    "{} installiert": "{} installed",
    "Lade Glyph-Liste …": "Downloading glyph list …",
    "z. B. cpu, wifi, volume, f4bc …": "e.g. cpu, wifi, volume, f4bc …",
    "{} fehlt – über ⬇ installieren": "{} missing – install via ⬇",
    "{} Glyphen – mind. 2 Zeichen eingeben": "{} glyphs – type at least 2 characters",
    "{} Treffer": "{} matches",
    " (erste 200)": " (first 200)",
    "Fehler: ": "Error: ",
    "Noch kein SVG erzeugt": "No SVG created yet",
    "Bilder": "Images",
    "Bild öffnen": "Open image",
    "SVG speichern": "Save SVG",
    "Gespeichert: ": "Saved: ",
    "tiny-dfr neu gestartet": "tiny-dfr restarted",
    "config.toml ungültig – kein Neustart: ": "config.toml invalid – not restarted: ",
    "config.toml ungültig – nichts installiert: ": "config.toml invalid – nothing installed: ",
    "Ungültiger Dateiname: ": "Invalid file name: ",
    "Abgebrochen": "Cancelled",
    "Installiert: ": "Installed: ",
    "Anleitung": "Guide",
    "config.toml-Zeile kopieren": "Copy config.toml line",
    "Kopiert – Action noch anpassen: {}": "Copied – adjust Action: {}",
    "Galerie": "Gallery",
    "Icon suchen…": "Search icons…",
    "+ Neues Icon": "+ New icon",
    "Alle": "All",
    "Im Layout": "In layout",
    "Unbenutzt": "Unused",
    "Keine Icons gefunden": "No icons found",
    "{}, Taste {} ({})": "{}, key {} ({})",
    "Genutzt von:": "Used by:",
    "Von keiner Taste genutzt": "Not used by any key",
    "⚠ Datei nicht lesbar": "⚠ File not readable",
    "Von tiny-dfr mitgeliefert, nicht änderbar": "Shipped with tiny-dfr, read-only",
    "Name enthält Sonderzeichen, nicht änderbar": "Name has special characters, read-only",
    "Umbenennen…": "Rename…",
    "Umbenennen": "Rename",
    "{} umbenennen": "Rename {}",
    "Neuer Name": "New name",
    "Das Layout wird mit angepasst.": "The layout is updated as well.",
    "Vorher wird ein Backup angelegt.": "A backup is created first.",
    "Erlaubt sind Buchstaben ohne Umlaute, Ziffern, _ und -":
        "Only letters A-Z, digits, _ and - are allowed",
    "Den Namen gibt es schon": "This name already exists",
    "Umbenannt: {} → {}": "Renamed: {} → {}",
    "Löschen…": "Delete…",
    "Löschen": "Delete",
    "Trotzdem löschen": "Delete anyway",
    "{} löschen?": "Delete {}?",
    "Das Icon wird noch genutzt von:": "This icon is still used by:",
    "Dort steht danach der Text „{}“.": "The text “{}” will be shown there instead.",
    "Dort erscheint danach das andere Icon mit diesem Namen.":
        "The other icon with this name will be shown there instead.",
    "Gelöscht: ": "Deleted: ",
    "config.toml ungültig – nichts geändert: ": "config.toml invalid – nothing changed: ",
    "Als {} exportieren…": "Export as {}…",
    "Icon exportieren": "Export icon",
    "10 s testen": "Test for 10 s",
    "Zeigt das Layout 10 Sekunden auf der Touch Bar": "Shows the layout on the Touch Bar for 10 seconds",
    "Layout behalten?": "Keep this layout?",
    "Zurücksetzen": "Revert",
    "Behalten": "Keep",
    "Das alte Layout kommt in {} s automatisch zurück.": "The old layout comes back automatically in {} s.",
    "Test beendet, altes Layout ist wieder aktiv": "Test ended, the old layout is active again",
    "tiny-dfr stürzt mit diesem Layout ab, altes Layout ist wieder aktiv":
        "tiny-dfr crashes with this layout, the old layout is active again",
    "tiny-dfr läuft nicht, bitte den Mac neu starten": "tiny-dfr is not running, please reboot the Mac",
    "Es läuft schon ein Test": "A test is already running",
}


def _system_lang() -> str:
    loc = os.environ.get("LANG") or (locale.getlocale()[0] or "")
    return "de" if loc.lower().startswith("de") else "en"


def _load() -> str:
    try:
        lang = json.loads(SETTINGS.read_text()).get("lang")
        if lang in ("de", "en"):
            return lang
    except Exception:
        pass
    return _system_lang()


LANG = _load()


def set_lang(lang: str):
    global LANG
    LANG = lang
    SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    try:
        data = json.loads(SETTINGS.read_text())
    except Exception:
        data = {}
    data["lang"] = lang
    SETTINGS.write_text(json.dumps(data, indent=2))


def tr(s: str) -> str:
    return EN.get(s, s) if LANG == "en" else s
