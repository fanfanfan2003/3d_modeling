#!/usr/bin/env python3
"""Render a vector base map (SVG) from the OSM GeoJSON layers in this folder.

Projection: equirectangular with x scaled by cos(mean lat) to reduce distortion.
CRS: WGS84 (EPSG:4326). Source: OpenStreetMap contributors, ODbL 1.0.
No AI-generated imagery; outline data only.
"""
import json
import math
from pathlib import Path

OUT = Path(__file__).parent
BBOX = (31.9035, 120.2610, 31.9135, 120.2755)  # lat min, lon min, lat max, lon max
LAT0 = (BBOX[0] + BBOX[2]) / 2
KX = math.cos(math.radians(LAT0))

W, H = 1200, 980
PAD = 70


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))["features"]


def project(lon, lat):
    x = (lon - BBOX[1]) / (BBOX[3] - BBOX[1])
    y = (BBOX[2] - lat) / (BBOX[2] - BBOX[0])
    return PAD + x * (W - 2 * PAD), PAD + y * (H - 2 * PAD)


def poly_path(coords):
    pts = [project(lon, lat) for lon, lat in coords]
    return "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"


def line_path(coords):
    pts = [project(lon, lat) for lon, lat in coords]
    return "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)


highway_style = {
    "primary": ("#8a8a8a", 6), "secondary": ("#b58b3a", 4.5),
    "tertiary": ("#d9b25f", 3.5), "residential": ("#e6e6e6", 2),
    "pedestrian": ("#7a4fb5", 3), "service": ("#eeeeee", 1.5),
}

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif">']
svg.append(f'<rect width="{W}" height="{H}" fill="#f7f5ef"/>')

# parks / retail
for f in load("parks_retail.geojson"):
    p = f["properties"]
    g = f["geometry"]
    coords = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"]
    if p.get("leisure") == "park":
        fill, stroke = "#cfe6c8", "#6fa85f"
    elif p.get("landuse") == "retail" or p.get("landuse") == "commercial":
        fill, stroke = "#f6d9c4", "#d08a5a"
    else:
        fill, stroke = "#ece5d8", "#c9bda3"
    svg.append(f'<path d="{poly_path(coords)}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
    if p.get("name"):
        cx = sum(c[0] for c in coords) / len(coords)
        cy = sum(c[1] for c in coords) / len(coords)
        x, y = project(cx, cy)
        svg.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="12" fill="#333" text-anchor="middle">{p["name"]}</text>')

# water
for f in load("water.geojson"):
    g = f["geometry"]
    coords = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"]
    svg.append(f'<path d="{poly_path(coords) if g["type"]=="Polygon" else line_path(coords)}" fill="none" stroke="#7fb3d9" stroke-width="2.5"/>')

# buildings (sparse in OSM)
for f in load("building.geojson"):
    g = f["geometry"]
    coords = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"]
    svg.append(f'<path d="{poly_path(coords)}" fill="#d9d9d9" stroke="#9a9a9a" stroke-width="0.6" opacity="0.8"/>')

# highways
for f in load("highway.geojson"):
    p = f["properties"]
    g = f["geometry"]
    coords = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"]
    color, width = highway_style.get(p.get("highway"), ("#eee", 1.5))
    svg.append(f'<path d="{line_path(coords)}" fill="none" stroke="{color}" stroke-width="{width}"/>')
    if p.get("name") and p.get("highway") in ("primary", "secondary", "tertiary", "pedestrian"):
        mid = coords[len(coords) // 2]
        x, y = project(mid[0], mid[1])
        svg.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="10" fill="#555" text-anchor="middle">{p["name"]}</text>')

# landmark markers
for f in load("landmarks.geojson"):
    p = f["properties"]
    g = f["geometry"]
    coords = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"]
    cx = sum(c[0] for c in coords) / len(coords)
    cy = sum(c[1] for c in coords) / len(coords)
    x, y = project(cx, cy)
    svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#d23b3b" stroke="#fff" stroke-width="2"/>')
    svg.append(f'<text x="{x+11:.1f}" y="{y-10:.1f}" font-size="14" font-weight="bold" fill="#a01e1e">{p["name"]}</text>')

# frame
svg.append(f'<rect x="{PAD}" y="{PAD}" width="{W-2*PAD}" height="{H-2*PAD}" fill="none" stroke="#333" stroke-width="1.2"/>')

# north arrow
nx, ny = W - PAD + 4, PAD + 10
svg.append(f'<text x="{nx}" y="{ny}" font-size="14" font-weight="bold" text-anchor="middle">N</text>')
svg.append(f'<path d="M {nx} {ny+6} L {nx-7} {ny+26} L {nx} {ny+20} L {nx+7} {ny+26} Z" fill="#333"/>')

# scale bar: 100 m
m_per_deg_lat = 111000
m_per_deg_lon = 111000 * KX
deg_lon_100m = 100 / m_per_deg_lon
bar_len = deg_lon_100m / (BBOX[3] - BBOX[1]) * (W - 2 * PAD)
sx, sy = PAD + 10, H - PAD + 30
svg.append(f'<line x1="{sx}" y1="{sy}" x2="{sx+bar_len:.0f}" y2="{sy}" stroke="#333" stroke-width="3"/>')
svg.append(f'<text x="{sx+bar_len/2:.0f}" y="{sy+18}" font-size="11" text-anchor="middle">100 m (WGS84 估算)</text>')

# corner coordinates
svg.append(f'<text x="{PAD}" y="{H-PAD+55}" font-size="10" fill="#333">SW {BBOX[1]:.4f}E, {BBOX[0]:.4f}N</text>')
svg.append(f'<text x="{W-PAD}" y="{H-PAD+55}" font-size="10" fill="#333" text-anchor="end">NE {BBOX[3]:.4f}E, {BBOX[2]:.4f}N</text>')
svg.append(f'<text x="{PAD}" y="34" font-size="12" fill="#222">江阴老城中心参考底图 · 道路/地块轮廓来自 OpenStreetMap (ODbL) · 坐标 WGS84</text>')
svg.append(f'<text x="{PAD}" y="50" font-size="10" fill="#666">底图为矢量示意轮廓，非测绘成果；建筑轮廓在 OSM 中稀疏，需以航拍/实地复核。</text>')
svg.append("</svg>")

(OUT / "base_map.svg").write_text("\n".join(svg), encoding="utf-8")
print("base_map.svg written")
