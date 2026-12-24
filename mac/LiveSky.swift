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

class LiveSky: NSObject, NSApplicationDelegate, WKNavigationDelegate, WKScriptMessageHandler, CLLocationManagerDelegate {
    var windows: [NSWindow] = []
    var crashes: [Date] = []
    var pending: Timer?
    let locator = CLLocationManager()
    var place: CLLocationCoordinate2D? // found once per start and never saved
    var asking = false

    func applicationDidFinishLaunching(_: Notification) {
        locator.delegate = self
        locator.desiredAccuracy = kCLLocationAccuracyKilometer
        build()
    }

    // One change sends several notifications, and sizes are only right once they stop.
    func applicationDidChangeScreenParameters(_: Notification) {
        pending?.invalidate()
        pending = Timer.scheduledTimer(withTimeInterval: 1, repeats: false) { _ in self.build() }
    }

    func build() {
        for window in windows {
            (window.contentView as? WKWebView)?.configuration.userContentController.removeAllScriptMessageHandlers()
            window.close()
        }
        windows = NSScreen.screens.map { screen in
            let settings = WKWebViewConfiguration()
            let dock = Int(screen.visibleFrame.minY - screen.frame.minY)
            let aboveDock = "document.documentElement.append(Object.assign(document.createElement('style'), { textContent: ':root { --bottom: \(dock + 20)px !important; }' }));"
            for (script, time) in [(locationBridge, WKUserScriptInjectionTime.atDocumentStart), (aboveDock, .atDocumentEnd)] {
                settings.userContentController.addUserScript(WKUserScript(source: script, injectionTime: time, forMainFrameOnly: true))
            }
            settings.userContentController.add(self, name: "locate")

            let view = WKWebView(frame: NSRect(origin: .zero, size: screen.frame.size), configuration: settings)
            view.navigationDelegate = self
            view.setValue(false, forKey: "drawsBackground") // no white flash while the page loads
            view.loadFileURL(page, allowingReadAccessTo: folder)

            let window = NSWindow(contentRect: screen.frame, styleMask: .borderless, backing: .buffered, defer: false)
            window.isReleasedWhenClosed = false
            window.backgroundColor = NSColor(red: 0.016, green: 0.024, blue: 0.05, alpha: 1)
            window.level = NSWindow.Level(Int(CGWindowLevelForKey(.desktopWindow)) + 1)
            window.collectionBehavior = [.canJoinAllSpaces, .stationary, .ignoresCycle]
            window.ignoresMouseEvents = true
            window.canHide = false
            window.contentView = view
            window.setFrame(screen.frame, display: true)
            window.orderFront(nil)
            return window
        }
    }

    func webView(_: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        decisionHandler(action.request.url == page ? .allow : .cancel)
    }

    // Reload after 2, 4, 8... seconds, and give up after five crashes within ten minutes.
    func webViewWebContentProcessDidTerminate(_ view: WKWebView) {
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
        for window in windows {
            (window.contentView as? WKWebView)?.evaluateJavaScript("window.macLocation?.\(call); delete window.macLocation;")
        }
    }
}

let app = NSApplication.shared
let sky = LiveSky()
app.delegate = sky
app.setActivationPolicy(.accessory)
app.run()
