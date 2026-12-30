// Overpass QL — 江阴老城中心研究区（WGS84 bbox）
// 端点: https://overpass.kumi.systems/api/interpreter （备用 https://overpass-api.de/api/interpreter）
// bbox = lat_min, lon_min, lat_max, lon_max = 31.9035,120.2610,31.9135,120.2755
// 数据 © OpenStreetMap contributors, ODbL 1.0. 复现: python3 fetch_osm.py

[out:json][timeout:25];
(
  way["highway"](31.9035,120.2610,31.9135,120.2755);
  relation["highway"](31.9035,120.2610,31.9135,120.2755);
  way["building"](31.9035,120.2610,31.9135,120.2755);
  way["leisure"](31.9035,120.2610,31.9135,120.2755);
  way["landuse"](31.9035,120.2610,31.9135,120.2755);
  way["waterway"](31.9035,120.2610,31.9135,120.2755);
  way["natural"="water"](31.9035,120.2610,31.9135,120.2755);
);
out geom;

// 地标 way 单独取完整几何:
// way(263045206); out geom;   // 中山公园
// way(744523157); out geom;   // 人民路步行街
// way(1218064301); out geom;  // 澄江福地
