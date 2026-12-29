#!/bin/bash
# Installs Live Sky for the current user. Run again to change the location or update.
set -e
cd "$(dirname "$0")"
APP="$HOME/.local/share/live-sky"
EXT="$HOME/.local/share/gnome-shell/extensions/live-sky@local"

if ! /usr/bin/python3 -c 'import gi; gi.require_foreign("cairo"); gi.require_version("Gtk", "3.0"); gi.require_version("WebKit2", "4.1"); from gi.repository import Gtk, WebKit2' 2>/dev/null; then
  echo "Missing packages. Install them, then run this again:"
  echo "  sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-webkit2-4.1"
  exit 1
fi

read -rp "Use this computer's location, checked once each time the wallpaper starts? [y/N] " AUTO
echo "Now type your location. It is also used whenever the computer cannot find it."
read -rp "Name of your place (for example Oslo): " NAME
read -rp "Latitude, south is negative (for example 59.91): " LAT
read -rp "Longitude, west is negative (for example 10.75): " LON
read -rp "Language: en, pt, es, fr, de or it (press Enter for the system language): " LANGUAGE_CODE
mkdir -p "$APP" "$EXT" "$HOME/.config/autostart"
/usr/bin/python3 - "$APP/config.js" "$NAME" "$LAT" "$LON" "$AUTO" "$LANGUAGE_CODE" <<'PY'
import json, os, sys
import gi
gi.require_version("JavaScriptCore", "4.1")
from gi.repository import JavaScriptCore
path, name, lat, lon, auto, lang = sys.argv[1:]
if lang.strip().lower() not in ("", "en", "pt", "es", "fr", "de", "it"):
    sys.exit("The language must be en, pt, es, fr, de or it.")
lat, lon = (float(x.replace(",", ".")) for x in (lat, lon))
if abs(lat) > 90 or abs(lon) > 180:
    sys.exit("Latitude must be within 90 and longitude within 180.")
config = {}
if os.path.exists(path):  # keep settings added by hand, such as weather: false
    js = JavaScriptCore.Context()
    old = js.evaluate("var window = {};" + open(path).read() + "\n;JSON.stringify(window.CONFIG || {})", -1)
    if js.get_exception():
        sys.exit(f"Cannot read your settings in {path}: {js.get_exception().get_message()}. Fix or delete that file, then run this again.")
    config = json.loads(old.to_string())
config.update(name=name, lat=lat, lon=lon, auto=auto.lower().startswith("y"), lang=lang.strip().lower() or "auto")
with open(path, "w") as f:
    f.write(f"window.CONFIG = {json.dumps(config, ensure_ascii=False)};\n")
PY
cp -r sky.html fetch.py wallpaper.py lib "$APP/"
cp extension/* "$EXT/"
cat > "$HOME/.config/autostart/live-sky.desktop" <<D
[Desktop Entry]
Type=Application
Name=Live Sky wallpaper
Exec=/usr/bin/python3 "$APP/wallpaper.py"
D
mkdir -p "$HOME/.local/share/applications"
(cat "$HOME/.config/autostart/live-sky.desktop"; echo "NoDisplay=true"; echo "X-Geoclue-Reason=To show the sky above you") > "$HOME/.local/share/applications/io.github.arthur_dollinger.LiveSky.desktop"
/usr/bin/python3 - <<'PY'
import ast, subprocess
key = ["org.gnome.shell", "enabled-extensions"]
now = subprocess.run(["gsettings", "get", *key], capture_output=True, text=True, check=True).stdout
uuids = ast.literal_eval(now.replace("@as ", ""))
if "live-sky@local" not in uuids:
    subprocess.run(["gsettings", "set", *key, str(uuids + ["live-sky@local"])], check=True)
PY
if [[ "$AUTO" == [yY]* && "$(gsettings get org.gnome.system.location enabled)" != true ]]; then
  echo "Location is switched off in Ubuntu. Turn it on under Settings > Privacy & Security > Location."
fi
echo "Installed. Log out and back in to start it. Super+F11 hides or shows the desktop icons."
