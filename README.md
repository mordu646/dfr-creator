<p align="center">
  <img src="data/dfr-creator.svg" width="96" alt="DFR Creator icon">
</p>

# DFR Creator

**DFR Creator** creates icons and edits the layout of the Touch Bar on MacBooks running Linux. It is a GTK4/Libadwaita app for [tiny-dfr](https://github.com/WhatAmISupposedToPutHere/tiny-dfr), the service that drives the Touch Bar.

🇩🇪 [Deutsche Version](README.de.md) · 📖 [Wiki](https://wiki.mordulab.bid) · 📦 [COPR](https://copr.fedorainfracloud.org/coprs/mordu/dfr-creator/)

> **Independent community project**, not part of tiny-dfr.
> Tested on Fedora 45 (T2-Linux) with a MacBook Pro 13" 2020 (A2251).

<p align="center">
  <img src="docs/screenshots/layout-editor.png" width="640" alt="DFR Creator with the layout editor">
</p>

## Install

For Fedora 43, 44, 45 and Rawhide (x86_64):

```bash
sudo dnf copr enable mordu/dfr-creator
sudo dnf install dfr-creator
```

Then open **DFR Creator** from your app menu. The interface is available in English and German, and <kbd>F1</kbd> opens the built-in help.

## Usage

1. Choose **Image → SVG** or **Text/Glyph → SVG**, set the size and check the live preview.
2. Enter an icon name and click **Save as…** or **Install to /etc/tiny-dfr**.
3. Use the **Layout** tab to put the icon on a key, optionally try it with **Test for 10 s**, then **Save & install**.
4. Click **Restart tiny-dfr** to apply the changes.

| Feature | What it does |
|---|---|
| **Image → SVG** | Turns PNG, JPG and other images into a white SVG, with threshold, invert, padding and speckle filter |
| **Text/Glyph → SVG** | Turns letters, symbols and Nerd Font glyphs into icons, by character, code or name search |
| **Layout** | Edits both key lists (Primary and Media): reorder, add, change or remove keys. Comments and all other settings in `config.toml` are kept |
| **Test for 10 s** | Shows a layout on the real Touch Bar. Unless you click **Keep**, the old one comes back by itself |
| **Gallery** | Shows all installed icons: search, filter by used or unused, rename (the layout follows), export or delete |

### Good to know

- **Several images at once:** drag them into the window or paste them with <kbd>Ctrl</kbd>+<kbd>V</kbd>. Each one becomes its own SVG in a folder of your choice.
- **Size:** 24 to 128 px, with a live preview at Touch Bar size.
- **Editing by hand:** the app copies ready-made `config.toml` lines to the clipboard.
- **Backups:** every write to `/etc/tiny-dfr` creates a backup. You can restore any of them from the menu.

<details>
<summary><b>More screenshots</b></summary>

| Image → SVG | Text/Glyph → SVG |
|---|---|
| ![Image → SVG](docs/screenshots/png-to-svg.png) | ![Text/Glyph → SVG](docs/screenshots/font-to-svg.png) |
| **Gallery** | **Test mode** |
| ![Gallery](docs/screenshots/gallery.png) | ![Test mode](docs/screenshots/test-mode.png) |

</details>

## Remove

```bash
sudo dnf remove dfr-creator
sudo dnf copr remove mordu/dfr-creator
```

Your icons, layout and backups in `/etc/tiny-dfr` are kept.

## Troubleshooting

**The Touch Bar is broken or empty after a change.** Open the menu, choose **Restore backups…** and pick the last working one. A backup is only restored if its `config.toml` is valid. The backups are in `/etc/tiny-dfr/backup`.

**The Touch Bar is not right after a test.** Reboot, or run `sudo /usr/libexec/dfr-studio-helper test-revert` (`/usr/local/libexec/…` when installed from the repo). The test only changes `/etc/tiny-dfr` after you click **Keep**.

**An old version keeps starting.** You installed DFR Creator with `install.sh` before. Run `./uninstall.sh` in the cloned folder to remove that copy from your home directory. The COPR package is kept.

**Something else?** Please open an [issue](https://github.com/mordu646/dfr-creator/issues), ideally with your `config.toml` and the terminal output.

<details>
<summary><b>Without COPR: install straight from the repo</b></summary>

Use either this or COPR, not both.

```bash
git clone https://github.com/mordu646/dfr-creator.git
cd dfr-creator
./install.sh
```

The installer uses `dnf` to add missing packages (`python3-gobject gobject-introspection gtk4 libadwaita librsvg2-tools python3-pillow potrace tiny-dfr`). It puts the app into `~/.local` and a small helper into `/usr/local/libexec`.

- **Update:** run `git pull` in the cloned folder, then `./install.sh` again
- **Remove:** `./uninstall.sh`

</details>

<details>
<summary><b>What happens behind the scenes</b></summary>

- The app itself runs without root. Only a small helper writes to `/etc/tiny-dfr`, started through `pkexec` after a password prompt.
- The helper only accepts `config.toml` and file names of the form `[A-Za-z0-9_-]+.svg` (also `.png` when renaming, deleting or restoring).
- Before it overwrites, renames or deletes anything, it creates a backup in `/etc/tiny-dfr/backup`.
- Images are converted to SVG with `potrace`.

</details>

## License

[MIT](LICENSE) © mordu

---
by **mordu** · [wiki.mordulab.bid](https://wiki.mordulab.bid)
