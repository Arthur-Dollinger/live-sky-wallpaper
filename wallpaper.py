"""Shows sky.html behind every window. Runs through XWayland, where GNOME honors 'desktop' windows."""
import json, os, threading, time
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
panel = None  # the panel drawn apart from the sky, when screens that share a drawing need it at different places


def only_the_sky(_view, decision, kind):
    # Files dropped on a web view open in it; refuse to leave the sky page.
    if kind != WebKit2.PolicyDecisionType.RESPONSE and \
            decision.get_navigation_action().get_request().get_uri().split("?")[0] != PAGE:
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
        view.load_uri(view.page)
        if panel and panel.view is view:
            panel.page.load_html("<body>", None)
    return False


class Panel:
    # The page sends this panel's content every ten seconds; a small hidden page turns it into a picture.
    def __init__(self, view):
        self.view, self.picture, self.sky, self.now = view, None, None, None
        self.page = WebKit2.WebView(related_view=view)
        self.page.set_background_color(Gdk.RGBA(0, 0, 0, 0))
        self.page.connect("load-changed", lambda _page, event: event == WebKit2.LoadEvent.FINISHED and self.now and self.show(self.now))
        self.window = Gtk.OffscreenWindow()
        self.window.add(self.page)
        self.page.load_html("<body>", None)
        self.window.show_all()

    def show(self, now):
        self.now = now
        self.page.set_size_request(int(now["w"]) + 2, int(now["h"]) + 2)
        self.page.evaluate_javascript("document.body.innerHTML = " + json.dumps(now["html"]), -1, None, None, None, None)
        GLib.timeout_add(300, self.take_picture, now)

    def take_picture(self, now):
        def done(page, result):
            try:
                self.picture, self.x, self.y, self.w, self.h = page.get_snapshot_finish(result), now["x"], now["y"], now["w"], now["h"]
            except GLib.Error:
                pass  # closed or crashed meanwhile; the next one comes in ten seconds
        self.page.get_snapshot(WebKit2.SnapshotRegion.VISIBLE, WebKit2.SnapshotOptions.TRANSPARENT_BACKGROUND, None, done)
        return False

    def keep_sky(self, cr):
        # Keeps the sky behind the panel, for the screens that show the panel elsewhere.
        if not self.sky:
            area = self.view.get_allocation()
            self.sky = self.view.get_window().create_similar_surface(cairo.CONTENT_COLOR, area.width, area.height)
        left, top, right, bottom = cr.clip_extents()
        copy = cairo.Context(self.sky)
        copy.rectangle(left, top, right - left, bottom - top)
        copy.clip()
        copy.rectangle(self.x - 1, self.y - 1, self.w + 2, self.h + 2)
        copy.clip()
        copy.set_source_surface(cr.get_target(), 0, 0)
        copy.paint()

    def paint(self, cr, shift):
        cr.set_source_surface(self.picture, self.x + shift, self.y)
        cr.paint()

    def paint_sky(self, cr):
        cr.set_source_surface(self.sky, 0, 0)
        cr.get_source().set_filter(cairo.FILTER_BILINEAR)
        cr.rectangle(self.x - 1, self.y - 1, self.w + 2, self.h + 2)
        cr.fill()


def panel_changed(_content, result):
    if panel:
        panel.show(json.loads(result.get_js_value().to_string()))


def sky_page(first, address):
    # Pages share one browser engine.
    view = WebKit2.WebView(related_view=first, user_content_manager=content) if first else WebKit2.WebView(user_content_manager=content)
    view.set_background_color(Gdk.RGBA(0.016, 0.024, 0.05, 1))
    view.connect("context-menu", lambda *_: True)
    view.connect("decide-policy", only_the_sky)
    view.connect("permission-request", permission)
    view.drag_dest_unset()
    view.connect("web-process-terminated", crashed)
    view.page = PAGE + address
    view.load_uri(view.page)
    return view


