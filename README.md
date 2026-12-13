# DFR Creator

**English** | [Deutsch](README.de.md)

GTK4/Libadwaita tool that creates icons for the Touch Bar of MacBooks on Linux ([tiny-dfr](https://github.com/WhatAmISupposedToPutHere/tiny-dfr)).

- **Image → SVG**: convert PNG/JPG/… into a white SVG via potrace
- **Text/Glyph → SVG**: letters, symbols and Nerd Font glyphs (search or code)
- Adjustable output size (24–128 px), default 24×24
- Live preview at Touch Bar size
- One click: install to `/etc/tiny-dfr` (with backup) and restart tiny-dfr
- Copies ready-made `config.toml` lines to the clipboard
- German and English UI, built-in help (F1)

Tested on Fedora 45 (T2-Linux), MacBook Pro 13" 2020 (A2251).

## Screenshots

| Image → SVG | Text/Glyph → SVG |
|---|---|
| ![Image → SVG](docs/screenshots/png-to-svg.png) | ![Text/Glyph → SVG](docs/screenshots/font-to-svg.png) |

![Layout editor](docs/screenshots/layout-editor.png)

## Installation

```bash
git clone https://github.com/mordu646/dfr-creator.git
cd dfr-creator
./install.sh
```

The script installs missing packages via dnf (`python3-gobject gtk4 libadwaita librsvg2-tools python3-pillow potrace tiny-dfr`), puts the app into `~/.local` and a small helper into `/usr/local/libexec` that writes files to `/etc/tiny-dfr` via pkexec.

Uninstall: `./uninstall.sh`

## Security

The helper only accepts file names of the form `[A-Za-z0-9_-]+.svg` and `config.toml`, creates a backup in `/etc/tiny-dfr/backup` before overwriting, and only runs after a password prompt.

## Author

mordu – [wiki.mordulab.bid](https://wiki.mordulab.bid)

## License

MIT
