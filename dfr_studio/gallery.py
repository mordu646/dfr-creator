"""Icon-Galerie: installierte Icons ansehen, umbenennen, exportieren, löschen."""
import subprocess
import tempfile
import threading
import tomllib
from pathlib import Path
from typing import NamedTuple

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk, Pango

from . import layout
from .i18n import tr
from .paths import HELPER

CSS = """
.icon-tile { background: #000; border-radius: 10px; padding: 14px; }
.icon-preview { background: #000; border-radius: 12px; padding: 24px; }
"""
TILE, PREVIEW = 48, 192     # Kantenlänge in px, gerendert wird doppelt (HiDPI)


class Icon(NamedTuple):
    path: Path
    own: bool       # liegt in /etc/tiny-dfr, sonst von tiny-dfr mitgeliefert

    @property
    def name(self):
        return self.path.stem


# ---------- Icons und Layout (ohne GUI) ----------

def scan():
    """Icons in der Reihenfolge, in der tiny-dfr sucht: /etc vor /usr/share, svg vor png."""
    found = {}
    for i, folder in enumerate(layout.ICON_DIRS):
        for ext in ("svg", "png"):
            for p in folder.glob(f"*.{ext}"):
                found.setdefault(p.stem, Icon(p, i == 0))
    return sorted(found.values(), key=lambda ic: ic.name.lower())


def load_layers():
    """Wie layout.load(), aber fehlende Ebenen kommen wie bei tiny-dfr aus der Vorlage."""
    text, layers = layout.load()
    if not all(layers.values()) and layout.DEFAULT_CFG.exists():
        base = tomllib.loads(layout.DEFAULT_CFG.read_text())
        for name, keys in layers.items():
            layers[name] = keys or [dict(e) for e in base.get(name, [])]
    return text, layers


def _uses(entry, name):
    # Mit Theme sucht tiny-dfr im Icon-Theme, nicht in /etc/tiny-dfr
    return entry.get("Icon") == name and "Theme" not in entry


def users(layers, name):
    """Tasten, die das Icon nutzen, nummeriert wie im Layout-Editor."""
    out = []
    for layer, label, _icon in layout.LAYERS:
        for i, e in enumerate(layers[layer], 1):
            if _uses(e, name):
                act = e.get("Action", "")
                act = "+".join(act) if isinstance(act, list) else str(act)
                out.append(tr("{}, Taste {} ({})").format(tr(label), i, act))
    return out


def replace_icon(name, field, value):
    """Neuer config.toml-Text mit {field: value} statt Icon = name, None ohne Treffer."""
    text, current = layout.load()
    _text, layers = load_layers()
    changed = False
    for layer, keys in layers.items():
        if not any(_uses(e, name) for e in keys):
            continue
        changed = True
        current[layer] = [
            {(field if k == "Icon" else k): (value if k == "Icon" else v) for k, v in e.items()}
            if _uses(e, name) else e for e in keys]
    return layout.render(text, current) if changed else None


def fallback(icon):
    """True, wenn tiny-dfr nach dem Löschen noch eine Datei mit diesem Namen findet."""
    return any(p != icon.path and p.exists()
               for d in layout.ICON_DIRS
               for p in (d / f"{icon.name}.svg", d / f"{icon.name}.png"))


def call_helper(args, config):
    """Helper als root starten; config ist der neue config.toml-Text oder None."""
    with tempfile.TemporaryDirectory(prefix="dfr-") as td:
        if config is not None:
            Path(td, "config.toml").write_text(config)
            args = [*args, td]
        return subprocess.run(["pkexec", HELPER, *args], capture_output=True, text=True)


def texture(path, size):
    """Icon auf der Touch Bar: weiß auf schwarz. None, wenn die Datei defekt ist."""
    try:
        if path.suffix == ".png":
            return Gdk.Texture.new_from_filename(str(path))
        png = subprocess.run(
            ["rsvg-convert", "-a", "-w", str(size), "-h", str(size), str(path)],
            capture_output=True, check=True).stdout
        return Gdk.Texture.new_from_bytes(GLib.Bytes.new(png))
    except (GLib.Error, OSError, subprocess.CalledProcessError):
        return None


