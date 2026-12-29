"""Shows sky.html behind every window. Runs through XWayland, where GNOME honors 'desktop' windows."""
import os, threading, time
from pathlib import Path
os.environ["GDK_BACKEND"] = "x11"
import cairo, gi
gi.require_version("Gdk", "3.0"); gi.require_version("Gtk", "3.0"); gi.require_version("WebKit2", "4.1")
from gi.repository import Gdk, Gio, GLib, Gtk, WebKit2
import fetch

# Ubuntu only allows location access to programs whose id matches an installed .desktop file.
APP_ID = "io.github.arthur_dollinger.LiveSky"
GLib.set_prgname(APP_ID)
Gio.Application.set_default(Gio.Application(application_id=APP_ID))
PAGE = (Path(__file__).parent / "sky.html").as_uri()
windows = []
content = WebKit2.UserContentManager()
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


def remember_location(_content, result):
    # Pages rebuilt after a screen change or a crash get this position instead of asking again. It is never saved.
    content.remove_all_scripts()
    content.add_script(WebKit2.UserScript.new(f"window.LOCATED = {result.get_js_value().to_string()};",
        WebKit2.UserContentInjectedFrames.TOP_FRAME, WebKit2.UserScriptInjectionTime.START, None, None))


def crashed(view, _reason):
    # Reload after 2, 4, 8... seconds, and give up after five crashes within ten minutes.
    now = time.monotonic()
    view.crashes = [t for t in getattr(view, "crashes", []) if now - t < 600] + [now]
    if len(view.crashes) > 5:
        print("The sky page keeps crashing; not reloading it again.", flush=True)
    else:
        GLib.timeout_add_seconds(2 ** len(view.crashes), reload, view)


def reload(view):
    if any(win.get_child() is view for win in windows):  # not replaced since by a screen change
        view.load_uri(PAGE)
    return False


def sky_page(first):
    # Pages share one browser engine.
    view = WebKit2.WebView(related_view=first, user_content_manager=content) if first else WebKit2.WebView(user_content_manager=content)
    view.set_background_color(Gdk.RGBA(0.016, 0.024, 0.05, 1))
    view.connect("context-menu", lambda *_: True)
    view.connect("decide-policy", only_the_sky)
    view.connect("permission-request", permission)
    view.drag_dest_unset()
    view.connect("web-process-terminated", crashed)
    view.load_uri(PAGE)
    return view


def copy_of(view, scale):
    # Shows the picture another screen has already drawn.
    def paint(_area, cr):
        cr.scale(scale, scale)
        Gdk.cairo_set_source_window(cr, view.get_window(), 0, 0)
        cr.get_source().set_filter(cairo.FILTER_BILINEAR)  # the default filter is slow
        cr.paint()
    area = Gtk.DrawingArea()
    area.connect("draw", paint)
    view.connect_after("draw", lambda *_: GLib.idle_add(area.queue_draw) and False)
    return area


def build(*_):
    while windows:
        windows.pop().destroy()
    display = Gdk.Display.get_default()
    areas = [display.get_monitor(i).get_geometry() for i in range(display.get_n_monitors())]
    pages = []  # largest first, so copies are only ever shrunk
    for area in sorted(areas, key=lambda a: -a.width * a.height):
        win = Gtk.Window(title="Live Sky", type_hint=Gdk.WindowTypeHint.DESKTOP, decorated=False,
                         skip_taskbar_hint=True, skip_pager_hint=True, accept_focus=False)
        # A screen of the same shape shows a copy, unless the text would get too small.
        scale, view = next(((area.width / a.width, v) for a, v in pages
                            if abs(a.width * area.height / a.height - area.width) < 2 and area.width >= 0.75 * a.width), (1, None))
        if view:
            win.add(copy_of(view, scale))
        else:
            pages.append((area, sky_page(pages and pages[0][1])))
            win.add(pages[-1][1])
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
        try:
            fetch.refresh()
        except Exception as e:  # a full disk, for example: try again later
            print("refresh", e, flush=True)
        time.sleep(600)


threading.Thread(target=keep_fresh, daemon=True).start()
content.register_script_message_handler("located")
content.connect("script-message-received::located", remember_location)
screen = Gdk.Screen.get_default()
screen.connect("monitors-changed", screens_changed)
screen.connect("size-changed", screens_changed)
build()
Gtk.main()
