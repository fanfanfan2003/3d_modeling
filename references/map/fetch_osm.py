#!/usr/bin/env python3
"""Fetch OSM data (WGS84) for Jiangyin old town core and export GeoJSON / OSM XML.

Sources: OpenStreetMap via Overpass API. Coordinate reference: WGS84 (EPSG:4326).
License: ODbL 1.0 - https://www.openstreetmap.org/copyright
"""
import json
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).parent
OVERPASS = "https://overpass.kumi.systems/api/interpreter"

# Study bbox: lat_min, lon_min, lat_max, lon_max  (~1.5 km x 1.1 km, ~1.7 km^2)
BBOX = (31.9035, 120.2610, 31.9135, 120.2755)

LANDMARK_WAYS = {
    "zhongshan_park": 263045206,      # 中山公园（江苏学政衙署遗址）
    "renmin_rd_pedestrian": 744523157,  # 人民路步行街
    "chengyang_fudi": 1218064301,     # 澄江福地（零售地块）
}


import time

def overpass(q: str) -> dict:
    body = urllib.parse.urlencode({"data": q}).encode()
    last = None
    for ep in (OVERPASS, "https://overpass-api.de/api/interpreter"):
        for attempt in range(3):
            try:
                req = urllib.request.Request(ep, data=body, headers={"User-Agent": "doubao-3d-modeling/1.0"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    return json.load(r)
            except Exception as e:  # noqa
                last = e
                time.sleep(3 * (attempt + 1))
    raise last


def tags(props):
    return {k: v for k, v in props.items() if k != "type" and k != "id" and k != "center"}


def geom_feature(el):
    g = el.get("geometry")
    if not g:
        return None
    coords = [[[p["lon"], p["lat"]] for p in g]]
    if len(g) < 3:
        return {"type": "LineString", "coordinates": [[p["lon"], p["lat"]] for p in g]}
    return {"type": "Polygon", "coordinates": coords}


# 1. Landmark details with full geometry
landmarks = {"type": "FeatureCollection", "features": [],
             "metadata": {"crs": "WGS84 (EPSG:4326)", "source": "OpenStreetMap / Overpass API",
                          "license": "ODbL 1.0 https://www.openstreetmap.org/copyright",
                          "bbox": BBOX}}
for label, wid in LANDMARK_WAYS.items():
    q = f'[out:json][timeout:25];way({wid});out geom;'
    d = overpass(q)
    for el in d.get("elements", []):
        f = {"type": "Feature", "properties": {"label": label, "osm_type": "way",
             "osm_id": el["id"], "center": el.get("center"), **tags(el.get("tags", {}))},
             "geometry": geom_feature(el)}
        landmarks["features"].append(f)

(OUT / "landmarks.geojson").write_text(json.dumps(landmarks, ensure_ascii=False, indent=2), encoding="utf-8")

# 2. Area layers: highways, buildings, leisure/landuse, waterway
layers = {
    "highway": 'way["highway"]({bb});relation["highway"]({bb});',
    "building": 'way["building"]({bb});',
    "parks_retail": 'way["leisure"]({bb});way["landuse"]({bb});relation["leisure"]({bb});',
    "water": 'way["waterway"]({bb});way["natural"="water"]({bb});relation["natural"="water"]({bb});',
}
bb = ",".join(str(x) for x in BBOX)
for name, frag in layers.items():
    q = f"[out:json][timeout:25];({frag.format(bb=bb)});out geom;"
    d = overpass(q)
    feats = []
    for el in d.get("elements", []):
        geom = geom_feature(el)
        if not geom:
            continue
        feats.append({"type": "Feature", "properties": {"osm_type": el["type"], "osm_id": el["id"],
                      **tags(el.get("tags", {}))}, "geometry": geom})
    fc = {"type": "FeatureCollection", "features": feats,
          "metadata": {"crs": "WGS84 (EPSG:4326)", "source": "OpenStreetMap / Overpass API",
                       "license": "ODbL 1.0 https://www.openstreetmap.org/copyright", "layer": name,
                       "bbox": BBOX}}
    (OUT / f"{name}.geojson").write_text(json.dumps(fc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(name, len(feats))

# 3. Raw OSM XML for the bbox (roads + buildings + parks + water)
q = f"""[out:xml][timeout:25];(
  way["highway"]({bb});
  way["building"]({bb});
  way["leisure"]({bb});
  way["landuse"]({bb});
  way["waterway"]({bb});
  way["natural"="water"]({bb});
);out body;>;out skel qt;"""
body = urllib.parse.urlencode({"data": q}).encode()
req = urllib.request.Request(OVERPASS, data=body, headers={"User-Agent": "doubao-3d-modeling/1.0"})
with urllib.request.urlopen(req, timeout=60) as r:
    (OUT / "jiangyin_core.osm.xml").write_bytes(r.read())
print("done")
