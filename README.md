# zoceh

zoceh is a Python utility that inspects geographic coordinates for haversine count issues and returns a precise exit code.

zoceh - haversine count for geographic coordinates, in Python


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about haversine count
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/gomyx/zoceh/releases) and [wiki](https://github.com/gomyx/zoceh/wiki)

## Motivation

Background. GeoJSON puts longitude before latitude, the reverse of most maps. On top of that, distance on a sphere is not Euclidean; haversine is the usual approximation.

## Running it

```sh
python -m zoceh sample.geo
```

From code:

```python
from main import run

code = run(["--format ndjson", "sample.geo"])
raise SystemExit(code)
```

Exit codes: 0 clean, 1 findings, 2 unreadable input.

## What it catches

- Degrees-minutes-seconds strings use several symbol conventions.
- Polygons that cross the antimeridian need special handling.
- Ring winding order matters in GeoJSON RFC 7946.
- WGS84 and web mercator coordinates look alike but are not interchangeable.

## Getting it

```sh
pip install git+https://github.com/gomyx/zoceh
```

Single file, standard library only. Works on Python 3.10 or newer.

## Flags

| Option | Effect |
|---|---|
| `--format ndjson` | one JSON object per finding |
| `--limit N` | inspect at most N points |
| `--write` | save a repaired copy as <input>.fixed |

## Known gaps

Only the common dialects are covered; exotic ones are reported as unknown.

## Helping out

If it mis-reports something, attach the input; that is all I need.

## Notes on geographic coordinates

GeoJSON puts longitude before latitude, the reverse of most maps. Distance on a sphere is not Euclidean; haversine is the usual approximation. Degrees-minutes-seconds strings use several symbol conventions. Polygons that cross the antimeridian need special handling. Ring winding order matters in GeoJSON RFC 7946. WGS84 and web mercator coordinates look alike but are not interchangeable.

## Sample output

```
zoceh [repair] point #1: GeoJSON puts longitude before latitude, the reverse of most 
zoceh [pass] point #2: distance on a sphere is not Euclidean; haversine is the usua
zoceh [pass] point #3: degrees-minutes-seconds strings use several symbol conventio
zoceh [repair] point #4: polygons that cross the antimeridian need special handling
zoceh [repair] point #5: ring winding order matters in GeoJSON RFC 7946
zoceh [note] point #6: WGS84 and web mercator coordinates look alike but are not in
zoceh [repair] point #7: GeoJSON puts longitude before latitude, the reverse of most 
zoceh [pass] point #8: distance on a sphere is not Euclidean; haversine is the usua
```

## Tests

Each rule has a fixture under tests/ and an expected report; the runner diffs them exactly. A fixed bug gets a new fixture.

## Choices made

Flags only, no config file. Ambiguity is reported, never guessed. Strict by default, with flags to loosen.

## History

- v0.1.0: initial tagged release.
