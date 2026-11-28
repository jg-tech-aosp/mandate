import json
import re
import zipfile
from pathlib import Path

from shapely.geometry import Polygon, box, mapping, shape
from shapely.ops import unary_union


ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
PLACE_DIR = DIST / "places"
TILE_DEGREES = 5
CORE_MAP_POPULATION = 70_000

COUNTRY_CODES = "AL AD AT BY BE BA BG HR CY CZ DK EE FI FR DE GR HU IS IE XK LV LI LT LU MT MD MC ME NL MK NO PL PT RO RU SM RS SK SI ES SE CH TR UA GB VA GE AM AZ".split()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def load_game_profile():
    source = (DIST / "game.js").read_text(encoding="utf-8")
    match = re.search(r"const profile=(\{[^;]+\});", source)
    if not match:
        raise RuntimeError("Could not find the country profile in dist/game.js")
    json_source = re.sub(r"([,{])([A-Z]{2}):", r'\1"\2":', match.group(1))
    return json.loads(json_source)


def prepare_countries():
    source_path = ROOT / "countries-source.geojson"
    if not source_path.exists():
        raise FileNotFoundError(f"Missing {source_path.name}; download the documented geo-countries source first.")
    source = json.loads(source_path.read_text(encoding="utf-8"))
    features = []
    for feature in source["features"]:
        properties = feature["properties"]
        code = "XK" if properties["name"] == "Kosovo" else properties["ISO3166-1-Alpha-2"]
        if code not in COUNTRY_CODES:
            continue
        geometry = shape(feature["geometry"]).intersection(box(-26, 33, 64, 72)).simplify(.018, preserve_topology=True)
        if geometry.is_empty:
            continue
        features.append({"type": "Feature", "properties": {"code": code, "name": properties["name"]}, "geometry": mapping(geometry)})

    cyprus = next(feature for feature in features if feature["properties"]["code"] == "CY")
    additions = [shape(feature["geometry"]) for feature in source["features"] if feature["properties"]["name"] in ["Northern Cyprus", "Cyprus No Mans Area"]]
    cyprus["geometry"] = mapping(unary_union([shape(cyprus["geometry"])] + additions).simplify(.018, preserve_topology=True))

    ukraine = next(feature for feature in features if feature["properties"]["code"] == "UA")
    russia = next(feature for feature in features if feature["properties"]["code"] == "RU")
    crimea = shape(russia["geometry"]).intersection(Polygon([(32.4, 46.1), (33.5, 46.25), (34.5, 46.2), (35.5, 46.3), (36.8, 45.8), (36.7, 44.2), (32.2, 44.1)]))
    ukraine["geometry"] = mapping(shape(ukraine["geometry"]).union(crimea))
    russia["geometry"] = mapping(shape(russia["geometry"]).difference(crimea))
    write_json(DIST / "countries.json", {"type": "FeatureCollection", "features": features})
    return len(features)


def prepare_places(profile):
    source_path = ROOT / "cities.zip"
    if not source_path.exists():
        raise FileNotFoundError(f"Missing {source_path.name}; download the documented GeoNames cities500 source first.")
    places = []
    with zipfile.ZipFile(source_path) as archive:
        for line in archive.read("cities500.txt").decode("utf-8").splitlines():
            row = line.split("\t")
            latitude, longitude, population = float(row[4]), float(row[5]), int(row[14])
            country = row[8]
            if country in COUNTRY_CODES and -26 < longitude < 64 and 33 < latitude < 72:
                places.append([row[1], round(longitude, 4), round(latitude, 4), population, country, row[7] == "PPLC"])
    places.sort(key=lambda place: (not place[5], -place[3]))

    # Keep capital, major-map, morale and deployment candidates in the small startup file.
    home_candidates = {}
    for place in places:
        if place[3] >= 10_000:
            home_candidates.setdefault(place[4], []).append(place)
    home_points = {tuple(place) for candidates in home_candidates.values() for place in sorted(candidates, key=lambda item: -item[3])[:300]}
    core, tiles = [], {}
    for place in places:
        country_population = (profile.get(place[4]) or [0, 1])[1] * 1_000_000
        strategic_city = place[5] or place[3] >= country_population * .01
        core_map_city = place[3] >= CORE_MAP_POPULATION
        home_point = tuple(place) in home_points
        if strategic_city or core_map_city or home_point:
            core.append(place)
            continue
        tile_x = int((place[1] + 180) // TILE_DEGREES)
        tile_y = int((place[2] + 90) // TILE_DEGREES)
        key = f"{tile_x},{tile_y}"
        tiles.setdefault(key, []).append(place)

    PLACE_DIR.mkdir(parents=True, exist_ok=True)
    for old_file in PLACE_DIR.glob("*.json"):
        old_file.unlink()
    core_path = "places/core.json"
    write_json(DIST / core_path, core)
    tile_paths = {}
    for key, rows in sorted(tiles.items()):
        x, y = (int(value) for value in key.split(","))
        relative_path = f"places/tile-{x:02d}-{y:02d}.json"
        write_json(DIST / relative_path, rows)
        tile_paths[key] = relative_path

    parts = [core_path] + [tile_paths[key] for key in sorted(tile_paths, key=lambda value: tuple(map(int, value.split(","))))]
    write_json(DIST / "places.json", {
        "version": 2,
        "count": len(places),
        "core": core_path,
        "coreCount": len(core),
        "tileDegrees": TILE_DEGREES,
        "tiles": tile_paths,
        "parts": parts,
    })
    return len(places), len(core), len(tiles)


if __name__ == "__main__":
    profile = load_game_profile()
    country_count = prepare_countries()
    place_count, core_count, tile_count = prepare_places(profile)
    print(f"{country_count} countries; {place_count} settlements ({core_count} startup records; {tile_count} lazy map tiles)")
