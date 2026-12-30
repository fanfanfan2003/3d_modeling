#!/usr/bin/env python3
"""Render the locator map and a georeferenced RGB GeoTIFF from the GeoJSON layers.

Run after build_reference_layers.py.  Pure Pillow/Pillow-based drawing; no
network tiles are used.  The map is deliberately a cartographic reference
map, not aerial imagery.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pyproj import Geod

ROOT = Path(__file__).resolve().parents[1]
WEST, SOUTH, EAST, NORTH = 120.260, 31.904, 120.276, 31.915
MAP_W, MAP_H = 2720, 2193

OUT = ROOT / "base_map_overview.png"
GEOTIFF = ROOT / "base_map_wgs84.tif"

FONT_PATH = "/System/Library/Fonts/Hiragino Sans GB.ttc"
FONT_BOLD = 2  # W6 face inside the TTC
FONT_REG = 0   # W3 face

GEOD = Geod(ellps="WGS84")
EW_M = GEOD.inv(WEST, (NORTH + SOUTH) / 2, EAST, (NORTH + SOUTH) / 2)[2]
NS_M = GEOD.inv((WEST + EAST) / 2, SOUTH, (WEST + EAST) / 2, NORTH)[2]

LANDUSE_FILL = {
    "residential": (247, 243, 235),
    "retail": (255, 239, 212),
    "commercial": (251, 232, 220),
    "school": (236, 230, 245),
    "education": (236, 230, 245),
    "hospital": (251, 226, 226),
    "forest": (208, 226, 193),
    "grass": (211, 229, 199),
    "recreation_ground": (211, 229, 199),
    "religious": (238, 226, 224),
    "industrial": (235, 231, 226),
    "military": (235, 231, 226),
}
LANDUSE_OUTLINE = {
    "residential": (222, 215, 202),
    "retail": (229, 190, 127),
    "commercial": (226, 183, 169),
    "school": (212, 201, 231),
    "education": (212, 201, 231),
    "hospital": (232, 181, 181),
    "forest": (173, 201, 153),
    "grass": (173, 201, 153),
    "recreation_ground": (173, 201, 153),
}

ROAD_STYLE = {
    # class: (casing, fill, casing_px, fill_px, label priority)
    "primary": ((192, 112, 30), (248, 180, 86), 15, 10, 1),
    "secondary": ((194, 149, 54), (250, 212, 121), 12, 8, 2),
    "tertiary": ((168, 154, 107), (255, 239, 175), 10, 7, 3),
    "pedestrian": ((169, 111, 39), (255, 222, 151), 18, 13, 0),
    "residential": ((190, 184, 173), (255, 253, 247), 8, 5, 4),
    "service": ((195, 190, 181), (251, 248, 241), 5, 3, 6),
    "footway": ((162, 162, 154), (238, 234, 224), 3, 2, 7),
    "path": ((162, 162, 154), (238, 234, 224), 3, 2, 7),
    "steps": ((150, 143, 130), (230, 224, 214), 3, 2, 7),
    "cycleway": ((162, 162, 154), (238, 234, 224), 3, 2, 7),
    "unclassified": ((190, 184, 173), (255, 253, 247), 7, 5, 5),
    "living_street": ((190, 184, 173), (255, 253, 247), 7, 5, 5),
}

LABEL_TEXT = (43, 43, 43)


def font(size, bold=False):
    return ImageFont.truetype(FONT_PATH, size, index=FONT_BOLD if bold else FONT_REG)


def xy(lon, lat):
    return ((lon - WEST) / (EAST - WEST) * MAP_W, (NORTH - lat) / (NORTH - SOUTH) * MAP_H)


def iter_polygons(geom):
    t = geom["type"]
    c = geom["coordinates"]
    if t == "Polygon":
        yield c
    elif t == "MultiPolygon":
        yield from c


def iter_lines(geom):
    t = geom["type"]
    c = geom["coordinates"]
    if t == "LineString":
        yield c
    elif t == "MultiLineString":
        yield from c


def ring_px(ring):
    return [xy(p[0], p[1]) for p in ring]


def draw_polygon(draw, geom, fill, outline=None, width=1):
    for poly in iter_polygons(geom):
        outer = ring_px(poly[0])
        if len(outer) < 3:
            continue
        draw.polygon(outer, fill=fill)
        # Internal holes are uncommon here; paint them as neutral background.
        for hole in poly[1:]:
            draw.polygon(ring_px(hole), fill=(248, 245, 238))
        if outline:
            draw.line(outer + [outer[0]], fill=outline, width=width, joint="curve")


def load_fc(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))["features"]


def draw_text_with_halo(draw, pos, text, fnt, fill=LABEL_TEXT, halo=(255, 255, 255, 235), radius=4, anchor="la"):
    x, y = pos
    for dx in range(-radius, radius + 1):
        for dy in range(-radius, radius + 1):
            if dx == 0 and dy == 0:
                continue
            if dx * dx + dy * dy <= radius * radius:
                draw.text((x + dx, y + dy), text, font=fnt, fill=halo, anchor=anchor)
    draw.text((x, y), text, font=fnt, fill=fill, anchor=anchor)


def draw_label_rotated(base, center, text, fnt, angle=0, fill=LABEL_TEXT):
    """Draw a single road name on a transparent layer, rotate, paste centred."""
    tmp = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    bbox = d.textbbox((0, 0), text, font=fnt)
    w = bbox[2] - bbox[0] + 38
    h = bbox[3] - bbox[1] + 30
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    # halo
    for dx, dy in [(1, 1), (-1, 1), (1, -1), (-1, -1), (0, 2), (2, 0), (-2, 0), (0, -2)]:
        ld.text((w / 2 + dx, h / 2 + dy), text, font=fnt, fill=(255, 255, 255, 235), anchor="mm")
    ld.text((w / 2, h / 2), text, font=fnt, fill=fill + (255,), anchor="mm")
    layer = layer.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    base.alpha_composite(layer, (int(center[0] - layer.width / 2), int(center[1] - layer.height / 2)))


def rr(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def label_line_for_feature(feature):
    """Return a representative point + tangent angle for a (multi)line in lon/lat."""
    longest = None
    longest_len = -1
    for line in iter_lines(feature["geometry"]):
        if len(line) < 2:
            continue
        length = sum(GEOD.inv(a[0], a[1], b[0], b[1])[2] for a, b in zip(line[:-1], line[1:]))
        if length > longest_len:
            longest, longest_len = line, length
    if not longest:
        return None
    pts = [xy(p[0], p[1]) for p in longest]
    # midpoint along pixel length, then tangent.
    seg = [math.dist(a, b) for a, b in zip(pts[:-1], pts[1:])]
    half = sum(seg) / 2
    acc = 0
    for i, d in enumerate(seg):
        if acc + d >= half:
            t = (half - acc) / d if d else 0
            x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t
            y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t
            angle = -math.degrees(math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0]))
            if angle > 90:
                angle -= 180
            elif angle < -90:
                angle += 180
            return (x, y), angle
        acc += d
    return None


def main():
    landuse = load_fc("landuse.geojson")
    parks = load_fc("parks.geojson")
    water = load_fc("water.geojson")
    roads = load_fc("roads_all.geojson")
    landmarks = load_fc("landmarks.geojson")

    base = Image.new("RGBA", (MAP_W, MAP_H), (251, 249, 244, 255))
    d = ImageDraw.Draw(base, "RGBA")

    # Land use context
    for f in landuse:
        lu = f["properties"].get("landuse", "")
        if lu == "residential":
            continue
        draw_polygon(d, f["geometry"], LANDUSE_FILL.get(lu, (242, 240, 233)), LANDUSE_OUTLINE.get(lu, (225, 221, 211)), 1)

    # Residential blocks in a very light tone
    for f in landuse:
        if f["properties"].get("landuse") == "residential":
            draw_polygon(d, f["geometry"], LANDUSE_FILL["residential"], LANDUSE_OUTLINE["residential"], 1)

    # Water lines and polygons
    for f in water:
        g = f["geometry"]
        if g["type"] == "LineString":
            for line in iter_lines(g):
                pts = [xy(p[0], p[1]) for p in line]
                d.line(pts, fill=(156, 199, 219), width=5, joint="curve")
        else:
            draw_polygon(d, g, (198, 227, 239), (134, 184, 206), 2)

    # Parks: the three OSM leisure=park polygons
    for f in parks:
        draw_polygon(d, f["geometry"], (190, 216, 166), (104, 148, 76), 3)

    # Building footprints: prefer Overture if the download is available.
    ov_path = ROOT / "buildings_overture.geojson"
    if ov_path.exists():
        for f in load_fc("buildings_overture.geojson"):
            draw_polygon(d, f["geometry"], (226, 211, 190), (169, 143, 110), 1)
    else:
        for f in load_fc("buildings_osm.geojson"):
            draw_polygon(d, f["geometry"], (226, 211, 190), (169, 143, 110), 1)

    # Roads: casings first (low->high), then fills (low->high)
    roads_sorted = sorted(
        [f for f in roads if f["properties"].get("highway") in ROAD_STYLE],
        key=lambda f: ROAD_STYLE[f["properties"]["highway"]][4],
        reverse=True,
    )
    for f in roads_sorted:
        h = f["properties"]["highway"]
        casing, fill, cw, fw, _ = ROAD_STYLE[h]
        for line in iter_lines(f["geometry"]):
            pts = [xy(p[0], p[1]) for p in line]
            d.line(pts, fill=casing, width=cw, joint="curve")
    for f in roads_sorted:
        h = f["properties"]["highway"]
        casing, fill, cw, fw, _ = ROAD_STYLE[h]
        for line in iter_lines(f["geometry"]):
            pts = [xy(p[0], p[1]) for p in line]
            d.line(pts, fill=fill, width=fw, joint="curve")
    # Pedestrian street gets a dashed median, a recognisable pedestrian signal.
    for f in roads_sorted:
        if f["properties"].get("highway") != "pedestrian":
            continue
        for line in iter_lines(f["geometry"]):
            pts = [xy(p[0], p[1]) for p in line]
            for a, b in zip(pts[:-1], pts[1:]):
                L = math.dist(a, b)
                if L == 0:
                    continue
                steps = max(1, int(L // 26))
                for j in range(steps):
                    t0 = (j * 26 + 4) / L
                    t1 = min((j * 26 + 15) / L, 1)
                    if t0 >= 1:
                        break
                    d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                            (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)],
                           fill=(190, 116, 33, 200), width=3)

    # Grid (WGS84 graticule), muted and behind labels.
    for lon in [120.260, 120.265, 120.270, 120.275, 120.280]:
        if WEST <= lon <= EAST:
            x, _ = xy(lon, SOUTH)
            for y in range(0, MAP_H, 18):
                d.line([(x, y), (x, min(y + 8, MAP_H))], fill=(80, 80, 80, 72), width=2)
    for lat in [31.905, 31.910, 31.915]:
        if SOUTH <= lat <= NORTH:
            _, y = xy(WEST, lat)
            for x in range(0, MAP_W, 18):
                d.line([(x, y), (min(x + 8, MAP_W), y)], fill=(80, 80, 80, 72), width=2)

    # Frame
    d.rectangle([0, 0, MAP_W - 1, MAP_H - 1], outline=(70, 65, 55, 255), width=5)

    # Subtle graticule labels just inside the map frame (top and left).
    fsmall = font(29)
    for lon in [120.260, 120.265, 120.270, 120.275]:
        x, _ = xy(lon, NORTH)
        s = f"{lon:.3f}°E"
        if lon == WEST:
            draw_text_with_halo(d, (16, 12), s, fsmall, (58, 55, 48, 255), radius=3, anchor="la")
        else:
            draw_text_with_halo(d, (x, 12), s, fsmall, (58, 55, 48, 255), radius=3, anchor="ma")
    for lat in [31.905, 31.910]:
        _, y = xy(WEST, lat)
        s = f"{lat:.3f}°N"
        draw_text_with_halo(d, (16, y), s, fsmall, (58, 55, 48, 255), radius=3, anchor="lm")

    # ---- Scale bar (bottom left, inside frame) ----
    sbx, sby = 70, MAP_H - 100
    pixel_m = EW_M / MAP_W  # m per pixel at centre latitude
    seg_px = 100 / pixel_m
    total_px = 2 * seg_px
    # translucent panel
    d.rounded_rectangle([sbx - 24, sby - 65, sbx + total_px + 24, sby + 58], radius=14,
                        fill=(255, 255, 255, 228), outline=(150, 145, 130, 255), width=2)
    draw_text_with_halo(d, (sbx, sby - 52), "尺度（按中心纬度 WGS84 测地长）", font(24), anchor="la", radius=2)
    for i in range(4):
        x0 = sbx + i * seg_px / 2
        x1 = sbx + (i + 1) * seg_px / 2
        d.rectangle([x0, sby, x1, sby + 18], fill=(43, 43, 43, 255) if i % 2 == 0 else (250, 250, 245, 255),
                    outline=(43, 43, 43, 255), width=2)
    for i, lab in enumerate(["0", "100", "200 m"]):
        draw_text_with_halo(d, (sbx + i * seg_px, sby + 26), lab, font(24), anchor="ma", radius=2)

    # ---- North arrow (top right) ----
    nax, nay = MAP_W - 92, 80
    d.rounded_rectangle([nax - 66, nay - 45, nax + 66, nay + 132], radius=16,
                        fill=(255, 255, 255, 226), outline=(150, 145, 130, 255), width=2)
    d.polygon([(nax, nay), (nax - 29, nay + 60), (nax, nay + 44), (nax, nay + 78)], fill=(50, 50, 50, 255))
    d.polygon([(nax, nay), (nax + 29, nay + 60), (nax, nay + 44)], fill=(190, 64, 50, 255))
    draw_text_with_halo(d, (nax, nay + 79), "N", font(38, True), anchor="ma", radius=2)

    # ---- Road labels ----
    # Use manually chosen points for the key area to avoid colliding with the three landmark callouts.
    road_centres = {}
    for f in roads:
        nm = f["properties"].get("name")
        if not nm or f["properties"].get("highway") not in ("primary", "secondary", "tertiary", "pedestrian"):
            continue
        tp = label_line_for_feature(f)
        if tp is not None:
            road_centres.setdefault(nm, []).append(tp)
    manual_road = {
        "人民中路": (120.26250, 31.90758, 0),
        "虹桥南路": (120.26622, 31.90475, 89),
        "虹桥北路": (120.26630, 31.91158, 89),
        "高巷路": (120.27222, 31.90972, 78),
        "青果路": (120.27144, 31.90486, 87),
        "南街": (120.26760, 31.90480, 0),
        "中山南路": (120.26167, 31.90573, 88),
        "中山北路": (120.26195, 31.90972, 79),
        "寿山路": (120.26764, 31.91114, 0),
        "环城北路": (120.26934, 31.91237, 0),
        "环城东路": (120.27427, 31.90788, -89),
        "人民东路": (120.27422, 31.90592, 0),
    }
    for nm, (lon, lat, ang) in manual_road.items():
        c = xy(lon, lat)
        # check that there is actually a road with this name near the anchor
        if nm not in road_centres:
            continue
        # We don't reject if pipeline geometry changed; draw a crisp road-name label.
        draw_label_rotated(base, c, nm, font(31, True), ang, fill=(79, 58, 32))

    # ---- Three landmark labels ----
    # Landmark points in data order P01..P06
    lm = {f["properties"]["id"]: f for f in landmarks}

    def draw_landmark_callout(fid, numeral, label, label_xy, color=(183, 43, 33), size=40):
        f = lm[fid]
        lon = f["properties"]["lon_wgs84"]
        lat = f["properties"]["lat_wgs84"]
        px, py = xy(lon, lat)
        lx, ly = label_xy
        ft = font(size, True)
        # pill size
        prox = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        bbox = prox.textbbox((0, 0), f"{numeral}  {label}", font=ft)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        padx, pady = 22, 13
        box = [lx, ly, lx + tw + padx * 2, ly + th + pady * 2 + 8]
        # leader from pin to label edge
        # nearest edge midpoint-ish: simply connect to lower-left of box
        d.line([(px, py), (lx, ly + (box[3] - box[1]) / 2)], fill=(255, 255, 255, 220), width=8)
        d.line([(px, py), (lx, ly + (box[3] - box[1]) / 2)], fill=color + (255,), width=3)
        rr(d, box, 14, (255, 255, 255, 242), color + (255,), 3)
        # pin
        r = 29
        d.ellipse([px - r - 4, py - r - 4, px + r + 4, py + r + 4], fill=(255, 255, 255, 255), outline=color + (255,), width=4)
        d.ellipse([px - r, py - r, px + r, py + r], fill=color + (255,))
        d.text((px, py - 1), numeral, font=font(32, True), fill=(255, 255, 255, 255), anchor="mm")
        d.text((lx + padx, ly + pady - 2), f"{numeral}  {label}", font=ft, fill=(36, 34, 29, 255))

    # Positions chosen so that the callout boxes stay inside the map frame.
    draw_landmark_callout("P01", "1", "中山公园", (xy(120.26755, 31.91090)[0] - 320, xy(120.26755, 31.91090)[1] - 130), size=40)
    draw_landmark_callout("P03", "2", "人民中路步行街", (xy(120.26745, 31.90653)[0] - 180, xy(120.26745, 31.90653)[1] + 30), size=38)
    draw_landmark_callout("P04", "3", "澄江福地", (xy(120.27095, 31.90886)[0] - 40, xy(120.27095, 31.90886)[1] - 90), size=40)
    # Xuezhèng Yamen gate: smaller dark-gold label, no large number.
    yf = lm["P02"]
    ypx, ypy = xy(yf["properties"]["lon_wgs84"], yf["properties"]["lat_wgs84"])
    r = 15
    d.ellipse([ypx - r, ypy - r, ypx + r, ypy + r], fill=(255, 255, 255, 245), outline=(135, 89, 30, 255), width=3)
    d.ellipse([ypx - 7, ypy - 7, ypx + 7, ypy + 7], fill=(135, 89, 30, 255))
    tx, ty = ypx + 28, ypy - 58
    d.line([(ypx + 8, ypy - 7), (tx, ty + 8)], fill=(255, 255, 255, 230), width=7)
    d.line([(ypx + 8, ypy - 7), (tx, ty + 8)], fill=(135, 89, 30, 255), width=2)
    draw_text_with_halo(d, (tx, ty), "江苏学政衙署仪门", font(29, True), fill=(112, 71, 21), radius=4, anchor="lm")

    # Endpoint labels
    for fid, text, dx, dy, anchor in [
        ("P05", "西端 · 虹桥南路口", -18, -42, "rb"),
        ("P06", "东端 · 高巷口", 18, -42, "lb"),
    ]:
        f = lm[fid]
        x, y = xy(f["properties"]["lon_wgs84"], f["properties"]["lat_wgs84"])
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=(255, 255, 255, 245), outline=(70, 70, 70, 255), width=3)
        draw_text_with_halo(d, (x + dx, y + dy), text, font(26, True), fill=(65, 62, 56), radius=3, anchor=anchor)

    # Note inside map: attribution/stamp
    stamp = "WGS84 定位底图 · 数据：OpenStreetMap contributors (ODbL) · 非测绘成果"
    draw_text_with_halo(d, (MAP_W - 36, MAP_H - 30), stamp, font(24), fill=(84, 82, 73), radius=3, anchor="rs")

    # ---- Background page and title ----
    canvas = Image.new("RGBA", (3000, 3090), (249, 247, 241, 255))
    cd = ImageDraw.Draw(canvas)
    cd.text((140, 84), "江阴老城中心 · 三地标定位底图", font=font(88, True), fill=(42, 40, 34, 255))
    cd.text((145, 199), "人民中路步行街 — 澄江福地 — 中山公园（江苏学政衙署遗址）  |  江苏省无锡市江阴市澄江街道", font=font(39), fill=(91, 84, 70, 255))
    cd.text((145, 265), "首期研究范围：31.904–31.915°N，120.260–120.276°E　约 1.846 平方公里　•　坐标读数均为 WGS84 / EPSG:4326（经度, 纬度）", font=font(31), fill=(91, 84, 70, 255))
    canvas.alpha_composite(base, (140, 350))

    # ---- bottom legend/info panel ----
    px0, py0, px1, py1 = 140, 2576, 2860, 3030
    cd.rounded_rectangle([px0, py0, px1, py1], radius=20, fill=(255, 255, 255, 255), outline=(193, 186, 171, 255), width=2)
    y = py0 + 32
    cd.text((px0 + 32, y), "图例 / LEGEND", font=font(32, True), fill=(58, 54, 45, 255))
    # swatches row
    swatches = [
        ((248, 180, 86), "主干路"), ((250, 212, 121), "次干路"), ((255, 239, 175), "支路"),
        ((255, 222, 151), "步行街"), ((190, 216, 166), "公园绿地"), ((198, 227, 239), "水系"),
        ((226, 211, 190), "建筑轮廓"), ((255, 255, 255), "地标 1–3"), ((247, 243, 235), "居住/其他用地"),
    ]
    sx = px0 + 34
    sy = y + 58
    for col, lab in swatches:
        if lab == "地标 1–3":
            cd.ellipse([sx, sy + 4, sx + 30, sy + 34], fill=(183, 43, 33, 255))
            cd.text((sx + 15, sy + 18), "1", font=font(23, True), fill="white", anchor="mm")
        elif lab == "建筑轮廓":
            cd.rectangle([sx, sy + 5, sx + 33, sy + 33], fill=col, outline=(169, 143, 110), width=2)
        elif lab == "水系":
            cd.rectangle([sx, sy + 5, sx + 33, sy + 33], fill=col, outline=(134, 184, 206), width=2)
        elif lab == "公园绿地":
            cd.rectangle([sx, sy + 5, sx + 33, sy + 33], fill=col, outline=(104, 148, 76), width=2)
        elif lab == "步行街":
            cd.rectangle([sx, sy + 11, sx + 33, sy + 29], fill=col, outline=(169, 111, 39), width=2)
        else:
            cd.rectangle([sx, sy + 5, sx + 33, sy + 33], fill=col, outline=(150, 140, 120), width=1)
        cd.text((sx + 42, sy + 18), lab, font=font(27), fill=(55, 52, 44, 255), anchor="lm")
        sx += 42 + int(cd.textlength(lab, font=font(27))) + 53

    # info columns
    y += 130
    cd.text((px0 + 32, y), "地标坐标（WGS84）", font=font(30, True), fill=(58, 54, 45, 255))
    lines = [
        "1 中山公园（面积质心）　31.909605°N, 120.267639°E　OSM way/263045206",
        "2 人民中路步行街（中段锚点）　31.907578°N, 120.268696°E　OSM way/744523157",
        "3 澄江福地（面积质心）　31.908259°N, 120.269428°E　OSM way/1218064301",
        "江苏学政衙署仪门　31.908357°N, 120.267149°E　OSM node/5529989321",
    ]
    for i, line in enumerate(lines):
        cd.text((px0 + 42, y + 48 + i * 38), line, font=font(25), fill=(65, 61, 52, 255))

    # right column: corners and CRS warning
    rx = px0 + 1360
    cd.text((rx, y), "边界角点（WGS84）与坐标系", font=font(30, True), fill=(58, 54, 45, 255))
    corners = [
        "西北 31.915°N, 120.260°E　　　　东北 31.915°N, 120.276°E",
        "西南 31.904°N, 120.260°E　　　　东南 31.904°N, 120.276°E",
        "宽 1513 m（东西） × 高 1220 m（南北）；WGS84 测地面积 1.846 平方公里",
        "GCJ-02、BD-09 数值见 landmarks.csv；它们不能与 WGS84 坐标混用。",
    ]
    for i, line in enumerate(corners):
        cd.text((rx + 6, y + 48 + i * 38), line, font=font(24), fill=(75, 70, 59, 255) if i < 3 else (162, 55, 36, 255))

    # credit line at very bottom
    credits = ("数据：© OpenStreetMap contributors（ODbL 1.0） · 建筑轮廓：Qian Shi 等（CC BY 4.0，经 Overture Maps）及 OSM 贡献者（ODbL 1.0） · "
               "Sentinel-2 另附 · 制图：2026-12-30 · 本图为资料定位底图，不是测绘/导航成果")
    cd.text((px0 + 32, py1 - 34), credits, font=font(22), fill=(112, 106, 93, 255))

    canvas.convert("RGB").save(OUT, optimize=True, dpi=(200, 200))
    print("wrote", OUT, canvas.size)

    # ---- Georeferenced RGB GeoTIFF (the map-frame-only image, EPSG:4326) ----
    try:
        import rasterio
        import numpy as np
        from rasterio.transform import from_bounds
        arr = np.asarray(base.convert("RGB"))
        tmp_tif = ROOT / "base_map_wgs84_tmp.tif"
        with rasterio.open(
            tmp_tif, "w", driver="GTiff", height=MAP_H, width=MAP_W, count=3,
            dtype="uint8", crs="EPSG:4326", transform=from_bounds(WEST, SOUTH, EAST, NORTH, MAP_W, MAP_H),
            photometric="RGB", tiled=True, compress="deflate",
        ) as dst:
            for b in range(3):
                dst.write(arr[:, :, b], b + 1)
            dst.update_tags(
                TITLE="Jiangyin old-city centre locator basemap (WGS84)",
                DESCRIPTION="Cartographic locator map made from OSM/Overture data; not an orthophoto, not a survey product.",
                WEST=str(WEST), SOUTH=str(SOUTH), EAST=str(EAST), NORTH=str(NORTH),
                SOURCE="OpenStreetMap contributors (ODbL 1.0); Overture Maps Foundation (ODbL 1.0)",
                GENERATED="2026-12-30",
            )
        tmp_tif.replace(GEOTIFF)
        print("wrote", GEOTIFF)
    except Exception as e:
        print("GeoTIFF skipped:", repr(e))


if __name__ == "__main__":
    main()
