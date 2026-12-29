// Shows sky.html on every screen, above the normal wallpaper and below the desktop icons.
import Cocoa
import CoreLocation
import WebKit

let folder = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent("Library/Application Support/live-sky")
let page = folder.appendingPathComponent("sky.html")

// The page asks for the location the normal way, and macOS answers through this app.
let locationBridge = """
Object.defineProperty(navigator, "geolocation", { value: { getCurrentPosition(found, failed) {
  window.macLocation = { found: (latitude, longitude) => found({ coords: { latitude, longitude } }), failed };
  webkit.messageHandlers.locate.postMessage("");
} } });
"""

// Opens a linked window for each extra screen of the same shape, and paints the finished picture in it.
func copyScript(_ count: Int) -> String { """
if (!window.opener) {
  const copies = [], again = () => { lastBack = 0; $("left").innerHTML = ""; };
  const paint = id => copies.filter(w => !w.document.hidden).forEach(w => {
    const from = $(id), to = w.document.getElementById(id);
    if (!from.getContext) { to.innerHTML = from.innerHTML; to.className = from.className; to.style.cssText = from.style.cssText; return; }
    if (to.width !== from.width || to.height !== from.height) { to.width = from.width; to.height = from.height; }
    const g = to.getContext("2d"); g.globalCompositeOperation = "copy"; g.drawImage(from, 0, 0);
  });
  const { drawBack, drawFront, drawPanels } = window;
  window.drawBack = t => { drawBack(t); paint("back"); };
  window.drawFront = t => { drawFront(t); paint("front"); };
  window.drawPanels = t => { drawPanels(t); paint("left"); paint("right"); };
  for (let i = 0; i < \(count); i++) {
    const w = open("about:blank");
    if (!w) break;
    for (const part of document.querySelectorAll("style")) w.document.head.append(w.document.importNode(part, true));
    for (const id of ["back", "front", "left", "right"]) w.document.body.append(w.document.importNode($(id), true));
    w.document.addEventListener("visibilitychange", again);
    copies.push(w);
  }
  again();
}
""" }

class LiveSky: NSObject, NSApplicationDelegate, WKNavigationDelegate, WKUIDelegate, WKScriptMessageHandler, CLLocationManagerDelegate {
    // Screens of the same shape. The first view runs the page and the others show copies of its picture.
    class Group {
        var views: [WKWebView] = [], windows: [NSWindow] = []
    }
    var groups: [Group] = []
    var crashes: [Date] = []
    var pending: Timer?
    let locator = CLLocationManager()
    var place: CLLocationCoordinate2D? // found once per start and never saved
    var asking = false

    func applicationDidFinishLaunching(_: Notification) {
        locator.delegate = self
        locator.desiredAccuracy = kCLLocationAccuracyKilometer
        NotificationCenter.default.addObserver(forName: NSWindow.didChangeOcclusionStateNotification, object: nil, queue: .main) { _ in self.arrange() }
        build()
    }

    // One change sends several notifications, and sizes are only right once they stop.
    func applicationDidChangeScreenParameters(_: Notification) {
        pending?.invalidate()
        pending = Timer.scheduledTimer(withTimeInterval: 1, repeats: false) { _ in self.build() }
    }

    func build() {
        for group in groups {
            group.views.first?.configuration.userContentController.removeAllScriptMessageHandlers()
            group.windows.forEach { $0.close() }
        }
        var shapes: [[NSScreen]] = [] // largest first, so copies are only ever shrunk
        for screen in NSScreen.screens.sorted(by: { $0.frame.width * $0.backingScaleFactor > $1.frame.width * $1.backingScaleFactor }) {
            let size = screen.frame.size
            // A screen of the same shape shows a copy, unless the text would get too small or the picture blurry.
            if let i = shapes.firstIndex(where: { let first = $0[0].frame.size
                return abs(first.width * size.height / first.height - size.width) < 2 && size.width >= 0.75 * first.width && size.width <= first.width }) {
                shapes[i].append(screen)
            } else {
                shapes.append([screen])
            }
        }
        groups = shapes.map { screens in
            let group = Group()
            group.windows = screens.map(window)
            group.views = [skyPage(size: screens[0].frame.size, dock: (bottom: screens.map { Int($0.visibleFrame.minY - $0.frame.minY) }.max()!,
                left: screens.map { Int($0.visibleFrame.minX - $0.frame.minX) }.max()!, right: screens.map { Int($0.frame.maxX - $0.visibleFrame.maxX) }.max()!), copies: screens.count - 1)]
            return group
        }
        arrange()
    }

