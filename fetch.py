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


def bodies(names, old):
    """Tracks by name, and whether all are new. A body that fails keeps its old track."""
    out, complete = dict(old), True
    for target, name in names.items():
        if old.get(name) and old[name][0][0] / 1000 > time.time() - 6 * HOUR:
            continue  # loaded a moment ago; only the failed ones are being retried
        try:
            out[name] = horizons(target)
        except Exception as e:
            complete = False
            print(name, e, flush=True)
    if not out:
        raise RuntimeError("no body could be loaded")
    return out, complete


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
        if len(lines) < 3:  # CelesTrak sends some errors as plain text
            raise ValueError(f"CelesTrak {group}: {' '.join(lines)[:200]}")
        for name, a, b in zip(lines[::3], lines[1::3], lines[2::3]):
            if not (a.startswith("1 ") and b.startswith("2 ")):
                raise ValueError(f"CelesTrak {group}: unexpected reply {name[:200]}")
            out[a[2:7]] = [name.strip(), a.strip(), b.strip(), group]
    return list(out.values())


SOURCES = {"planets": (24 * HOUR, lambda old: bodies(PLANETS, old)), "missions": (24 * HOUR, lambda old: bodies(MISSIONS, old)),
           "asteroids": (12 * HOUR, lambda old: (asteroids(), True)), "satellites": (6 * HOUR, lambda old: (satellites(), True))}


def refresh():
    try:
        cache = json.loads(CACHE.read_text())
    except (OSError, ValueError):  # missing or damaged: start again
        cache = {}
    for key, (max_age, load) in SOURCES.items():
        if time.time() - cache.get(key, {}).get("at", 0) < max_age:
            continue
        try:
            data, complete = load(cache.get(key, {}).get("data", {}))
            cache[key] = {"at": time.time() if complete else 0, "data": data}  # 0: try again next time
        except Exception as e:  # offline or refused: keep the previous copy
            print(key, e, flush=True)
    for path, text in ((CACHE, json.dumps(cache)), (DIR / "data.js", f"window.SKY={json.dumps(cache)};")):
        tmp = path.with_suffix(".tmp")
        tmp.write_text(text)
        tmp.replace(path)


if __name__ == "__main__":
    refresh()
