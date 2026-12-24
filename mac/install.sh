#!/bin/bash
# Builds and installs Live Sky for the current user on a Mac. Run again to change the location or update.
set -e
cd "$(dirname "$0")"
FILES="$HOME/Library/Application Support/live-sky"
APP="$HOME/Applications/Live Sky.app"
AGENT="$HOME/Library/LaunchAgents/io.github.arthur-dollinger.LiveSky.plist"

if ! xcode-select -p >/dev/null 2>&1; then
  echo "Apple's free command line tools are missing. Install them, then run this again:"
  echo "  xcode-select --install"
  exit 1
fi

read -rp "Use this Mac's location, checked once each time the wallpaper starts? [y/N] " AUTO
echo "Now type your location. It is also used whenever the Mac cannot find it."
read -rp "Name of your place (for example Oslo): " NAME
read -rp "Latitude, south is negative (for example 59.91): " LAT
read -rp "Longitude, west is negative (for example 10.75): " LON
read -rp "Language: en, pt, es, fr, de or it (press Enter for the system language): " LANGUAGE_CODE

echo "Building the app..."
BUILD="$(mktemp -d)"
trap 'rm -rf "$BUILD"' EXIT
mkdir -p "$BUILD/Live Sky.app/Contents/MacOS"
cp Info.plist "$BUILD/Live Sky.app/Contents/"
xcrun swiftc -O -swift-version 5 LiveSky.swift -o "$BUILD/Live Sky.app/Contents/MacOS/LiveSky"
codesign --force --sign - "$BUILD/Live Sky.app"

mkdir -p "$FILES" "$HOME/Applications" "$HOME/Library/LaunchAgents"
osascript -l JavaScript - "$FILES/config.js" "$NAME" "$LAT" "$LON" "$AUTO" "$LANGUAGE_CODE" >/dev/null <<'JS'
function run([path, name, lat, lon, auto, lang]) {
  ObjC.import("Foundation");
  lang = lang.trim().toLowerCase() || "auto";
  if (!["auto", "en", "pt", "es", "fr", "de", "it"].includes(lang)) throw new Error("The language must be en, pt, es, fr, de or it.");
  [lat, lon] = [lat, lon].map(x => x.trim() ? Number(x.replace(",", ".")) : NaN);
  if (!(Math.abs(lat) <= 90 && Math.abs(lon) <= 180)) throw new Error("Latitude must be a number within 90 and longitude within 180.");
  let config = { data: "https://arthur-dollinger.github.io/live-sky-wallpaper/cache.json" };
  if ($.NSFileManager.defaultManager.fileExistsAtPath(path)) { // keep settings added by hand, such as weather: false
    const old = $.NSString.stringWithContentsOfFileEncodingError(path, $.NSUTF8StringEncoding, null).js;
    try { Object.assign(config, new Function("window", old + "\n;return window.CONFIG")({})); }
    catch (e) { throw new Error(`Cannot read your settings in ${path}: ${e.message}. Fix or delete that file, then run this again.`); }
  }
  Object.assign(config, { name, lat, lon, auto: auto.toLowerCase().startsWith("y"), lang });
  if (!$(`window.CONFIG = ${JSON.stringify(config)};\n`).writeToFileAtomicallyEncodingError(path, true, $.NSUTF8StringEncoding, null)) throw new Error("Cannot write " + path);
}
JS
cp -R ../sky.html ../lib "$FILES/"

pkill -x LiveSky || true
rm -rf "$APP"
cp -R "$BUILD/Live Sky.app" "$APP"
cat > "$AGENT" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>io.github.arthur-dollinger.LiveSky</string>
  <key>ProgramArguments</key>
  <array><string>/usr/bin/open</string><string>-g</string><string>$APP</string></array>
  <key>RunAtLoad</key><true/>
</dict>
</plist>
P
sleep 1
open -g "$APP"
echo "Installed and started. It also starts by itself when you log in."