    func skyPage(size: NSSize, dock: (bottom: Int, left: Int, right: Int), copies: Int) -> WKWebView {
        let settings = WKWebViewConfiguration()
        let besideDock = "document.documentElement.append(Object.assign(document.createElement('style'), { textContent: ':root { --bottom: \(dock.bottom + 20)px !important; --dock-left: \(dock.left)px !important; --dock-right: \(dock.right)px !important; }' }));"
        for (script, time) in [(locationBridge, WKUserScriptInjectionTime.atDocumentStart), (besideDock, .atDocumentEnd), (copyScript(copies), .atDocumentEnd)] {
            settings.userContentController.addUserScript(WKUserScript(source: script, injectionTime: time, forMainFrameOnly: true))
        }
        settings.userContentController.add(self, name: "locate")
        settings.preferences.javaScriptCanOpenWindowsAutomatically = true

        let view = WKWebView(frame: NSRect(origin: .zero, size: size), configuration: settings)
        view.navigationDelegate = self
        view.uiDelegate = self
        view.setValue(false, forKey: "drawsBackground") // no white flash while the page loads
        view.loadFileURL(page, allowingReadAccessTo: folder)
        return view
    }

    func window(on screen: NSScreen) -> NSWindow {
        let window = NSWindow(contentRect: screen.frame, styleMask: .borderless, backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        window.backgroundColor = NSColor(red: 0.016, green: 0.024, blue: 0.05, alpha: 1)
        window.level = NSWindow.Level(Int(CGWindowLevelForKey(.desktopWindow)) + 1)
        window.collectionBehavior = [.canJoinAllSpaces, .stationary, .ignoresCycle]
        window.ignoresMouseEvents = true
        window.canHide = false
        window.setFrame(screen.frame, display: true)
        window.orderFront(nil)
        return window
    }

    // The page opened a linked window for one more screen.
    func webView(_ page: WKWebView, createWebViewWith settings: WKWebViewConfiguration, for _: WKNavigationAction, windowFeatures _: WKWindowFeatures) -> WKWebView? {
        guard let group = groups.first(where: { $0.views.first === page }), group.views.count < group.windows.count else { return nil }
        let copy = WKWebView(frame: page.frame, configuration: settings)
        copy.setValue(false, forKey: "drawsBackground")
        group.views.append(copy)
        DispatchQueue.main.async { self.arrange() }
        return copy
    }

    // macOS pauses a page whose window is covered, so the page itself moves to a screen that can be seen.
    func arrange() {
        for group in groups {
            var windows = group.windows
            if let seen = windows.firstIndex(where: { $0.occlusionState.contains(.visible) }) { windows.swapAt(0, seen) }
            for (view, window) in zip(group.views, windows) where view.window !== window {
                guard let content = window.contentView else { continue }
                view.frame = content.bounds
                view.pageZoom = window.frame.width / group.windows[0].frame.width
                content.addSubview(view)
            }
        }
    }

    func webView(_: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        decisionHandler(action.request.url == page ? .allow : .cancel)
    }

    // Reload after 2, 4, 8... seconds, and give up after five crashes within ten minutes.
    func webViewWebContentProcessDidTerminate(_ view: WKWebView) {
        if let group = groups.first(where: { $0.views.first === view }) { // the reloaded page opens its copies again
            group.views.dropFirst().forEach { $0.removeFromSuperview() }
            group.views = [view]
        }
        crashes = crashes.filter { $0.timeIntervalSinceNow > -600 } + [Date()]
        if crashes.count > 5 { return NSLog("The sky page keeps crashing; not reloading it again.") }
        DispatchQueue.main.asyncAfter(deadline: .now() + pow(2, Double(crashes.count))) { view.loadFileURL(page, allowingReadAccessTo: folder) }
    }

    func userContentController(_: WKUserContentController, didReceive _: WKScriptMessage) {
        if place != nil { return answer() }
        asking = true
        locate()
    }

    func locate() {
        switch locator.authorizationStatus {
        case .notDetermined: locator.requestWhenInUseAuthorization()
        case .denied, .restricted: answer()
        default: locator.requestLocation()
        }
    }

    func locationManagerDidChangeAuthorization(_: CLLocationManager) {
        if asking && locator.authorizationStatus != .notDetermined { locate() }
    }

    func locationManager(_: CLLocationManager, didUpdateLocations found: [CLLocation]) {
        place = found.last?.coordinate
        answer()
    }

    func locationManager(_: CLLocationManager, didFailWithError error: Error) {
        NSLog("Location: %@", error.localizedDescription)
        answer()
    }

    func answer() {
        asking = false
        let call = place.map { "found(\($0.latitude), \($0.longitude))" } ?? "failed()"
        for group in groups {
            group.views.first?.evaluateJavaScript("window.macLocation?.\(call); delete window.macLocation;")
        }
    }
}

let app = NSApplication.shared
let sky = LiveSky()
app.delegate = sky
app.setActivationPolicy(.accessory)
app.run()
