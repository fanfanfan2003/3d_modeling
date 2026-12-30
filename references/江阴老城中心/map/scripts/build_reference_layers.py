#!/usr/bin/env python3
"""Build the WGS84 reference layers for the Jiangyin old-city map package.

Inputs (relative to map/):
  raw/osm_jiangyin_old_city_20261230.osm  — Overpass extract, WGS84
  raw/overture_buildings_2026-12-16.geojson — optional Overture building footprints

All vector outputs are RFC 7946-style WGS84 (EPSG:4326, lon, lat).
OSM feature coordinates remain exactly as stored in the source extract;
derived centroids/midpoints are documented in landmarks.csv.
"""

from __future__ import annotations

import csv
import json
import math
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

from pyproj import Geod, Transformer
from shapely.geometry import LineString, Point, Polygon, box, mapping
from shapely.ops import transform, unary_union

from coordinate_transforms import gcj02_to_bd09, wgs84_to_gcj02

ROOT = Path(__file__).resolve().parents[1]
RAW_OSM = ROOT / "raw" / "osm_jiangyin_old_city_20261230.osm"
RAW_OVERTURE = ROOT / "raw" / "overture_buildings_2026-12-16.geojson"

WEST, SOUTH, EAST, NORTH = 120.260, 31.904, 120.276, 31.915
STUDY_BOX = box(WEST, SOUTH, EAST, NORTH)

GEOD = Geod(ellps="WGS84")
TO_UTM = Transformer.from_crs("EPSG:4326", "EPSG:32651", always_xy=True).transform
FROM_UTM = Transformer.from_crs("EPSG:32651", "EPSG:4326", always_xy=True).transform

OSM_LICENSE = "ODbL 1.0 (© OpenStreetMap contributors)"


def write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def write_csv(path: Path, rows, fieldnames) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def feature(geom, props):
    return {"type": "Feature", "geometry": mapping(geom), "properties": props}


def fc(features, name, description, source):
    return {
        "type": "FeatureCollection",
        "name": name,
        "description": description,
        "coordinate_system": "WGS84 / EPSG:4326 (longitude, latitude)",
        "source": source,
        "license": OSM_LICENSE,
        "features": features,
    }


def load_osm():
    tree = ET.parse(RAW_OSM)
    root = tree.getroot()
    nodes = {}
    ways = {}
    meta = {}
    for e in root:
        if e.tag == "meta":
            meta = dict(e.attrib)
        if e.tag == "node":
            nodes[e.get("id")] = {
                **e.attrib,
                "lon": float(e.get("lon")),
                "lat": float(e.get("lat")),
            }
        elif e.tag == "way":
            ways[e.get("id")] = e
    # Only ways whose geometry intersects the declared study box belong to this package.
    selected = {}
    for wid, w in ways.items():
        pts = [nodes[n.get("ref")] for n in w.findall("nd") if n.get("ref") in nodes]
        if len(pts) < 2:
            continue
        line = LineString([(p["lon"], p["lat"]) for p in pts])
        if not line.intersects(STUDY_BOX):
            continue
        tags = {t.get("k"): t.get("v") for t in w.findall("tag")}
        selected[wid] = {
            "id": wid,
            "nodes": [n.get("ref") for n in w.findall("nd")],
            "pts": [(nodes[n.get("ref")]["lon"], nodes[n.get("ref")]["lat"]) for n in w.findall("nd")],
            "tags": tags,
            "version": w.get("version", ""),
            "timestamp": w.get("timestamp", ""),
            "changeset": w.get("changeset", ""),
            "line": line,
        }
    return nodes, selected, meta


def as_polygon(pts):
    if len(pts) < 4:
        return None
    if pts[0] != pts[-1]:
        return None
    p = Polygon(pts)
    if not p.is_valid:
        p = p.buffer(0)
    if p.is_empty or p.geom_type != "Polygon":
        return None
    return p


def wgs84_area(p):
    return abs(GEOD.geometry_area_perimeter(p)[0])


def wgs84_centroid(p):
    """Area centroid computed in the local UTM 51N plane, returned as WGS84."""
    pu = transform(TO_UTM, p)
    c = pu.centroid
    lon, lat = FROM_UTM(c.x, c.y)
    return lon, lat


