"""Downloads sky data into data.js. Positions are geocentric: the observer's location is never sent."""
import json, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

DIR = Path(__file__).parent
CACHE = DIR / "cache.json"
HOUR = 3600
PLANETS = {"10": "Sun", "301": "Moon", "199": "Mercury", "299": "Venus", "499": "Mars",
           "599": "Jupiter", "699": "Saturn", "799": "Uranus", "899": "Neptune",
           "1;": "Ceres", "2;": "Pallas", "4;": "Vesta"}
MISSIONS = {"-31": "Voyager 1", "-32": "Voyager 2", "-98": "New Horizons", "-170": "James Webb",
            "-61": "Juno", "-96": "Parker Solar Probe", "-28": "JUICE", "-159": "Europa Clipper",
            "-144": "Solar Orbiter", "-49": "Lucy", "-255": "Psyche"}


def get(url, **params):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=40) as r:
        return r.read().decode()


def horizons(target):
    """Hourly rows for 3 days: [unix ms, RA deg, Dec deg, distance au, illuminated %, magnitude]."""
    now = datetime.now(timezone.utc)
    text = get("https://ssd.jpl.nasa.gov/api/horizons.api", format="text", COMMAND=f"'{target}'",
               OBJ_DATA="'NO'", EPHEM_TYPE="'OBSERVER'", CENTER="'500@399'",
               START_TIME=f"'{now - timedelta(hours=2):%Y-%m-%d %H:00}'",
               STOP_TIME=f"'{now + timedelta(days=3):%Y-%m-%d %H:00}'",
               STEP_SIZE="'1h'", QUANTITIES="'2,9,10,20'", ANG_FORMAT="'DEG'", CSV_FORMAT="'YES'")
    if "$$SOE" not in text:
        raise ValueError(f"Horizons {target}: {text.strip()[-200:]}")
    number = lambda x: None if x == "n.a." else float(x)
    rows = []
    for line in text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines():
        c = [x.strip() for x in line.split(",")]
        t = datetime.strptime(c[0], "%Y-%b-%d %H:%M").replace(tzinfo=timezone.utc)
        rows.append([int(t.timestamp() * 1000), float(c[3]), float(c[4]), float(c[8]),
                     number(c[7]), number(c[5])])  # c[6] is surface brightness
    return rows


def bodies(names):
    out = {}
    for target, name in names.items():
        try:
            out[name] = horizons(target)
        except Exception as e:
            print(name, e, flush=True)
    if not out:
        raise RuntimeError("no body could be loaded")
    return out


def asteroids():
    d = json.loads(get("https://ssd-api.jpl.nasa.gov/cad.api", **{
        "dist-max": "0.05", "date-min": "now", "date-max": "+7", "sort": "dist", "limit": "8"}))
    out = []
    for row in d.get("data", []):
        r = dict(zip(d["fields"], row))
        t = datetime.strptime(r["cd"], "%Y-%b-%d %H:%M").replace(tzinfo=timezone.utc)
        item = {"name": r["des"], "t": int(t.timestamp() * 1000), "au": float(r["dist"]),
                "h": float(r["h"]) if r["h"] else None, "track": None}
        try:
            item["track"] = horizons(f"DES={r['des']};")
        except Exception as e:
            print(r["des"], e, flush=True)
        out.append(item)
    return out


def satellites():
    out = {}
    for group in ("visual", "stations"):
        lines = get("https://celestrak.org/NORAD/elements/gp.php", GROUP=group, FORMAT="tle").splitlines()
        for name, a, b in zip(lines[::3], lines[1::3], lines[2::3]):
            out[a[2:7]] = [name.strip(), a.strip(), b.strip(), group]
    return list(out.values())


SOURCES = {"planets": (24 * HOUR, lambda: bodies(PLANETS)), "missions": (24 * HOUR, lambda: bodies(MISSIONS)),
           "asteroids": (12 * HOUR, asteroids), "satellites": (6 * HOUR, satellites)}


def refresh():
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    for key, (max_age, load) in SOURCES.items():
        if time.time() - cache.get(key, {}).get("at", 0) < max_age:
            continue
        try:
            cache[key] = {"at": time.time(), "data": load()}
        except Exception as e:  # offline or refused: keep the previous copy
            print(key, e, flush=True)
    for path, text in ((CACHE, json.dumps(cache)), (DIR / "data.js", f"window.SKY={json.dumps(cache)};")):
        tmp = path.with_suffix(".tmp")
        tmp.write_text(text)
        tmp.replace(path)


if __name__ == "__main__":
    refresh()
