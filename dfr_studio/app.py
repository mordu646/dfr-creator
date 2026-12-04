import re
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GdkPixbuf, GLib, Gtk

from . import sources
from .normalize import normalize

HELPER = "/usr/local/libexec/dfr-studio-helper"
NAME_RE = re.compile(r"^[A-Za-z0-9_-]+$")
CSS = ".touchbar { background: #000; border-radius: 12px; padding: 32px; }"


def render(svg: str, px: int = 144) -> Gdk.Texture:
    loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
    loader.set_size(px, px)
    loader.write(svg.encode())
    loader.close()
    return Gdk.Texture.new_for_pixbuf(loader.get_pixbuf())


def run_bg(fn, done, *args):
    """fn im Thread ausführen, done(result, error) im GTK-Mainloop aufrufen."""
    def worker():
        try:
            res, err = fn(*args), None
        except Exception as e:
            res, err = None, e
        GLib.idle_add(done, res, err)
    threading.Thread(target=worker, daemon=True).start()


class Window(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="DFR Studio",
                         default_width=920, default_height=600)
        self.svg = None

        # Header mit Suche
        header = Adw.HeaderBar()
        self.search = Gtk.SearchEntry(hexpand=True,
                                      placeholder_text="Icon suchen (camera, volume, power …) + Enter")
        self.search.connect("activate", self.on_search)
        header.set_title_widget(self.search)

        # Links: Trefferliste
        self.listbox = Gtk.ListBox(selection_mode=Gtk.SelectionMode.SINGLE)
        self.listbox.add_css_class("navigation-sidebar")
        self.listbox.connect("row-selected", self.on_select)
        left = Gtk.ScrolledWindow(child=self.listbox, width_request=300)

        # Rechts: Vorschau + Installation
        self.picture = Gtk.Picture(can_shrink=False)
        preview = Gtk.Box(halign=Gtk.Align.CENTER)
        preview.add_css_class("touchbar")
        preview.append(self.picture)

        self.name = Adw.EntryRow(title="Dateiname in /etc/tiny-dfr/ (ohne .svg)")
        group = Adw.PreferencesGroup()
        group.add(self.name)

        self.btn = Gtk.Button(label="Auf Touch Bar installieren", sensitive=False,
                              halign=Gtk.Align.CENTER)
        self.btn.add_css_class("suggested-action")
        self.btn.add_css_class("pill")
        self.btn.connect("clicked", self.on_deploy)

        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24,
                        valign=Gtk.Align.CENTER, hexpand=True,
                        margin_start=32, margin_end=32)
        for w in (preview, group, self.btn):
            right.append(w)

        paned = Gtk.Paned(start_child=left, end_child=right, position=300,
                          shrink_start_child=False)

        view = Adw.ToolbarView(content=paned)
        view.add_top_bar(header)
        self.toasts = Adw.ToastOverlay(child=view)
        self.set_content(self.toasts)

    def toast(self, msg):
        self.toasts.add_toast(Adw.Toast(title=msg, timeout=4))

    # Suche
    def on_search(self, entry):
        q = entry.get_text().strip()
        if len(q) < 2:
            return
        self.listbox.remove_all()
        self.toast("Suche … (erster Start lädt Icon-Index)")
        run_bg(sources.search, self.on_results, q)

    def on_results(self, results, err):
        if err:
            self.toast(f"Fehler: {err}")
            return False
        for src, name in results:
            row = Adw.ActionRow(title=name, subtitle=src)
            row.key = (src, name)
            self.listbox.append(row)
        if not results:
            self.toast("Keine Treffer")
        return False

    # Auswahl → Vorschau
    def on_select(self, _lb, row):
        if row is None:
            return
        src, name = row.key
        self.name.set_text(name.replace("-", "_"))
        self.btn.set_sensitive(False)
        run_bg(lambda: normalize(sources.fetch(src, name)), self.on_svg)

    def on_svg(self, svg, err):
        if err:
            self.toast(f"Fehler beim Laden: {err}")
            return False
        self.svg = svg
        self.picture.set_paintable(render(svg))
        self.btn.set_sensitive(True)
        return False

    # Deploy
    def on_deploy(self, _btn):
        name = self.name.get_text().strip()
        if not NAME_RE.match(name):
            self.toast("Ungültiger Name (erlaubt: a-z, 0-9, _ und -)")
            return
        self.btn.set_sensitive(False)
        run_bg(self.deploy, self.on_deployed, name, self.svg)

    @staticmethod
    def deploy(name, svg):
        tmp = tempfile.mkdtemp(prefix="dfr-studio-")
        try:
            Path(tmp, f"{name}.svg").write_text(svg)
            r = subprocess.run(["pkexec", HELPER, "install", tmp],
                               capture_output=True, text=True)
            if r.returncode == 126:
                raise RuntimeError("Authentifizierung abgebrochen")
            if r.returncode != 0:
                raise RuntimeError(r.stderr.strip() or f"Exit-Code {r.returncode}")
            return name
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def on_deployed(self, name, err):
        self.btn.set_sensitive(True)
        self.toast(f"Fehler: {err}" if err else
                   f'Installiert: Icon = "{name}"  · tiny-dfr neu gestartet')
        return False


class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id="io.github.DfrStudio")

    def do_activate(self):
        css = Gtk.CssProvider()
        css.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        (self.props.active_window or Window(self)).present()


def main():
    return App().run(None)