def geodesic_midpoint(line):
    pts = list(line.coords)
    seg_lens = [GEOD.inv(a[0], a[1], b[0], b[1])[2] for a, b in zip(pts[:-1], pts[1:])]
    half = sum(seg_lens) / 2.0
    acc = 0.0
    for a, b, d in zip(pts[:-1], pts[1:], seg_lens):
        if acc + d >= half:
            t = (half - acc) / d if d else 0
            return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        acc += d
    return pts[-1]


def props_from_way(w, geom_type=None):
    t = w["tags"]
    out = {
        "osm_type": "way",
        "osm_id": w["id"],
        "osm_url": f"https://www.openstreetmap.org/way/{w['id']}",
        "osm_version": w["version"],
        "osm_timestamp": w["timestamp"],
    }
    for k in (
        "name", "name:en", "highway", "surface", "lit", "width", "lanes", "oneway",
        "leisure", "landuse", "natural", "waterway", "building", "building:levels",
        "height", "amenity", "tourism", "historic", "shop", "footwear", "area",
    ):
        if k in t:
            out[k] = t[k]
    out["source"] = "OpenStreetMap"
    out["license"] = OSM_LICENSE
    return out


def main():
    nodes, ways, osm_meta = load_osm()
    (ROOT / "raw" / "osm_extract_manifest.json").write_text(
        json.dumps(
            {
                "query": "[out:xml][timeout:180]; (nwr(31.904,120.260,31.915,120.276);); out meta; >; out meta;",
                "download_url": "https://overpass-api.de/api/interpreter",
                "downloaded_at_utc": "2026-12-30T03:53:35Z",
                "osm_base": osm_meta.get("osm_base", ""),
                "ways_intersecting_study_box": len(ways),
                "way_ids": sorted(ways, key=int),
                "license": OSM_LICENSE,
                "license_url": "https://www.openstreetmap.org/copyright",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    # Study area
    study = Polygon([(WEST, SOUTH), (EAST, SOUTH), (EAST, NORTH), (WEST, NORTH)])
    bbox_area = abs(GEOD.polygon_area_perimeter([WEST, EAST, EAST, WEST], [SOUTH, SOUTH, NORTH, NORTH])[0])
    ew = GEOD.inv(WEST, (NORTH + SOUTH) / 2, EAST, (NORTH + SOUTH) / 2)[2]
    ns = GEOD.inv((WEST + EAST) / 2, SOUTH, (WEST + EAST) / 2, NORTH)[2]
    write_json(
        ROOT / "study_area.geojson",
        fc(
            [feature(study, {"name": "江阴老城中心首期研究范围（1.85 km²）", "west": WEST, "south": SOUTH, "east": EAST, "north": NORTH})],
            "study_area",
            "An axis-aligned WGS84 bounding box, deliberately a sampling frame, not an administrative boundary.",
            "Analyst-defined study box around the three landmarks",
        ),
    )
    write_csv(
        ROOT / "study_area.csv",
        [{
            "name": "江阴老城中心首期研究范围",
            "west_lon_wgs84": WEST, "east_lon_wgs84": EAST,
            "south_lat_wgs84": SOUTH, "north_lat_wgs84": NORTH,
            "width_east_west_m": round(ew, 1), "height_south_north_m": round(ns, 1),
            "geodesic_area_m2": round(bbox_area, 1), "geodesic_area_km2": round(bbox_area / 1e6, 3),
            "note": "矩形采样框（非行政/规划边界）；WGS84 经纬度直接定义，不是由屏幕量取。",
        }],
        ["name", "west_lon_wgs84", "east_lon_wgs84", "south_lat_wgs84", "north_lat_wgs84",
         "width_east_west_m", "height_south_north_m", "geodesic_area_m2", "geodesic_area_km2", "note"],
    )

    # Individual landmark OSM objects
    park_w = ways["263045206"]
    fudi_w = ways["1218064301"]
    ped_w = ways["744523157"]
    yamen = nodes["5529989321"]

    park_p = as_polygon(park_w["pts"])
    fudi_p = as_polygon(fudi_w["pts"])
    ped_line = LineString(ped_w["pts"])

    if park_p is None or fudi_p is None:
        raise SystemExit("landmark polygon missing from OSM extract")

    park_c = wgs84_centroid(park_p)
    fudi_c = wgs84_centroid(fudi_p)
    ped_c = geodesic_midpoint(ped_line)
    west_pt = ped_w["pts"][-1]
    east_pt = ped_w["pts"][0]
    park_area = wgs84_area(park_p)
    fudi_area = wgs84_area(fudi_p)
    ped_len = GEOD.geometry_length(ped_line)

    point_specs = [
        {
            "id": "P01", "kind": "landmark_polygon", "name_zh": "中山公园", "name_en": "Zhongshan Park (Jiangyin)",
            "point_role": "公园 OSM leisure=park 多边形的地面面积质心（代表点，不是某个门）",
            "lon": park_c[0], "lat": park_c[1], "osm_type": "way", "osm_id": "263045206",
            "cover": "OSM way 263045206（leisure=park，内含江苏学政衙署仪门节点）",
            "derivation": "WGS84 多边形 → EPSG:32651 平面求面积质心 → 逆变换回 WGS84",
            "area_m2": round(park_area, 1), "length_m": "",
            "published_measurement": "2002 年改扩建后常见公开口径 7.2 万–7.25 万 m²；OSM 绿地多边形 6.37 万 m²，边界口径未统一",
            "basis": "江阴市澄江街道人民中路 118 号；OSM way 为 leisure=park 的闭合边界，内含 OSM 江苏学政衙署仪门节点；与人民中路、虹桥南路的相对位置见底图。",
            "confidence": "高（地点身份）／中（质心非测量点；边界非宗地界）",
            "limitations": "OSM 边界可能不是 2002 年/2023 年实际管养范围；面积质心只是标注锚点，不能当入口或测绘控制点。",
        },
        {
            "id": "P02", "kind": "landmark_node", "name_zh": "江苏学政衙署仪门", "name_en": "Yamen Gate of the Jiangsu Provincial Education Commissioner",
            "point_role": "OSM 点地物；公园内仪门的位置锚点",
            "lon": float(yamen["lon"]), "lat": float(yamen["lat"]), "osm_type": "node", "osm_id": "5529989321",
            "cover": "OSM node 5529989321（tourism=attraction；name=江苏学政衙署仪门）",
            "derivation": "直接取 OSM 节点坐标（WGS84）",
            "area_m2": "", "length_m": "",
            "published_measurement": "仪门 23×6.5×5.8 m 一说仅见网络词条，未实测；见 park/",
            "basis": "节点位于中山公园 OSM 多边形的几何范围内；名称含“江苏学政衙署仪门”，属中山公园（人民中路 118 号）景区。",
            "confidence": "高（身份）；中（节点是公共地图落点，非测绘点）",
            "limitations": "节点可能落在门址/标注点而非门洞中心；建筑本体轮廓和台基尺寸需实测。",
        },
        {
            "id": "P03", "kind": "landmark_line", "name_zh": "人民中路步行街", "name_en": "Renmin Middle Road Pedestrian Street",
            "point_role": "步行街中心线的测地线长度中点（中段锚点）",
            "lon": ped_c[0], "lat": ped_c[1], "osm_type": "way", "osm_id": "744523157",
            "cover": "OSM way 744523157（highway=pedestrian；name=人民路步行街）",
            "derivation": "沿 OSM 中心线按 WGS84 测地长度累计 50% 处线性插值；总长 438.36 m（OSM 几何）",
            "area_m2": "", "length_m": round(ped_len, 2),
            "published_measurement": "2002 年改造公开口径：东起高巷口，西至虹桥南路，长 450 m，宽 35 m，花岗岩路面",
            "basis": "OSM highway=pedestrian 的中心线，东西两端分别落在虹桥南路/人民中路交汇处与高巷路/青果路/人民中路交汇处；西端与虹桥南路交点约 (31.908235, 120.266511)，东端与高巷路交点约 (31.906955, 120.270895)。",
            "confidence": "高（身份与走向）；中（中点由中心线派生）",
            "limitations": "OSM 中心线长 438 m 与公开设计长度 450 m 不同；OSM 中心线不是用地红线，也不含两侧建筑/树池/铺装边界。",
        },
        {
            "id": "P04", "kind": "landmark_polygon", "name_zh": "澄江福地", "name_en": "Chengjiang Fudi commercial district",
            "point_role": "OSM landuse=retail 多边形的地面面积质心（代表点，不是入口）",
            "lon": fudi_c[0], "lat": fudi_c[1], "osm_type": "way", "osm_id": "1218064301",
            "cover": "OSM way 1218064301（landuse=retail；name=澄江福地）",
            "derivation": "WGS84 多边形 → EPSG:32651 平面求面积质心 → 逆变换回 WGS84",
            "area_m2": round(fudi_area, 1), "length_m": "",
            "published_measurement": "历史项目资料：用地约 2.2 ha（33 亩）、12 栋；OSM landuse 多边形 2.91 ha（边界偏大/口径不同）",
            "basis": "OSM 街坊多边形；用 City8 页面内嵌百度地图 BD-09 点（120.28066,31.91242）反算得 WGS84 约 (31.908474,120.269544)，落在该多边形内、距质心约 26 m，交叉核对通过。商业目录/注册地址同时出现人民中路 118 号、88 号等口径，门牌不用于定位。",
            "confidence": "高（商圈身份）；中（OSM 边界及质心）",
            "limitations": "OSM 边界为概略街区边界，非宗地红线；2.91 ha 与项目口径 2.2 ha 的差异未解决。入口、东西/南北各巷位置需用 street/ 资料。",
        },
        {
            "id": "P05", "kind": "street_endpoint", "name_zh": "人民中路步行街西端（虹桥南路口）", "name_en": "West end of pedestrian street at Hongqiao South Road",
            "point_role": "OSM 步行街中心线西端点（与虹桥南路/人民中路交汇）",
            "lon": west_pt[0], "lat": west_pt[1], "osm_type": "node", "osm_id": ped_w["nodes"][-1],
            "cover": "OSM way 744523157 末节点；附近 53 m 内有 虹桥南路/虹桥北路/人民中路 路口交点",
            "derivation": "直接取 OSM way 744523157 的末节点坐标",
            "area_m2": "", "length_m": "",
            "published_measurement": "公开改造段西界：虹桥南路",
            "basis": "OSM 中心线端点位于 人民中路—虹桥南路/北路—人民路步行街 路口（major_junctions.csv J08）聚类中心以东约 4 m；该路口由多条路缘/中心线的交点聚类，点位取 OSM 中心线具体端点，不作道路红线角点。",
            "confidence": "中—高（端点/路口）",
            "limitations": "仅指 OSM 中心线端点，不是精确路缘石角点；实拍需以现场人行过街位置为准。",
        },
        {
            "id": "P06", "kind": "street_endpoint", "name_zh": "人民中路步行街东端（高巷口）", "name_en": "East end of pedestrian street at Gaoxiang Road",
            "point_role": "OSM 步行街中心线东端点（高巷路/青果路/人民中路交汇）",
            "lon": east_pt[0], "lat": east_pt[1], "osm_type": "node", "osm_id": ped_w["nodes"][0],
            "cover": "OSM way 744523157 首节点；与 高巷路、青果路、人民中路 的路口交点重合",
            "derivation": "直接取 OSM way 744523157 的首节点坐标",
            "area_m2": "", "length_m": "",
            "published_measurement": "公开改造段东界：高巷口",
            "basis": "OSM 高巷路、青果路、人民中路、人民路步行街的相交聚类（major_junctions.csv J05）中心与这个中心线端点重合；官方文献称东起高巷口。",
            "confidence": "高（路口身份）",
            "limitations": "仍为地图矢量节点，不是路缘石测量点；路口东南角/东北角入口需现场核对。",
        },
    ]

    # Attach versions/timestamps to direct OSM objects.
    obj_by_id = {
        "P01": park_w, "P03": ped_w, "P04": fudi_w,
        "P05": {"version": "", "timestamp": ""}, "P06": {"version": "", "timestamp": ""},
    }
    for p in point_specs:
        w = obj_by_id.get(p["id"])
        if w:
            p["osm_version"] = w["version"]
            p["osm_timestamp"] = w["timestamp"]
        elif p["id"] == "P02":
            p["osm_version"] = yamen.get("version", "")
            p["osm_timestamp"] = yamen.get("timestamp", "")
        else:
            p["osm_version"] = ""
            p["osm_timestamp"] = ""
        if p["osm_id"] in nodes and p["id"] in ("P02", "P05", "P06"):
            p["osm_version"] = nodes[p["osm_id"]].get("version", p.get("osm_version", ""))
            p["osm_timestamp"] = nodes[p["osm_id"]].get("timestamp", p.get("osm_timestamp", ""))
        p["osm_url"] = f"https://www.openstreetmap.org/{p['osm_type']}/{p['osm_id']}"

        if not isinstance(p["lon"], (int, float)):
            raise TypeError(f"non-numeric landmark lon for {p['id']}: {p['lon']!r} ({type(p['lon'])})")
        p["lon_wgs84"] = round(p["lon"], 8)
        p["lat_wgs84"] = round(p["lat"], 8)
        g = wgs84_to_gcj02(p["lon_wgs84"], p["lat_wgs84"])
        b = gcj02_to_bd09(*g)
        p["lon_gcj02"] = round(g[0], 8)
        p["lat_gcj02"] = round(g[1], 8)
        p["lon_bd09"] = round(b[0], 8)
        p["lat_bd09"] = round(b[1], 8)
        p["coord_system_wgs84"] = "WGS84 / EPSG:4326"
        p["gcj02_note"] = "标准公开公式换算值，仅用于 GCJ-02 底图；不得与 WGS84 数值混贴"
        p["bd09_note"] = "由 WGS84→GCJ-02→BD-09 换算值，仅用于 BD-09 底图"

    landmark_fields = [
        "id", "kind", "name_zh", "name_en", "point_role",
        "lon_wgs84", "lat_wgs84", "lon_gcj02", "lat_gcj02", "lon_bd09", "lat_bd09",
        "coord_system_wgs84", "osm_type", "osm_id", "osm_version", "osm_timestamp",
        "osm_url", "cover", "derivation", "area_m2", "length_m", "published_measurement",
        "basis", "confidence", "limitations", "gcj02_note", "bd09_note",
    ]
    write_csv(ROOT / "landmarks.csv", point_specs, landmark_fields)

    lf = []
    for p in point_specs:
        pt = Point(p["lon"], p["lat"])
        props = {k: v for k, v in p.items() if k not in ("lon", "lat")}
        props["lon_wgs84"] = p["lon_wgs84"]
        props["lat_wgs84"] = p["lat_wgs84"]
        lf.append(feature(pt, props))
    write_json(
        ROOT / "landmarks.geojson",
        fc(lf, "landmarks_wgs84",
           "Reference anchors for the three landmarks, plus the Xuezhèng Yamen gate and the two pedestrian-street endpoints. All coordinates are WGS84.",
           "OpenStreetMap contributors; derived centroids/midpoints documented in landmarks.csv"),
    )

    # Road layers
    all_road_features = []
    main_road_features = []
    by_name = defaultdict(lambda: {"length": 0.0, "ways": 0, "classes": set(), "ids": []})
    roads_layer = {"primary", "secondary", "tertiary", "pedestrian"}
    for w in ways.values():
        h = w["tags"].get("highway")
        if not h:
            continue
        g = w["line"]
        props = props_from_way(w)
        props["length_m"] = round(GEOD.geometry_length(g), 2)
        all_road_features.append(feature(g, props))
        name = w["tags"].get("name")
        if name:
            by_name[name]["ways"] += 1
            by_name[name]["length"] += props["length_m"]
            by_name[name]["classes"].add(h)
            by_name[name]["ids"].append(w["id"])
        if h in roads_layer:
            main_road_features.append(feature(g, props))

    write_json(ROOT / "roads_all.geojson",
               fc(all_road_features, "osm_roads_all_wgs84",
                  "Every OSM highway way intersecting the study box, clipped only by Overpass's way selection (not geometrically clipped). Lengths are for the way extent in the extract.",
                  "OpenStreetMap via Overpass API 2026-12-30"))
    write_json(ROOT / "main_roads.geojson",
               fc(main_road_features, "osm_main_roads_wgs84",
                  "Primary, secondary, tertiary and pedestrian highways only. Minor residential/service lanes remain in roads_all.geojson.",
                  "OpenStreetMap via Overpass API 2026-12-30"))
    road_rows = []
    for rank, (name, v) in enumerate(sorted(by_name.items(), key=lambda kv: -kv[1]["length"]), 1):
        road_rows.append({
            "rank": rank, "name_zh": name,
            "highway_classes": "|".join(sorted(v["classes"])),
            "way_count_in_extract": v["ways"],
            "length_in_extract_m": round(v["length"], 1),
            "main_class": "yes" if v["classes"] and v["classes"].issubset(roads_layer) else "mixed/minor",
            "osm_way_ids": "|".join(sorted(v["ids"], key=int)),
            "location": "江阴市澄江街道老城中心（相关 OSM way 的完整几何，部分超出采样框）",
            "coord_system": "WGS84 / EPSG:4326", "license": OSM_LICENSE,
            "limitations": "聚合长度是相关 OSM way 的完整几何测地长（可能超出采样框），含分幅/双线可能重复；不是框内截断长度、道路设计长度或红线长度。",
        })
    write_csv(ROOT / "roads_by_name.csv", road_rows, list(road_rows[0].keys()))
    main_rows = [r for r in road_rows if r["main_class"] == "yes"]
    write_csv(ROOT / "main_roads_by_name.csv", main_rows, list(road_rows[0].keys()))

    # Named major-road junctions, clustered in 55 m around line intersections.
    major_names = sorted({w["tags"].get("name") for w in ways.values()
                          if w["tags"].get("name") and w["tags"].get("highway") in roads_layer})
    road_union = {}
    for name in major_names:
        road_union[name] = unary_union([w["line"] for w in ways.values()
                                        if w["tags"].get("name") == name and w["tags"].get("highway") in roads_layer])
    raw_pts = []
    for i, a in enumerate(major_names):
        for b in major_names[i + 1:]:
            inter = road_union[a].intersection(road_union[b])
            if inter.is_empty:
                continue
            if inter.geom_type == "Point":
                ps = [inter]
            elif inter.geom_type == "MultiPoint":
                ps = list(inter.geoms)
            else:
                continue
            for p in ps:
                if not STUDY_BOX.contains(p):
                    continue
                raw_pts.append((p.x, p.y, {a, b}))
    parent = list(range(len(raw_pts)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        parent[find(i)] = find(j)

    for i in range(len(raw_pts)):
        for j in range(i):
            dx = (raw_pts[i][0] - raw_pts[j][0]) * 95000
            dy = (raw_pts[i][1] - raw_pts[j][1]) * 111000
            if dx * dx + dy * dy < 55 * 55:
                union(i, j)
    clusters = defaultdict(list)
    for i, p in enumerate(raw_pts):
        clusters[find(i)].append(p)
    junc = []
    for v in clusters.values():
        x = sum(p[0] for p in v) / len(v)
        y = sum(p[1] for p in v) / len(v)
        names = sorted(set().union(*(p[2] for p in v)))
        junc.append((round(y, 6), round(x, 6), names))
    junc.sort()
    jrows = []
    for i, (lat, lon, names) in enumerate(junc, 1):
        jrows.append({
            "id": f"J{i:02d}", "roads": " / ".join(names),
            "lat_wgs84": lat, "lon_wgs84": lon,
            "coord_system": "WGS84 / EPSG:4326",
            "method": "OSM 主/次/支路中心线交点，55m 内聚类平均；宽路口会形成一个聚类中心",
            "confidence": "中（拓扑路口存在；坐标为多条路缘/中心线交点均值，非路缘石角点）",
            "sources": "OSM ways: " + ",".join(sorted(names)),
        })
    write_csv(ROOT / "major_junctions.csv", jrows, list(jrows[0].keys()))

    # Parks / green, water, land use, OSM buildings
    green_f, water_f, landuse_f, osm_bldg_f = [], [], [], []
    for w in ways.values():
        t = w["tags"]
        pg = as_polygon(w["pts"])
        if t.get("leisure") == "park":
            if pg:
                gprops = props_from_way(w)
                gprops["area_m2"] = round(wgs84_area(pg), 1)
                green_f.append(feature(pg, gprops))
        if pg and (t.get("natural") == "water" or t.get("landuse") in ("reservoir", "basin")):
            pprops = props_from_way(w)
            pprops["area_m2"] = round(wgs84_area(pg), 1)
            water_f.append(feature(pg, pprops))
        if t.get("waterway"):
            water_f.append(feature(w["line"], props_from_way(w)))
        if t.get("landuse"):
            if pg:
                lprops = props_from_way(w)
                lprops["area_m2"] = round(wgs84_area(pg), 1)
                landuse_f.append(feature(pg, lprops))
        if t.get("building"):
            if pg:
                bprops = props_from_way(w)
                bprops["area_m2"] = round(wgs84_area(pg), 1)
                osm_bldg_f.append(feature(pg, bprops))

    write_json(ROOT / "parks.geojson",
               fc(green_f, "osm_parks_wgs84", "OSM leisure=park polygons in the study box (approx. 1.846 km²). Only Zhongshan Park is a target landmark.",
                  "OpenStreetMap via Overpass API 2026-12-30"))
    write_json(ROOT / "water.geojson",
               fc(water_f, "osm_water_wgs84", "OSM natural=water polygons and tagged waterway lines in the study box.",
                  "OpenStreetMap via Overpass API 2026-12-30"))
    write_json(ROOT / "landuse.geojson",
               fc(landuse_f, "osm_landuse_wgs84", "OSM landuse polygons for context; not a zoning map.",
                  "OpenStreetMap via Overpass API 2026-12-30"))
    write_json(ROOT / "buildings_osm.geojson",
               fc(osm_bldg_f, "osm_buildings_wgs84", "All OSM building polygons in the study box; incomplete (6 features) and retained for provenance, not as complete building coverage.",
                  "OpenStreetMap via Overpass API 2026-12-30"))

    # Document key point stats that are used by README.
    print("BBOX area m2", round(bbox_area), "EW", round(ew), "NS", round(ns))
    print("park area", round(park_area), "centroid", park_c)
    print("fudi area", round(fudi_area), "centroid", fudi_c)
    print("ped length", round(ped_len, 2), "mid", ped_c)
    print("road names", len(by_name), "main features", len(main_road_features), "all roads", len(all_road_features))
    print("park feature count", len(green_f), "water features", len(water_f))

    if RAW_OVERTURE.exists():
        ov = json.loads(RAW_OVERTURE.read_text(encoding="utf-8"))
        feats = ov.get("features", [])
        out = []
        for f in feats:
            # Keep only features whose bbox-center falls in our study box (the download was already bbox-filtered).
            g = f.get("geometry")
            p = f.get("properties", {})
            source0 = (p.get("sources") or [{}])[0]
            license0 = source0.get("license", "")
            if license0 == "CC-BY-4.0":
                attribution = "© Qian Shi et al., East Asian building footprints (Zenodo 8174931), CC BY 4.0; distributed via Overture Maps"
            elif license0 == "ODbL-1.0":
                attribution = "© OpenStreetMap contributors, ODbL 1.0; distributed via Overture Maps"
            else:
                attribution = "Overture Maps Foundation; see per-feature source metadata"
            props = {
                "source": "Overture Maps Foundation",
                "overture_release": "2026-12-16.0",
                "overture_id": p.get("id", f.get("id", "")),
                "class": p.get("class", ""),
                "subtype": p.get("subtype", ""),
                "height": p.get("height", ""),
                "num_floors": p.get("num_floors", ""),
                "has_parts": p.get("has_parts", ""),
                "source_dataset": source0.get("dataset", ""),
                "source_license": license0,
                "source_provider": source0.get("provider", ""),
                "source_resource": source0.get("resource", ""),
                "source_version": source0.get("version", ""),
                "license": license0,
                "attribution": attribution,
            }
            out.append({"type": "Feature", "geometry": g, "properties": props})
        ov_fc = fc(
            out, "overture_buildings_wgs84",
            "Overture Maps building footprints (release 2026-12-16.0, bbox extract). 1247 features trace to Shi et al. CC-BY-4.0; 6 to OSM ODbL-1.0. Geometry-only: no height/floors supplied. Shapes are ML-derived; verify before 3D extrusion.",
            "Overture Maps Foundation, buildings theme, release 2026-12-16.0; see per-feature source_dataset/source_license")
        ov_fc["license"] = "Mixed in this extract: CC BY 4.0 (1247 features) + ODbL 1.0 (6 features); see per-feature source_license"
        write_json(ROOT / "buildings_overture.geojson", ov_fc)
        print("overture buildings", len(out))


if __name__ == "__main__":
    main()
