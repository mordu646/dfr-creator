"""Anleitung / README für DFR Creator (DE/EN)."""

DE = [
("Wofür ist DFR Creator?",
"Die Touch Bar des MacBook Pro wird unter Linux von tiny-dfr gesteuert. "
"tiny-dfr zeigt Tasten als Text oder als Icon an. Die Icons sind kleine "
"SVG-Dateien in /etc/tiny-dfr.\n\n"
"DFR Creator erstellt solche Icons aus Bildern (PNG, JPG, …) oder aus "
"Text, Symbolen und Nerd-Font-Glyphen. Die Icons sind einfarbig weiß und 24×24 groß. "
"Die App installiert sie auch direkt für tiny-dfr."),
("Warum gibt es das?",
"Eigene Touch-Bar-Icons hieß bisher: SVG suchen, per Hand anpassen, "
"mit sudo kopieren, config.toml im Terminal bearbeiten, Dienst neu starten. "
"Oder man zahlt für Online-SVG-Generatoren.\n\n"
"DFR Creator erledigt alles in einem Fenster, ohne Medienbruch, lokal und kostenlos."),
("Schnellstart",
"1. Tab wählen: Bild → SVG oder Text/Glyph → SVG\n"
"2. Motiv laden bzw. Text/Glyph eingeben – die Vorschau aktualisiert sich live\n"
"3. Icon-Name vergeben (z. B. power_toggle)\n"
"4. Unten: In /etc/tiny-dfr installieren\n"
"5. Unten: config.toml bearbeiten → Icon eintragen\n"
"6. Unten: tiny-dfr neu starten → fertig"),
("Bild → SVG",
"Am besten eignen sich kontrastreiche Motive, z. B. schwarz auf weiß.\n\n"
"Bild laden: Öffnen…, aus dem Dateimanager ins Fenster ziehen oder mit Strg+V einfügen.\n\n"
"Mehrere Bilder auf einmal: Zielordner wählen, jedes Bild wird mit den aktuellen "
"Einstellungen ein eigenes SVG. Vorhandene Dateien werden nicht überschrieben.\n\n"
"• Schwellwert: ab welcher Helligkeit ein Pixel zum Motiv zählt\n"
"• Invertieren: für helle Motive auf dunklem Grund\n"
"• Rand: Abstand des Motivs zum Rand\n"
"• Größe: Kantenlänge des SVG (24 px ist Standard)\n"
"• Flecken-Filter: entfernt kleine Störpixel"),
("Text/Glyph → SVG",
"Erlaubt sind Buchstaben, Zahlen, Unicode-Symbole wie ⏻ und Nerd-Font-Glyphen.\n\n"
"Glyph-Codes kannst du direkt eingeben: f4bc, U+f4bc, 0xf4bc oder \\uf4bc.\n\n"
"Mit „Glyphen suchen“ (Strg+G) durchsuchst du alle Nerd-Font-Symbole nach Namen. "
"Ein Klick übernimmt das Symbol. Über ⬇ lädt die App bei Bedarf "
"JetBrainsMono Nerd Font herunter.\n\n"
"Mit + (Strg+F) legst du fest, welche Systemschriften im Dropdown erscheinen."),
("Galerie",
"Zeigt alle Icons, die tiny-dfr findet: deine aus /etc/tiny-dfr und die mitgelieferten. "
"Mit Suche und Filter findest du, was im Layout steckt und was unbenutzt ist.\n\n"
"• Umbenennen: passt das Layout automatisch mit an\n"
"• Exportieren: speichert eine Kopie der Datei\n"
"• Löschen: Tasten, die das Icon noch nutzen, zeigen danach seinen Namen als Text\n\n"
"Vor dem Umbenennen und Löschen entsteht ein Backup. Mitgelieferte Icons lassen sich nur exportieren."),
("Layout bearbeiten und testen",
"Im Reiter Layout ordnest du die Tasten für Primär und Media an. "
"„Speichern & installieren“ übernimmt die Änderungen.\n\n"
"„10 s testen“ zeigt das Layout 10 Sekunden lang auf der echten Touch Bar. "
"Mit „Behalten“ wird es gespeichert, sonst kommt das alte von selbst zurück. "
"Deine config.toml bleibt während des Tests unverändert. "
"Beim Wechsel kann die Touch Bar kurz dunkel werden."),
("Icon in die Touch Bar eintragen",
"In /etc/tiny-dfr/config.toml steht das Icon ohne .svg, z. B.:\n\n"
"PrimaryLayerKeys = [\n"
"  { Icon = \"power_toggle\", Action = \"F1\" },\n"
"  …\n"
"]\n\n"
"Fehlt /etc/tiny-dfr/config.toml, kopiert DFR Creator die Vorlage aus "
"/usr/share/tiny-dfr automatisch dorthin.\n\n"
"Tipp: Das Kopier-Symbol im Feld Icon-Name legt die fertige Zeile "
"in die Zwischenablage. Einfügen, Action anpassen, fertig."),
("Tipps und Fehlerbehebung",
"• Icon erscheint nicht: Stimmt der Name exakt? Wurde tiny-dfr neu gestartet?\n"
"• Icon ist verpixelt oder hat Flecken: Schwellwert und Flecken-Filter anpassen\n"
"• Icon ist zu klein: Rand verringern\n"
"• Grafikfehler beim Start: mit GSK_RENDERER=cairo starten"),
("Dateien und Pfade",
"/etc/tiny-dfr/<name>.svg – installierte Icons\n"
"/etc/tiny-dfr/config.toml – Touch-Bar-Belegung\n"
"~/.config/dfr-creator/ – Schriften und Sprache\n"
"~/.cache/dfr-creator/ – Glyph-Liste"),
]

