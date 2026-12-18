"""zoceh: haversine count.

Reads points, one ``lat,lon`` (or ``lat lon``) pair per line, in decimal
degrees, and reports each with its great-circle (haversine) distance from the
previous valid point. ``pass``: in range. ``repair``: latitude and longitude
look swapped, or the longitude is outside -180..180; --write fixes it.
``note``: not a pair of numbers, or latitude out of range and not swappable.

>>> round(haversine((0, 0), (0, 1)), 1)
111.2
>>> round(haversine((51.5074, -0.1278), (48.8566, 2.3522)))
344
>>> check("48.85, 2.35")
('pass', (48.85, 2.35))
>>> check("148.85, 2.35")
('repair', (2.35, 148.85))
>>> check("10, 190")
('repair', (10.0, -170.0))
>>> check("95, 190")[0], check("x, y")[0], check("1")[0]
('note', 'note', 'note')
>>> import tempfile, os
>>> p = os.path.join(tempfile.mkdtemp(), "p.geo")
>>> _ = open(p, "w").write("0, 0\\n0, 1\\n148.85, 2.35\\nbad\\n")
>>> run([p])
zoceh [pass] point #1: 0, 0
zoceh [pass] point #2: 0, 1 (111.2 km)
zoceh [repair] point #3: 148.85, 2.35 (16431.7 km)
zoceh [note] point #4: bad
1
>>> run(["--format ndjson", "--limit", "2", p])
{"point": 1, "status": "pass", "text": "0, 0"}
{"point": 2, "status": "pass", "text": "0, 1", "km": 111.2}
0
>>> run(["--write", p]) and None
zoceh [pass] point #1: 0, 0
zoceh [pass] point #2: 0, 1 (111.2 km)
zoceh [repair] point #3: 148.85, 2.35 (16431.7 km)
zoceh [note] point #4: bad
>>> open(p + ".fixed").read().splitlines()
['0, 0', '0, 1', '2.35, 148.85', 'bad']
>>> run([])
2
"""
import json
import math
import sys

VERSION = "0.3.6"
USAGE = "usage: zoceh [--format ndjson] [--limit N] [--write] FILE|-"
EARTH_KM = 6371.0088


def haversine(a, b):
    """Great-circle distance in km between two (lat, lon) points in degrees."""
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * EARTH_KM * math.asin(math.sqrt(h))


def check(line):
    """Return (status, (lat, lon)) or (status, status) for a note."""
    parts = line.replace(",", " ").split()
    try:
        if len(parts) != 2:
            raise ValueError
        lat, lon = float(parts[0]), float(parts[1])
        if not (math.isfinite(lat) and math.isfinite(lon)):
            raise ValueError
    except ValueError:
        return "note", "note"
    fixed = False
    if abs(lat) > 90 and abs(lon) <= 90:
        lat, lon, fixed = lon, lat, True
    if abs(lat) > 90:
        return "note", "note"
    if not -180 <= lon <= 180:
        lon, fixed = (lon + 180) % 360 - 180, True
    return ("repair" if fixed else "pass"), (lat, lon)


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    write = use_stdin = as_json = False
    limit, paths = None, []
    args = [p for a in argv for p in (a.split() if a.startswith("--") else [a])]
    while args:
        a = args.pop(0)
        if a == "--write":
            write = True
        elif a == "-":
            use_stdin = True
        elif a == "--format":
            if not args or args.pop(0) != "ndjson":
                print("zoceh: --format only supports ndjson", file=sys.stderr)
                return 2
            as_json = True
        elif a == "--limit":
            try:
                limit = int(args.pop(0))
                assert limit > 0
            except (IndexError, ValueError, AssertionError):
                print("zoceh: --limit needs a positive integer", file=sys.stderr)
                return 2
        elif a.startswith("--"):
            print("zoceh: unknown flag " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not use_stdin and len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if use_stdin else open(paths[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as exc:
        print("zoceh: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    prev, out, findings = None, [], 0
    for n, line in enumerate(lines[:limit], 1):
        status, pt = check(line)
        km = None
        if status != "note":
            if prev is not None:
                km = round(haversine(prev, pt), 1)
            prev = pt
        text_out = line if status != "repair" else "%s, %s" % (("%.6f" % pt[0]).rstrip("0").rstrip("."), ("%.6f" % pt[1]).rstrip("0").rstrip("."))
        out.append(text_out if status == "repair" else line)
        findings += status != "pass"
        if as_json:
            extra = {"km": km} if km is not None else {}
            print(json.dumps({"point": n, "status": status, "text": line[:70], **extra}))
        else:
            print("zoceh [%s] point #%d: %s%s" % (status, n, line[:70], " (%.1f km)" % km if km is not None else ""))
    if write and not use_stdin:
        with open(paths[0] + ".fixed", "w", encoding="utf-8") as fh:
            fh.write("".join(l + "\n" for l in out))
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
