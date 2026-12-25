"""Visueller Layout-Editor für /etc/tiny-dfr/config.toml.

Ersetzt nur PrimaryLayerKeys/MediaLayerKeys im Text;
Kommentare und übrige Einstellungen bleiben erhalten.
"""
import json
import re
import subprocess
import tempfile
import threading
import tomllib
from pathlib import Path

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from .i18n import tr
from .paths import HELPER

TINY_CFG = Path("/etc/tiny-dfr/config.toml")
DEFAULT_CFG = Path("/usr/share/tiny-dfr/config.toml")
ICON_DIRS = (Path("/etc/tiny-dfr"), Path("/usr/share/tiny-dfr"))
LAYERS = (("PrimaryLayerKeys", "Primär", "input-keyboard-symbolic"),
          ("MediaLayerKeys", "Media", "multimedia-player-symbolic"))
ICON_RE = re.compile(r"^[A-Za-z0-9_-]+$")
KEY_RE = re.compile(r"^[A-Za-z0-9_]+$")


# ---------- Config lesen/schreiben ----------

def load():
    path = TINY_CFG if TINY_CFG.exists() else DEFAULT_CFG
    text = path.read_text()
    data = tomllib.loads(text)
    return text, {n: [dict(e) for e in data.get(n, [])] for n, *_ in LAYERS}


def icon_exists(name):
    return any((d / f"{name}.{ext}").exists() for d in ICON_DIRS for ext in ("svg", "png"))


def uses_icon(entry, name):
    # Mit Theme sucht tiny-dfr im Icon-Theme, nicht in /etc/tiny-dfr
    return entry.get("Icon") == name and "Theme" not in entry


def swap_icon(keys, name, field, value):
    """Tastenliste mit {field: value} statt Icon = name."""
    return [{(field if k == "Icon" else k): (value if k == "Icon" else v) for k, v in e.items()}
            if uses_icon(e, name) else e for e in keys]