EN = [
("What is DFR Creator for?",
"On Linux, the MacBook Pro Touch Bar is driven by tiny-dfr. tiny-dfr shows "
"keys as text or icons. The icons are small SVG files in /etc/tiny-dfr.\n\n"
"DFR Creator turns images (PNG, JPG, …) or text, symbols and Nerd Font glyphs "
"into such icons. The icons are monochrome white and 24×24. "
"The app also installs them straight into tiny-dfr."),
("Why does it exist?",
"Custom Touch Bar icons used to mean: hunting SVGs, editing them by hand, copying "
"with sudo, editing config.toml in a terminal, restarting the service. "
"The alternative was paying for online SVG generators.\n\n"
"DFR Creator does everything in one window: local, free, no context switching."),
("Quick start",
"1. Pick a tab: Image → SVG or Text/Glyph → SVG\n"
"2. Load an image or type text/glyph – the preview updates live\n"
"3. Enter an icon name (e.g. power_toggle)\n"
"4. Bottom: Install to /etc/tiny-dfr\n"
"5. Bottom: Edit config.toml → add the icon\n"
"6. Bottom: Restart tiny-dfr → done"),
("Image → SVG",
"High-contrast motifs work best, e.g. black on white.\n\n"
"Load an image: Open…, drag it from the file manager into the window, or paste with Ctrl+V.\n\n"
"Several images at once: choose a target folder, each image becomes its own SVG "
"using the current settings. Existing files are never overwritten.\n\n"
"• Threshold: brightness at which a pixel counts as motif\n"
"• Invert: for light motifs on dark background\n"
"• Padding: space around the motif\n"
"• Size: edge length of the SVG (24 px is default)\n"
"• Speckle filter: removes small noise"),
("Text/Glyph → SVG",
"Letters, numbers, Unicode symbols like ⏻ and Nerd Font glyphs all work.\n\n"
"You can type glyph codes directly: f4bc, U+f4bc, 0xf4bc or \\uf4bc.\n\n"
"“Search glyphs” (Ctrl+G) searches all Nerd Font symbols by name. "
"One click picks a symbol. If needed, ⬇ downloads JetBrainsMono Nerd Font.\n\n"
"+ (Ctrl+F) chooses which system fonts appear in the dropdown."),
("Gallery",
"Shows every icon tiny-dfr can find: yours from /etc/tiny-dfr and the ones it ships with. "
"Search and filters show what is in the layout and what is unused.\n\n"
"• Rename: updates the layout automatically\n"
"• Export: saves a copy of the file\n"
"• Delete: keys still using the icon show its name as text instead\n\n"
"A backup is created before renaming or deleting. Shipped icons can only be exported."),
("Editing and testing the layout",
"The Layout tab arranges the keys for Primary and Media. "
"“Save & install” applies the changes.\n\n"
"“Test for 10 s” shows the layout on the real Touch Bar for 10 seconds. "
"“Keep” saves it, otherwise the old one comes back by itself. "
"Your config.toml stays unchanged during the test. "
"The Touch Bar may go dark briefly while switching."),
("Adding the icon to the Touch Bar",
"In /etc/tiny-dfr/config.toml the icon is referenced without .svg, e.g.:\n\n"
"PrimaryLayerKeys = [\n"
"  { Icon = \"power_toggle\", Action = \"F1\" },\n"
"  …\n"
"]\n\n"
"If /etc/tiny-dfr/config.toml is missing, DFR Creator automatically copies "
"the template from /usr/share/tiny-dfr.\n\n"
"Tip: the copy icon in the icon name field puts the finished line "
"on the clipboard. Paste, adjust Action, done."),
("Tips and troubleshooting",
"• Icon not shown: is the name exact? Did you restart tiny-dfr?\n"
"• Icon is pixelated or speckled: adjust threshold and speckle filter\n"
"• Icon is too small: reduce padding\n"
"• Rendering glitches: start with GSK_RENDERER=cairo"),
("Files and paths",
"/etc/tiny-dfr/<name>.svg – installed icons\n"
"/etc/tiny-dfr/config.toml – Touch Bar layout\n"
"~/.config/dfr-creator/ – fonts and language\n"
"~/.cache/dfr-creator/ – glyph list"),
]


def sections(lang: str):
    return EN if lang == "en" else DE
