"""Shows sky.html behind every window. Runs through XWayland, where GNOME honors 'desktop' windows."""
import os, threading, time
from pathlib import Path
os.environ["GDK_BACKEND"] = "x11"
import gi
gi.require_version("Gdk", "3.0"); gi.require_version("Gtk", "3.0"); gi.require_version("WebKit2", "4.1")
from gi.repository import Gdk, GLib, Gtk, WebKit2
import fetch

GLib.set_prgname("live-sky")  # the name Ubuntu shows when it asks about location access
PAGE = (Path(__file__).parent / "sky.html").as_uri()
windows = []
pending = 0


def only_the_sky(_view, decision, kind):
    # Files dropped on a web view open in it; refuse to leave the sky page.
    if kind != WebKit2.PolicyDecisionType.RESPONSE and \
            decision.get_navigation_action().get_request().get_uri() != PAGE:
        decision.ignore()
        return True
    return False


def permission(_view, request):
    # Only the sky page runs here, and it asks for the location once, if that is switched on in config.js.
    if isinstance(request, WebKit2.GeolocationPermissionRequest):
        request.allow()
    else:
        request.deny()
    return True


def build(*_):
    while windows:
        windows.pop().destroy()
    display = Gdk.Display.get_default()
    for i in range(display.get_n_monitors()):
        area = display.get_monitor(i).get_geometry()
        win = Gtk.Window(title="Live Sky", type_hint=Gdk.WindowTypeHint.DESKTOP, decorated=False,
                         skip_taskbar_hint=True, skip_pager_hint=True, accept_focus=False)
        view = WebKit2.WebView()
        view.set_background_color(Gdk.RGBA(0.016, 0.024, 0.05, 1))
        view.connect("context-menu", lambda *_: True)
        view.connect("decide-policy", only_the_sky)
        view.connect("permission-request", permission)
        view.drag_dest_unset()
        view.connect("web-process-terminated", lambda v, _reason: v.load_uri(PAGE))
        view.load_uri(PAGE)
        win.add(view)
        win.set_default_size(area.width, area.height)
        win.move(area.x, area.y)
        win.stick()
        win.show_all()
        win.get_window().lower()
        windows.append(win)


def screens_changed(*_):
    # One change sends several signals, and sizes are only right once they stop.
    global pending
    if pending:
        GLib.source_remove(pending)
    pending = GLib.timeout_add(1000, rebuild)


def rebuild():
    global pending
    pending = 0
    build()
    return False


def keep_fresh():
    while True:
        fetch.refresh()
        time.sleep(600)


threading.Thread(target=keep_fresh, daemon=True).start()
screen = Gdk.Screen.get_default()
screen.connect("monitors-changed", screens_changed)
screen.connect("size-changed", screens_changed)
build()
Gtk.main()