def _val(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        return "[" + ", ".join(_val(x) for x in v) + "]"
    raise TypeError(f"Nicht unterstützter Wert: {v!r}")


def _fmt_rows(keys):
    """Einträge als Zeilen, spaltenweise ausgerichtet."""
    fields = [[f"{k} = {_val(v)}" for k, v in e.items()] for e in keys]
    width = {}
    for f in fields:
        for i, x in enumerate(f):
            width[i] = max(width.get(i, 0), len(x))
    rows = []
    for f in fields:
        parts = [(x + ",").ljust(width[i] + 2) if i < len(f) - 1 else x.ljust(width[i])
                 for i, x in enumerate(f)]
        rows.append("    { " + "".join(parts) + " }")
    return rows


def _parse_block(inner):
    """Zerlegt Array-Inhalt in (kopf, [(kommentare, eintrag)], fuß) oder None."""
    head, items, pending = [], [], []
    for line in inner.split("\n"):
        st = line.strip()
        if not st.startswith("{"):
            pending.append(line)
            continue
        try:
            entry = tomllib.loads("x = [\n" + line + "\n]")["x"]
        except tomllib.TOMLDecodeError:
            return None
        if len(entry) != 1:
            return None
        if not items:
            head, pending = pending, []
        items.append((pending, entry[0]))
        pending = []
    return head, items, pending


def dump_keys(name, keys, inner=None):
    parsed = _parse_block(inner) if inner is not None else None
    rows = _fmt_rows(keys)
    if not parsed:
        return f"{name} = [\n" + ",\n".join(rows) + "\n]"
    head, items, foot = parsed
    pool = list(items)
    out = [l for l in head if l.strip()] and head or []
    for i, (e, row) in enumerate(zip(keys, rows)):
        for j, (com, orig) in enumerate(pool):
            if orig == e:
                out += com
                del pool[j]
                break
        out.append(row + ("," if i < len(keys) - 1 else ""))
    out += foot
    while out and not out[0].strip():
        out.pop(0)
    return f"{name} = [\n" + "\n".join(out).rstrip() + "\n]"


def _span(text, name):
    """(start, end) des Arrays `name = [...]`, beachtet Strings und Kommentare."""
    m = re.search(rf"^[ \t]*{name}[ \t]*=[ \t]*\[", text, re.M)
    if not m:
        return None
    i, depth, q = m.end(), 1, None
    while i < len(text):
        c = text[i]
        if q:
            if c == "\\" and q == '"':
                i += 2
                continue
            if c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c == "#":
            j = text.find("\n", i)
            i = len(text) if j < 0 else j
            continue
        elif c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return m.start(), i + 1
        i += 1
    raise ValueError(f"{name}: schließende Klammer fehlt")


def render(text, layers):
    orig = tomllib.loads(text)
    for name, *_ in LAYERS:
        if orig.get(name, []) == layers[name]:
            continue
        sp = _span(text, name)
        if sp:
            blk = text[sp[0]:sp[1]]
            inner = blk[blk.index("[") + 1:-1]
            text = text[:sp[0]] + dump_keys(name, layers[name], inner) + text[sp[1]:]
        else:
            text = text.rstrip("\n") + "\n\n" + dump_keys(name, layers[name]) + "\n"
    data = tomllib.loads(text)
    for name, *_ in LAYERS:
        if data.get(name, []) != layers[name]:
            raise ValueError(f"{name}: Prüfung nach dem Schreiben fehlgeschlagen")
    return text


# ---------- Dialog: einzelne Taste ----------

class KeyDialog(Adw.Dialog):
    def __init__(self, entry, on_done):
        super().__init__(title=tr("Taste bearbeiten"), content_width=440)
        self.entry, self.on_done = dict(entry), on_done

        hb = Adw.HeaderBar(show_start_title_buttons=False, show_end_title_buttons=False)
        cancel = Gtk.Button(label=tr("Abbrechen"))
        cancel.connect("clicked", lambda *_: self.close())
        ok = Gtk.Button(label=tr("Übernehmen"), css_classes=["suggested-action"])
        ok.connect("clicked", self._ok)
        hb.pack_start(cancel)
        hb.pack_end(ok)

        self.kind = Adw.ComboRow(title=tr("Typ"), model=Gtk.StringList.new(["Text", "Icon"]))
        self.kind.set_selected(1 if "Icon" in entry else 0)
        self.value = Adw.EntryRow(title=tr("Text / Icon-Name"),
                                  text=str(entry.get("Icon", entry.get("Text", ""))))
        act = entry.get("Action", "")
        self.action = Adw.EntryRow(title=tr("Aktion (Kombination: LeftCtrl+LeftAlt+P)"),
                                   text="+".join(act) if isinstance(act, list) else str(act))

        grp = Adw.PreferencesGroup(margin_top=12, margin_bottom=12,
                                   margin_start=12, margin_end=12)
        for r in (self.kind, self.value, self.action):
            grp.add(r)
        self.err = Gtk.Label(css_classes=["error"], wrap=True, visible=False,
                             margin_bottom=12, margin_start=12, margin_end=12)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        box.append(grp)
        box.append(self.err)

        tv = Adw.ToolbarView()
        tv.add_top_bar(hb)
        tv.set_content(box)
        self.set_child(tv)

    def _fail(self, msg):
        self.err.set_label(msg)
        self.err.set_visible(True)

    def _ok(self, _b):
        val = self.value.get_text().strip()
        parts = [p.strip() for p in self.action.get_text().split("+") if p.strip()]
        icon = self.kind.get_selected() == 1
        if not val or not parts:
            return self._fail(tr("Wert und Aktion dürfen nicht leer sein"))
        if icon and not ICON_RE.match(val):
            return self._fail(tr("Ungültiger Icon-Name: ") + val)
        bad = [p for p in parts if not KEY_RE.match(p)]
        if bad:
            return self._fail(tr("Ungültige Taste: ") + ", ".join(bad))
        extra = {k: v for k, v in self.entry.items() if k not in ("Text", "Icon", "Action")}
        new = {("Icon" if icon else "Text"): val,
               "Action": parts[0] if len(parts) == 1 else parts, **extra}
        self.on_done(new)
        self.close()


# ---------- Reiter: Layout ----------

class LayoutPage:
    """`page` ist der Inhalt des Reiters. Änderungen gelten erst nach dem Speichern."""

    def __init__(self, win):
        self.win = win
        self.text = None        # Stand auf der Platte, None: noch nicht oder nicht lesbar
        self.saved = {}         # Ebenen auf der Platte
        self.layers = {}        # Ebenen mit den Änderungen aus dem Editor
        self.lists = {}
        self.testing = False
        self.page = self._page()

    @property
    def dirty(self):
        return self.layers != self.saved

    def _page(self):
        self.stack = Gtk.Stack(vexpand=True)
        for name, label, _icon in LAYERS:
            lb = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE,
                             css_classes=["boxed-list"])
            add = Gtk.Button(label=tr("Taste hinzufügen"), halign=Gtk.Align.CENTER,
                             css_classes=["pill"])
            add.connect("clicked", self._add, name)
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12,
                          margin_top=3, margin_bottom=12, margin_start=12, margin_end=12)
            box.append(lb)
            box.append(add)
            self.stack.add_titled(Gtk.ScrolledWindow(
                child=Adw.Clamp(child=box, maximum_size=760),
                hscrollbar_policy=Gtk.PolicyType.NEVER), name, tr(label))
            self.lists[name] = lb

        self.discard_btn = Gtk.Button(icon_name="edit-undo-symbolic",
                                      tooltip_text=tr("Änderungen verwerfen"))
        self.discard_btn.connect("clicked", self._discard)
        self.test_btn = Gtk.Button(label=tr("10 s testen"),
                                   tooltip_text=tr("Zeigt das Layout 10 Sekunden auf der Touch Bar"))
        self.test_btn.connect("clicked", self._test)
        self.save_btn = Gtk.Button(label=tr("Speichern & installieren"),
                                   css_classes=["suggested-action"])
        self.save_btn.connect("clicked", self._save)
        top = Gtk.Box(spacing=12, margin_start=12, margin_end=12)
        top.append(Gtk.StackSwitcher(stack=self.stack, hexpand=True, halign=Gtk.Align.START))
        for b in (self.discard_btn, self.test_btn, self.save_btn):
            top.append(b)

        self.editor = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.editor.append(Adw.Clamp(child=top, maximum_size=760))
        self.editor.append(self.stack)
        self.error = Adw.StatusPage(icon_name="dialog-error-symbolic",
                                    title=tr("config.toml nicht lesbar"))
        self.view = Gtk.Stack(hexpand=True)
        self.view.add_named(self.editor, "editor")
        self.view.add_named(self.error, "error")
        return self.view

    # ---------- Laden ----------
    def refresh(self):
        """config.toml neu einlesen; ungespeicherte Änderungen bleiben erhalten."""
        if self.testing:
            return
        try:
            text, saved = load()
        except (OSError, ValueError) as e:
            self.error.set_description(GLib.markup_escape_text(str(e)))
            self.view.set_visible_child_name("error")
            return
        self.view.set_visible_child_name("editor")
        # Nur Ebenen behalten, die hier geändert wurden, der Rest kommt von der Platte
        self.layers = {n: self.layers[n] if self.layers.get(n) != self.saved.get(n)
                       else [dict(e) for e in saved[n]] for n in saved}
        self.text, self.saved = text, saved
        self._fill_all()

    def icon_replaced(self, name, field, value):
        """Galerie hat ein Icon umbenannt oder gelöscht: ungespeicherte Tasten nachziehen."""
        self.layers = {n: swap_icon(keys, name, field, value) for n, keys in self.layers.items()}
        self.saved = {n: swap_icon(keys, name, field, value) for n, keys in self.saved.items()}

    def take_over(self, other):
        """Stand eines anderen Fensters übernehmen (Sprachwechsel)."""
        self.text, self.saved, self.layers = other.text, other.saved, other.layers

    def _discard(self, _b):
        self.layers = {n: [dict(e) for e in keys] for n, keys in self.saved.items()}
        self.refresh()

    def _fill_all(self):
        for name in self.lists:
            self._fill(name)

    def _update_buttons(self):
        self.save_btn.set_sensitive(self.dirty)
        self.discard_btn.set_sensitive(self.dirty)

    @staticmethod
    def _btn(icon, tip, cb, *args, sensitive=True):
        b = Gtk.Button(icon_name=icon, tooltip_text=tip, valign=Gtk.Align.CENTER,
                       css_classes=["flat"], sensitive=sensitive)
        b.connect("clicked", lambda _b: cb(*args))
        return b

    def _fill(self, name):
        self._update_buttons()
        lb, keys = self.lists[name], self.layers[name]
        lb.remove_all()
        for i, e in enumerate(keys):
            act = e.get("Action", "")
            act = "+".join(act) if isinstance(act, list) else str(act)
            if "Icon" in e:
                title, sub = str(e["Icon"]), f"Icon · {act}"
                if not icon_exists(e["Icon"]):
                    sub += " · " + tr("⚠ Icon nicht gefunden")
            else:
                title, sub = str(e.get("Text", "")), f"Text · {act}"
            r = Adw.ActionRow(title=GLib.markup_escape_text(title),
                              subtitle=GLib.markup_escape_text(sub))
            r.add_prefix(Gtk.Label(label=str(i + 1), width_chars=2, css_classes=["dim-label"]))
            r.add_suffix(self._btn("go-up-symbolic", tr("Nach oben"),
                                   self._move, name, i, -1, sensitive=i > 0))
            r.add_suffix(self._btn("go-down-symbolic", tr("Nach unten"),
                                   self._move, name, i, 1, sensitive=i < len(keys) - 1))
            r.add_suffix(self._btn("document-edit-symbolic", tr("Bearbeiten"),
                                   self._edit, name, i))
            r.add_suffix(self._btn("user-trash-symbolic", tr("Entfernen"),
                                   self._delete, name, i))
            lb.append(r)

    def _move(self, name, i, d):
        k = self.layers[name]
        k[i], k[i + d] = k[i + d], k[i]
        self._fill(name)

    def _delete(self, name, i):
        del self.layers[name][i]
        self._fill(name)

    def _edit(self, name, i):
        def done(e):
            self.layers[name][i] = e
            self._fill(name)
        KeyDialog(self.layers[name][i], done).present(self.win)

    def _add(self, _b, name):
        def done(e):
            self.layers[name].append(e)
            self._fill(name)
        KeyDialog({"Text": "", "Action": ""}, done).present(self.win)

    def _render(self):
        """Neuer config.toml-Text oder None; Fehler werden angezeigt."""
        for name, label, _i in LAYERS:
            if not self.layers[name]:
                self.win.notify(tr("Ebene ist leer: ") + tr(label))
                return None
        try:
            return render(self.text, self.layers)
        except (ValueError, TypeError, tomllib.TOMLDecodeError) as e:
            self.win.notify(tr("Fehler: ") + str(e)[:160])
            return None

    def _saved(self, text):
        self.saved = self.layers
        self.refresh()
        self.win.notify(tr("Layout gespeichert, tiny-dfr neu gestartet"))

    # ---------- Testmodus ----------
    # Der Helper zählt und setzt selbst zurück. Endet die App, schließt sich
    # seine stdin und er stellt das alte Layout sofort wieder her.
    def _test(self, _b):
        text = self._render()
        if text is None:
            return
        self._set_testing(True)
        self.test_dlg = None
        threading.Thread(target=self._test_worker, args=(text,), daemon=True).start()

    def _set_testing(self, on):
        self.testing = on
        self.editor.set_sensitive(not on)

    def _test_worker(self, text):
        try:
            with tempfile.TemporaryDirectory(prefix="dfr-") as td:
                Path(td, "config.toml").write_text(text)
                with subprocess.Popen(["pkexec", HELPER, "test", td], text=True,
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT) as p:
                    msg = ""
                    for line in p.stdout:
                        if line.startswith("LEFT "):
                            GLib.idle_add(self._test_tick, p, int(line[5:]))
                        else:
                            msg = line.strip()
                    rc = p.wait()
        except OSError as e:
            rc, msg = 1, str(e)
        GLib.idle_add(self._test_done, rc, msg, text)

    def _test_tick(self, proc, left):
        if self.test_dlg is None:
            dlg = Adw.AlertDialog(heading=tr("Layout behalten?"))
            dlg.add_response("revert", tr("Zurücksetzen"))
            dlg.add_response("keep", tr("Behalten"))
            dlg.set_response_appearance("keep", Adw.ResponseAppearance.SUGGESTED)
            dlg.set_close_response("revert")
            dlg.connect("response", self._test_answer, proc)
            self.test_dlg = dlg
            dlg.present(self.win)
        self.test_dlg.set_body(
            tr("Das alte Layout kommt in {} s automatisch zurück.").format(left))
        return False

    @staticmethod
    def _test_answer(_d, response, proc):
        try:
            proc.stdin.write(response + "\n")
            proc.stdin.flush()
        except (OSError, ValueError):
            pass    # Helper ist schon fertig, _test_done meldet das Ergebnis

    def _test_done(self, rc, msg, text):
        self._set_testing(False)
        if self.test_dlg is not None:
            self.test_dlg.force_close()
        if rc == 0:
            self._saved(text)
        elif rc == 10:
            self.win.notify(tr("Test beendet, altes Layout ist wieder aktiv"))
        elif rc == 7:
            self.win.notify(tr("tiny-dfr stürzt mit diesem Layout ab, altes Layout ist wieder aktiv"))
        elif rc == 8:
            self.win.notify(tr("tiny-dfr läuft nicht, bitte den Mac neu starten"))
        elif rc == 6:
            self.win.notify(tr("Es läuft schon ein Test"))
        elif rc == 3:
            self.win.notify(tr("config.toml ungültig – nichts installiert: ") + msg[:160])
        elif rc in (126, 127):
            self.win.notify(tr("Abgebrochen"))
        else:
            self.win.notify(tr("Fehler: ") + msg[:160])
        return False

    def _save(self, _b):
        text = self._render()
        if text is None:
            return
        td = tempfile.mkdtemp(prefix="dfr-")
        Path(td, "config.toml").write_text(text)
        r = subprocess.run(["pkexec", HELPER, "install", td],
                           capture_output=True, text=True)
        if r.returncode == 0:
            self._saved(text)
        elif r.returncode == 3:
            self.win.notify(tr("config.toml ungültig – nichts installiert: ") + r.stderr.strip()[:160])
        elif r.returncode in (126, 127):
            self.win.notify(tr("Abgebrochen"))
        else:
            self.win.notify(tr("Fehler: ") + r.stderr.strip()[:120])