def _picture(size, css):
    pic = Gtk.Picture(content_fit=Gtk.ContentFit.CONTAIN)
    pic.set_size_request(size, size)
    box = Gtk.Box(halign=Gtk.Align.CENTER, css_classes=[css])
    box.append(pic)
    return pic, box


# ---------- Reiter ----------

class Gallery:
    """`page` ist der Inhalt des Reiters, `details` steht rechts daneben."""

    def __init__(self, win):
        self.win = win
        self.icons = []
        self.layers = None      # None: config.toml nicht lesbar
        self.used = set()
        self.filter = "all"
        self.icon = None
        self._run = 0           # verwirft Vorschaubilder eines älteren refresh()

        css = Gtk.CssProvider()
        css.load_from_data(CSS, -1)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.page = self._page()
        self.details = self._details()

    def _page(self):
        self.search = Gtk.SearchEntry(placeholder_text=tr("Icon suchen…"), hexpand=True)
        self.search.connect("search-changed", self._filter_changed)
        new = Gtk.Button(label=tr("+ Neues Icon"))
        new.connect("clicked", lambda *_: self.win.stack.set_visible_child_name("image"))
        top = Gtk.Box(spacing=12)
        top.append(self.search)
        top.append(new)

        filters = Gtk.Box(css_classes=["linked"])
        first = None
        self.filter_btns = {}
        for key in ("all", "used", "unused"):
            b = Gtk.ToggleButton(group=first, active=first is None)
            first = first or b
            b.connect("toggled", self._filter_toggled, key)
            filters.append(b)
            self.filter_btns[key] = b

        self.flow = Gtk.FlowBox(homogeneous=True, valign=Gtk.Align.START,
                                min_children_per_line=4, max_children_per_line=12,
                                row_spacing=6, column_spacing=6)
        self.flow.set_filter_func(lambda c: self._visible(c.icon))
        self.flow.connect("selected-children-changed", self._selected)
        self.empty = Adw.StatusPage(icon_name="image-x-generic-symbolic",
                                    title=tr("Keine Icons gefunden"))
        self.results = Gtk.Stack(vexpand=True)
        self.results.add_named(Gtk.ScrolledWindow(
            child=self.flow, hscrollbar_policy=Gtk.PolicyType.NEVER), "grid")
        self.results.add_named(self.empty, "empty")

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12,
                      margin_start=12, margin_end=12)
        for w in (top, filters, self.results):
            box.append(w)
        return box

    def _details(self):
        self.big, preview = _picture(PREVIEW, "icon-preview")
        self.title = Gtk.Label(css_classes=["title-3"], wrap=True, max_width_chars=22,
                               wrap_mode=Pango.WrapMode.WORD_CHAR)
        self.info = Gtk.Label(css_classes=["dim-label"], wrap=True, max_width_chars=26,
                              justify=Gtk.Justification.CENTER,
                              wrap_mode=Pango.WrapMode.WORD_CHAR)
        self.rename_btn = Gtk.Button(label=tr("Umbenennen…"))
        self.rename_btn.connect("clicked", self.on_rename)
        self.export_btn = Gtk.Button()
        self.export_btn.connect("clicked", self.on_export)
        self.delete_btn = Gtk.Button(label=tr("Löschen…"), css_classes=["destructive-action"])
        self.delete_btn.connect("clicked", self.on_delete)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12,
                      valign=Gtk.Align.START, hexpand=True)
        for w in (preview, self.title, self.info,
                  self.rename_btn, self.export_btn, self.delete_btn):
            box.append(w)
        self.content = box
        # Eigene Hülle: ein unsichtbares Kind würde der Gtk.Stack rechts abwählen
        outer = Gtk.Box()
        outer.append(box)
        return outer

    # ---------- Laden ----------
    def refresh(self, select=None):
        """Ordner und Layout neu einlesen; select: Name, der ausgewählt werden soll."""
        select = select or (self.icon.name if self.icon else None)
        try:
            _text, self.layers = load_layers()
        except (OSError, tomllib.TOMLDecodeError):
            self.layers = None
        self.icons = scan()
        self.used = {i.name for i in self.icons if self.layers and users(self.layers, i.name)}
        n, used = len(self.icons), len(self.used)
        for key, label, count in (("all", "Alle", n), ("used", "Im Layout", used),
                                  ("unused", "Unbenutzt", n - used)):
            self.filter_btns[key].set_label(f"{tr(label)} ({count})")
            self.filter_btns[key].set_sensitive(key == "all" or self.layers is not None)
        if self.layers is None:
            self.filter_btns["all"].set_active(True)

        self.icon = None
        self.flow.remove_all()
        tiles = []
        for icon in self.icons:
            pic, frame = _picture(TILE, "icon-tile")
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6,
                          margin_top=6, margin_bottom=6)
            box.append(frame)
            box.append(Gtk.Label(label=icon.name, ellipsize=Pango.EllipsizeMode.MIDDLE,
                                 max_width_chars=11, css_classes=["caption"]))
            child = Gtk.FlowBoxChild(child=box, tooltip_text=icon.path.name)
            child.icon = icon
            self.flow.append(child)
            tiles.append((icon.path, pic))
        self._update_empty()
        self._select(select)

        self._run += 1
        threading.Thread(target=self._load_tiles, args=(self._run, tiles), daemon=True).start()

    def _load_tiles(self, run, tiles):
        def show(pic, tex):
            if run == self._run:
                pic.set_paintable(tex)
            return False

        for path, pic in tiles:
            if run != self._run:
                return
            GLib.idle_add(show, pic, texture(path, TILE * 2))

    # ---------- Filter und Auswahl ----------
    def _visible(self, icon):
        if self.search.get_text().strip().lower() not in icon.name.lower():
            return False
        return self.filter == "all" or (icon.name in self.used) == (self.filter == "used")

    def _filter_toggled(self, btn, key):
        if btn.get_active():
            self.filter = key
            self._filter_changed()

    def _filter_changed(self, *_):
        self.flow.invalidate_filter()
        self._update_empty()
        self._select(self.icon.name if self.icon else None)

    def _update_empty(self):
        any_visible = any(map(self._visible, self.icons))
        self.results.set_visible_child_name("grid" if any_visible else "empty")

    def _select(self, name):
        """Icon `name` auswählen, sonst das erste sichtbare."""
        children = []
        i = 0
        while (c := self.flow.get_child_at_index(i)):
            if self._visible(c.icon):
                children.append(c)
            i += 1
        child = next((c for c in children if c.icon.name == name),
                     children[0] if children else None)
        if child:
            self.flow.select_child(child)
        else:
            self.flow.unselect_all()
        self._selected()

    def _selected(self, *_):
        sel = self.flow.get_selected_children()
        icon = sel[0].icon if sel else None
        if icon and icon == self.icon:
            return
        self.icon = icon
        self.content.set_visible(icon is not None)
        if not icon:
            return
        tex = texture(icon.path, PREVIEW * 2)
        self.big.set_paintable(tex)
        self.title.set_label(icon.path.name)

        lines = []
        if tex is None:
            lines.append(tr("⚠ Datei nicht lesbar"))
        if self.layers is None:
            lines.append(tr("config.toml nicht lesbar"))
        else:
            keys = users(self.layers, icon.name)
            lines += [tr("Genutzt von:"), *keys] if keys else [tr("Von keiner Taste genutzt")]
        valid = layout.ICON_RE.match(icon.name) is not None
        if not icon.own:
            lines.append(tr("Von tiny-dfr mitgeliefert, nicht änderbar"))
        elif not valid:
            lines.append(tr("Name enthält Sonderzeichen, nicht änderbar"))
        self.info.set_label("\n".join(lines))
        editable = icon.own and valid and self.layers is not None
        self.rename_btn.set_sensitive(editable)
        self.delete_btn.set_sensitive(editable)
        self.export_btn.set_label(
            tr("Als {} exportieren…").format(icon.path.suffix[1:].upper()))

    # ---------- Aktionen ----------
    def _apply(self, args, name, field, value, done, select=None):
        """Helper starten; mit field wird Icon = name im Layout durch {field: value} ersetzt."""
        try:
            config = replace_icon(name, field, value) if field else None
        except (OSError, ValueError, TypeError) as e:
            return self.win.notify(tr("Fehler: ") + str(e)[:160])
        r = call_helper(args, config)
        if r.returncode == 0:
            self.win.notify(done)
        elif r.returncode == 3:
            self.win.notify(tr("config.toml ungültig – nichts geändert: ") + r.stderr.strip()[:160])
        elif r.returncode in (126, 127):
            self.win.notify(tr("Abgebrochen"))
        else:
            self.win.notify(tr("Fehler: ") + r.stderr.strip()[:160])
        self.refresh(select if r.returncode == 0 else None)

    def on_rename(self, _b):
        icon = self.icon
        entry = Adw.EntryRow(title=tr("Neuer Name"), text=icon.name, activates_default=True)
        lst = Gtk.ListBox(css_classes=["boxed-list"], selection_mode=Gtk.SelectionMode.NONE)
        lst.append(entry)
        hint = Gtk.Label(css_classes=["error"], wrap=True, visible=False)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.append(lst)
        box.append(hint)

        body = tr("Vorher wird ein Backup angelegt.")
        if icon.name in self.used:
            body = tr("Das Layout wird mit angepasst.") + " " + body
        dlg = Adw.AlertDialog(heading=tr("{} umbenennen").format(icon.path.name),
                              body=body, extra_child=box)
        dlg.add_response("cancel", tr("Abbrechen"))
        dlg.add_response("ok", tr("Umbenennen"))
        dlg.set_response_appearance("ok", Adw.ResponseAppearance.SUGGESTED)
        dlg.set_default_response("ok")

        def check(*_):
            new = entry.get_text().strip()
            msg = ""
            if new and not layout.ICON_RE.match(new):
                msg = tr("Erlaubt sind Buchstaben ohne Umlaute, Ziffern, _ und -")
            elif new != icon.name and layout.icon_exists(new):
                msg = tr("Den Namen gibt es schon")
            hint.set_label(msg)
            hint.set_visible(bool(msg))
            dlg.set_response_enabled("ok", bool(new) and new != icon.name and not msg)

        def answer(_d, response):
            if response != "ok":
                return
            new = entry.get_text().strip()
            self._apply(["rename", icon.path.name, new + icon.path.suffix], icon.name, "Icon", new,
                        tr("Umbenannt: {} → {}").format(icon.name, new), select=new)

        entry.connect("changed", check)
        dlg.connect("response", answer)
        check()
        dlg.present(self.win)
        entry.grab_focus()

    def on_delete(self, _b):
        icon = self.icon
        try:
            keys = users(load_layers()[1], icon.name)
        except (OSError, tomllib.TOMLDecodeError) as e:
            return self.win.notify(tr("Fehler: ") + str(e)[:160])
        # Fehlt ein Icon ganz, startet tiny-dfr nicht mehr: Taste auf Text umstellen
        to_text = bool(keys) and not fallback(icon)
        body = []
        if keys:
            body += [tr("Das Icon wird noch genutzt von:"), *keys, "",
                     tr("Dort steht danach der Text „{}“.").format(icon.name) if to_text
                     else tr("Dort erscheint danach das andere Icon mit diesem Namen.")]
        body.append(tr("Vorher wird ein Backup angelegt."))
        dlg = Adw.AlertDialog(heading=tr("{} löschen?").format(icon.path.name),
                              body="\n".join(body))
        dlg.add_response("cancel", tr("Abbrechen"))
        dlg.add_response("ok", tr("Trotzdem löschen") if keys else tr("Löschen"))
        dlg.set_response_appearance("ok", Adw.ResponseAppearance.DESTRUCTIVE)
        dlg.set_default_response("cancel")

        def answer(_d, response):
            if response == "ok":
                self._apply(["delete", icon.path.name], icon.name,
                            "Text" if to_text else None, icon.name, tr("Gelöscht: ") + icon.path.name)

        dlg.connect("response", answer)
        dlg.present(self.win)

    def on_export(self, _b):
        icon = self.icon

        def saved(dlg, res):
            try:
                target = dlg.save_finish(res).get_path()
            except GLib.Error:
                return
            try:
                Path(target).write_bytes(icon.path.read_bytes())
            except (OSError, TypeError) as e:
                return self.win.notify(tr("Fehler: ") + str(e)[:160])
            self.win.notify(tr("Gespeichert: ") + target)

        Gtk.FileDialog(title=tr("Icon exportieren"),
                       initial_name=icon.path.name).save(self.win, None, saved)
