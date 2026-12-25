# DFR Creator

**English** | [Deutsch](README.de.md)

Create icons and edit the layout of the Touch Bar on MacBooks running Linux. A GTK4/Libadwaita app for [tiny-dfr](https://github.com/WhatAmISupposedToPutHere/tiny-dfr).

## Features

- **Image → SVG**: convert PNG/JPG/… into a white SVG via potrace (threshold, invert, padding, speckle filter)
- **Drag & drop, Ctrl+V, several files**: drop images into the window or paste them; several images become one SVG each in a folder of your choice
- **Text/Glyph → SVG**: letters, symbols and Nerd Font glyphs, by character, code or name search
- **Layout editor**: edit both key lists (Primary and Media), reorder, add, change or remove keys. Comments and all other settings in `config.toml` are preserved
- **Test mode**: try a layout on the real Touch Bar for 10 seconds. Unless you click “Keep”, the old one comes back by itself
- **Gallery**: browse all installed icons, search and filter by used/unused, rename (the layout follows), export or delete
- **One-click install**: writes the SVG to `/etc/tiny-dfr` and restarts tiny-dfr
- **Backups**: every write creates a backup; restore any of them from the menu
- Output size 24–128 px, live preview at Touch Bar size
- Copies ready-made `config.toml` lines to the clipboard
- German and English UI, built-in help (F1)

Tested on Fedora 45 (T2-Linux), MacBook Pro 13" 2020 (A2251).

## Screenshots

| Image → SVG | Text/Glyph → SVG |
|---|---|
| ![Image → SVG](docs/screenshots/png-to-svg.png) | ![Text/Glyph → SVG](docs/screenshots/font-to-svg.png) |
| **Gallery** | **Layout editor** |
| ![Gallery](docs/screenshots/gallery.png) | ![Layout editor](docs/screenshots/layout-editor.png) |

**Test mode: the old layout comes back unless you click “Keep”**

<img src="docs/screenshots/test-mode.png" alt="Test mode" width="600">

## Requirements

- Linux with [tiny-dfr](https://github.com/WhatAmISupposedToPutHere/tiny-dfr) as Touch Bar daemon
- Fedora (the installer uses `dnf`)
- `pkexec` (polkit) for writing to `/etc/tiny-dfr`

## Installation

### Fedora package (COPR)

```bash
sudo dnf copr enable mordu/dfr-creator
sudo dnf install dfr-creator
```

If you installed DFR Creator with `install.sh` before, run `./uninstall.sh` first. Otherwise the old copy in your home directory keeps starting.

### From source

```bash
git clone https://github.com/mordu646/dfr-creator.git
cd dfr-creator
./install.sh
```

The script installs missing packages via dnf (`python3-gobject gobject-introspection gtk4 libadwaita librsvg2-tools python3-pillow potrace tiny-dfr`), puts the app into `~/.local` and a small helper into `/usr/local/libexec` that writes files to `/etc/tiny-dfr` via pkexec.

Start the app from your application menu ("DFR Creator").

Uninstall: `sudo dnf remove dfr-creator` (package) or `./uninstall.sh` (from source)

## Usage

1. Choose **Image → SVG** or **Text/Glyph → SVG**, set the size and check the live preview.
2. Enter an icon name and click **Save as…** or **Install to /etc/tiny-dfr**.
3. Use the **Layout** tab to put the icon on a key, optionally try it with **Test for 10 s**, then **Save & install**.
4. Click **Restart tiny-dfr** to apply the changes.

## Troubleshooting

- **Touch Bar broken or empty after a change:** menu → *Restore backups…* and pick the last working one. A backup is only restored if its `config.toml` is valid.
- **Touch Bar not right after a test:** run `sudo /usr/libexec/dfr-studio-helper test-revert` (`/usr/local/libexec/…` when installed from source) or reboot. The test only changes `/etc/tiny-dfr` after “Keep”.
- **Backups are located in** `/etc/tiny-dfr/backup`.

## Security

The helper only accepts file names of the form `[A-Za-z0-9_-]+.svg` (or `.png` when renaming, deleting or restoring) and `config.toml`, creates a backup in `/etc/tiny-dfr/backup` before overwriting, renaming or deleting, and only runs after a password prompt.

## Author

mordu – [wiki.mordulab.bid](https://wiki.mordulab.bid)

## License

MIT