def copy_of(view, scale, shift):
    # Shows the picture another screen has already drawn.
    def paint(_area, cr):
        cr.scale(scale, scale)
        Gdk.cairo_set_source_window(cr, view.get_window(), 0, 0)
        cr.get_source().set_filter(cairo.FILTER_BILINEAR)  # the default filter is slow
        cr.paint()
        if panel and panel.view is view and panel.sky:
            panel.paint_sky(cr)
            panel.paint(cr, shift)
    area = Gtk.DrawingArea()
    area.connect("draw", paint)
    view.connect_after("draw", lambda *_: GLib.idle_add(area.queue_draw) and False)
    return area


def dock_on(monitor):
    # The space Ubuntu's dock takes on this screen, also while it hides itself, so it never covers a panel.
    if not dock_settings:
        return "", 0
    main = dock_settings.get_string("preferred-monitor-by-connector")
    names = [display.get_monitor(i).get_model() for i in range(display.get_n_monitors())]
    here = monitor.get_model() == main if main in names else monitor.is_primary()
    if not here and not dock_settings.get_boolean("multi-monitor"):
        return "", 0
    side = dock_settings.get_string("dock-position").lower()
    return (side, dock_settings.get_int("dash-max-icon-size") + 16) if side != "top" else ("", 0)


def build(*_):
    global panel
    if panel:
        panel.window.destroy()
        panel = None
    while windows:
        windows.pop().destroy()
    monitors = [display.get_monitor(i) for i in range(display.get_n_monitors())]
    groups = []  # screens that share one drawing; largest first, so copies are only ever shrunk
    for area, dock in sorted(((m.get_geometry(), dock_on(m)) for m in monitors), key=lambda s: -s[0].width * s[0].height):
        for group in groups:
            first, first_dock = group[0]
            # Same shape, and the text would not get too small. A dock at the bottom moves both panels, so it needs its own drawing.
            if abs(first.width * area.height / first.height - area.width) < 2 and area.width >= 0.75 * first.width \
                    and (dock == first_dock or "bottom" not in (dock[0], first_dock[0])):
                group.append((area, dock))
                break
        else:
            groups.append([(area, dock)])
    first_view = None
    for group in groups:
        side, space = max((dock for _, dock in group), key=lambda d: d[1])
        apart = any(dock != (side, space) for _, dock in group)
        view = sky_page(first_view, (f"?{side}={space}" if side else "") + (f"&apart={side}" if apart else ""))
        first_view = first_view or view
        shifts = [0 if dock[0] == side else -space if side == "left" else space for _, dock in group]
        if apart:
            panel = Panel(view)
            view.connect_after("draw", draw_panel, shifts[0])
        for i, (area, _) in enumerate(group):
            win = Gtk.Window(title="Live Sky", type_hint=Gdk.WindowTypeHint.DESKTOP, decorated=False,
                             skip_taskbar_hint=True, skip_pager_hint=True, accept_focus=False)
            win.add(copy_of(view, area.width / group[0][0].width, shifts[i]) if i else view)
            win.set_default_size(area.width, area.height)
            win.move(area.x, area.y)
            win.stick()
            win.show_all()
            win.get_window().lower()
            windows.append(win)


def draw_panel(view, cr, shift):
    if panel and panel.view is view and panel.picture:
        panel.keep_sky(cr)
        panel.paint(cr, shift)
    return False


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
content.register_script_message_handler("panel")
content.connect("script-message-received::panel", panel_changed)
display = Gdk.Display.get_default()
dock_settings = None
if Gio.SettingsSchemaSource.get_default().lookup("org.gnome.shell.extensions.dash-to-dock", True):
    dock_settings = Gio.Settings.new("org.gnome.shell.extensions.dash-to-dock")
    for key in ("dock-position", "dash-max-icon-size", "multi-monitor", "preferred-monitor-by-connector"):
        dock_settings.connect("changed::" + key, screens_changed)
screen = Gdk.Screen.get_default()
screen.connect("monitors-changed", screens_changed)
screen.connect("size-changed", screens_changed)
build()
Gtk.main()
