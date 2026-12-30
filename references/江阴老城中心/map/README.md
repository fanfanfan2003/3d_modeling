# 地图与航拍：江阴老城中心三地标定位底图

**年份怎么读**：定位底图制作于 **2026-12-30**，不是同日实景。OSM 取当日快照，地标要素各自版本年份见 [M02–M06](index.csv) 和 [地标表的 osm_timestamp](landmarks.csv)。Overture 是 **2026-12-16** 发行版，含 2024 版和 2026 版来源，底层影像拍摄年未知。Sentinel-2 真彩色才是 **2026-11-30** 采集的影像。逐项参见 [年份总表](../index.csv)。

范围：**江苏省无锡市江阴市澄江街道老城中心**，矩形采样框 **31.904–31.915°N，120.260–120.276°E**，WGS84 测地面积 **1.8459 km²**（约 1.85 km²，东西约 1513 m、南北约 1220 m）。此框是资料采集的采样框，不是行政或规划边界。

![江阴老城中心三地标定位底图](base_map_overview.png)

> 主图为用开放矢量数据重新绘制的**定位底图**，不是卫星正射影像，也不是测绘成果。北向为上；带比例尺、指北针、经纬网和边界角点。地理参考版本为 [`base_map_wgs84.tif`](base_map_wgs84.tif)（EPSG:4326，RGB，2720×2193 像素）。

## 1. 三个主地标：可靠坐标、坐标系和定位依据

**主坐标全部为 WGS84 / EPSG:4326，经纬度次序为（纬度, 经度）**；机器可读字段见 [`landmarks.csv`](landmarks.csv) 与 [`landmarks.geojson`](landmarks.geojson)。

| 编号 | 地标 | 锚点是什么 | 纬度 WGS84 | 经度 WGS84 | OSM 来源 |
|---|---|---|---:|---:|---|
| P01 | **中山公园** | `leisure=park` 多边形的地面面积质心（不是门） | 31.90960507 | 120.26763869 | [way 263045206](https://www.openstreetmap.org/way/263045206) |
| P03 | **人民中路步行街** | 步行街中心线的测地线长度中点（中段锚点，不是出入口） | 31.90757756 | 120.26869614 | [way 744523157](https://www.openstreetmap.org/way/744523157) |
| P04 | **澄江福地** | OSM `landuse=retail` 多边形的面积质心（不是入口） | 31.90825947 | 120.26942779 | [way 1218064301](https://www.openstreetmap.org/way/1218064301) |
| P02 | 江苏学政衙署仪门（园内历史建筑） | OSM 景点节点 | 31.90835730 | 120.26714880 | [node 5529989321](https://www.openstreetmap.org/node/5529989321) |
| P05 | 步行街西端（虹桥南路口） | 步行街中心线西端点 | 31.90823470 | 120.26651100 | [node 9904067732](https://www.openstreetmap.org/node/9904067732) |
| P06 | 步行街东端（高巷口） | 步行街中心线东端点 | 31.90695480 | 120.27089530 | [node 4163302804](https://www.openstreetmap.org/node/4163302804) |

同一个地标的 **GCJ-02 / BD-09** 数值只在 `landmarks.csv` 和 `landmarks.geojson` 的 `lon_gcj02,lat_gcj02,lon_bd09,lat_bd09` 字段单列，并已标注“换算值、不得混用”。换算方法、偏移量级和 City8 的 BD-09 交叉核验见 [`coordinate_systems.md`](coordinate_systems.md)。

### 为什么确认是江阴的这三处

1. **空间范围而不是地名搜索**：OSM 原始抽取限定在江阴市澄江街道的上述经纬度框（OSM 内含“江阴市人民医院”“江阴市城中实验小学”、无锡地铁 S1 线“中山公园站”等同城要素）；三个主对象均在此框内、相互邻接，而不是按“中山公园”“步行街”全国同名搜索。
2. **中山公园与学政衙署同址互证**：OSM `way 263045206` 的 `leisure=park` + `name=中山公园` 闭合面内，包含 `node 5529989321`，其 `name=江苏学政衙署仪门`。官方地址为人民中路 118 号；地方文献确认中山公园内为江苏学政衙署遗址。OSM 公园面 63,727 m²，与历史资料“2002 年合并扩建至 7.2–7.25 万 m²”的说法量级一致但边界口径不同（**公开文献数字与 OSM 几何不强行等同**）。
3. **步行街两端的拓扑一致**：OSM `way 744523157`（name=人民路步行街，highway=pedestrian）的西端点正好接虹桥南/北路与人民中路（`major_junctions.csv` J08），东端点正好接高巷路、青果路与人民中路（J05）；与 2002 年“东起高巷口，西至虹桥南路”的改造文献吻合。OSM 中心线按 WGS84 椭球算长 438.36 m；历史资料给出的设计长度 450 m，两者不是同一口径（详见 `history/`）。
4. **澄江福地的本地坐标旁证**：OSM `way 1218064301` 名为澄江福地；City8 在江阴的“澄江福地”页把位置列为人民中路 118 号，其百度地图 BD-09 点反算到 WGS84 后（31.9084737, 120.2695441）落入该 OSM 多边形内，距 OSM 面积质心约 26 m；它不是另一个城市的同名商业街。商业目录/注册地址另有“人民中路 88 号”等口径，门牌冲突未解决，**不作为定位依据**。

### 定位精度边界

- 以上是“**能可靠定位到对象/地块的公开地图坐标**”，不是带控制点的测量成果。OSM 是众源地图，通常为米级位置误差；面质心/线段中点是**我们按明确公开规则派生的锚点**，精度还取决于边界本身。不得把 8 位小数误当成 8 位小数级的实际精度。
- OSM 公园/福地多边形是 `leisure=park` / `landuse=retail` 面，**不是地籍宗地或建筑红线**。OSM 福地面 29,092.9 m²，而历史项目资料用地约 2.2 ha（33 亩），二者边界口径不同；需现场或规划红线补测。
- 坐标验证可用相邻路口、门牌地址或 GNSS 实测进一步加固。P05 的聚类中心与中心线端点差约 4 m，说明宽路口的路缘交点不是单点。

## 2. 文件清单

### 定位与地理参考

| 文件 | 作用 / 内容 |
|---|---|
| [`base_map_overview.png`](base_map_overview.png) | 3000×3090 版式总图；比例尺、指北针、经纬网、四角坐标、图例、三地标编号、坐标和所用 OSM id。适合直接发给人看。 |
| [`base_map_wgs84.tif`](base_map_wgs84.tif) | 同一地图的**带地理参考版本**（仅地图框，不含页眉/图例）；EPSG:4326，RGB，2720×2193，GeoTIFF。可用于在 QGIS 中叠加 WGS84 数据。 |
| [`study_area.geojson`](study_area.geojson), [`study_area.csv`](study_area.csv) | 采样框多边形、面积、东西/南北长度（WGS84 椭球）。 |
| [`landmarks.geojson`](landmarks.geojson), [`landmarks.csv`](landmarks.csv) | P01–P06 点要素及三坐标系字段、来源 OSM 链接/版本/时间、派生方法、已发表量测、模糊度与限制。 |
| [`major_junctions.csv`](major_junctions.csv) | 17 个范围内主要道路路口：55 m 聚类中心、相交路名、OSM 路名来源、坐标系。 |

### 矢量专题层（全部 WGS84 / EPSG:4326 GeoJSON）

| 文件 | 内容 |
|---|---|
| [`main_roads.geojson`](main_roads.geojson) | OSM `primary / secondary / tertiary / pedestrian` 道路（63 个 way）；宽路为多中心线。 |
| [`roads_all.geojson`](roads_all.geojson) | 全部 OSM `highway` way（101 个，含 residential/service/footway 等）。 |
| [`main_roads_by_name.csv`](main_roads_by_name.csv), [`roads_by_name.csv`](roads_by_name.csv) | 逐路名聚合的 way 数、OSM 类、完整 way 几何测地长（可能越出采样框）；主要道路 16 个路名 + 全部 33 个路名。 |
| [`buildings_overture.geojson`](buildings_overture.geojson) | **1253** 个 Overture 建筑足迹；本框内 1247 个溯源自 Shi et al. 东亚建筑数据集（CC BY 4.0），6 个来自 OSM（ODbL 1.0）；逐要素保留 `source_dataset`、`source_license`、`attribution`。 |
| [`buildings_osm.geojson`](buildings_osm.geojson) | OSM 自身的 **6** 个建筑面，保留作众源对照，**不是完整建筑覆盖**。 |
| [`parks.geojson`](parks.geojson) | OSM `leisure=park`：中山公园 63,727 m²、兴国园 31,991 m²、适园 5,735 m²。 |
| [`water.geojson`](water.geojson) | OSM 水体多边形与 `waterway` 线（4 个要素：含东横河、鲥鱼港等）；不是河湖管理范围。 |
| [`landuse.geojson`](landuse.geojson) | OSM 用地/零售/居住/医院等背景多边形，仅制图底色，不是控规图。 |

### 原始数据、边界与脚本

| 路径 | 说明 |
|---|---|
| [`raw/osm_jiangyin_old_city_20261230.osm`](raw/osm_jiangyin_old_city_20261230.osm) | Overpass 原始 OSM XML（含递归取回的 way 节点，WGS84）。`osm_base=2026-12-30T03:53:39Z`。 |
| [`raw/osm_extract_manifest.json`](raw/osm_extract_manifest.json) | 原样查询式、bbox、OSM base、选中的 178 个 way id、许可。 |
| [`raw/overture_buildings_2026-12-16.geojson`](raw/overture_buildings_2026-12-16.geojson) | Overture CLI 原样下载（1253 个 building），未裁剪；逐要素保留 `sources` 原始数组。 |
| [`raw/overture_extract_manifest.json`](raw/overture_extract_manifest.json) | 发布号、命令、bbox、要素数和来源分类。 |
| [`raw/sentinel2_20261130_51STR_stac_item.json`](raw/sentinel2_20261130_51STR_stac_item.json) | Earth Search STAC item 原始 JSON（S2A_51STR_20261130_0_L2A）。 |
| [`index.csv`](index.csv) | 逐项来源表：链接、作者、日期、位置、CRS、方向、可确认细节、可信度、许可/限制。 |
| [`licenses/ODbL-1.0.txt`](licenses/ODbL-1.0.txt) | ODbL 1.0 全文。 |
| [`scripts/`](scripts/) | `coordinate_transforms.py`（WGS84↔GCJ-02↔BD-09）、`build_reference_layers.py`（从 raw 生成矢量）、`render_basemap.py`（底图与 GeoTIFF）、`clip_sentinel2.py`（裁 Sentinel-2）。 |

坐标查询：`major_junctions.csv` 中 J05 为高巷口（31.906955, 120.270895），J08 为步行街西端/虹桥南路口（31.908234, 120.266467），J04 为环城东路—人民中路—人民东路口，J06 为中山南北路—人民中路口。**坐标列均为 `lat_wgs84`、`lon_wgs84` 的列名**；任何拷贝到其他底图时先看 `coordinate_systems.md`。

## 3. 带地理参考的卫星图（不是正射航拍）

### Sentinel-2 L2A 近年实景

- 文件：[`sentinel2_20261130_truecolor_10m_utm51n.tif`](sentinel2_20261130_truecolor_10m_utm51n.tif)（3 波段 RGB，**EPSG:32651 / UTM 51N**，154×126 像素，10 m 原生像元，GeoTIFF）。
- 获取时间：**2026-11-30 02:48:58 UTC**（系统时间为 2026-12-30）；Sentinel-2A；MGRS 50SQA 与 51STR 均覆盖研究框，本文件用 **51STR**，STAC id **S2A_51STR_20261130_0_L2A**。
- 场景级 `eo:cloud_cover=0.0065%`；对研究框的 20 m SCL 按原始值统计只有 4（植被）202、5（不透水面/建筑）4572、6（水体）77 个像素，**无云、云影、卷云类**（`cloud_scl_fraction=0` 写入 GeoTIFF tags）。
- 产品是 **Sentinel-2 L2A TCI（预渲染真彩色显示产品）**：已做大气校正的 L2A 可视化；**不是** 10 m 定量地表反射率产品，更不是 0.1–0.5 m 航拍。放大 4 倍预览：[`sentinel2_20261130_truecolor_preview.png`](sentinel2_20261130_truecolor_preview.png)。
- 许可：Copernicus Sentinel data（免费、开放、需署名）；署名建议 `Contains modified Copernicus Sentinel data 2026`。在 10 m 分辨率下，建筑立面、招牌、层数、窗格、台阶等不可判读；只用来做大范围形态、屋顶群、绿地/水体/道路的宏观对照。

### 正射航拍检索结果

- 2026-12-30 调用了 OpenAerialMap `/meta?bbox=...`，命中 3 条同范围记录（2021-07-24 WorldView-3 衍生缩略条带）。其 `resolution_in_meters` 为约 **1000 m / 1180 m**，即只可作大区域概览，**不能作为城区正射航拍**；未下载、未转存。可复核：`https://api.openaerialmap.org/meta?bbox=120.260,31.904,120.276,31.915`。
- 商业地图（Google/Baidu/高德等）的卫星图/街景即使可在线查看，其条款不等于允许转载原图；本目录没有转存这类图块或街景。
- 因此本轮**没有可再分发的亚米级正射航拍/卫星影像**。若后续做建筑级建模，需另取有许可的航拍正射、贴近摄影或现场照片；不要用当前 10 m Sentinel 画面替代立面证据。

## 4. 数据质量、许可与复现

**OSM 图层（道路、公园、水体、用地、地标面/线）**：© OpenStreetMap contributors，ODbL 1.0。OSM 的原始路径保留；未做无来源的平滑/纠偏。导出结果按 ODbL 1.0 提供，署名和相同方式共享条件随数据保留（见 `licenses/ODbL-1.0.txt`）。

**建筑轮廓**：本框 Overture `buildings` 的 1253 个面中，1247 个的逐要素 `sources` 指向 Qian Shi et al. 的 `doi:10.5281/zenodo.8174931`（版本 2024-11-01，CC BY 4.0），6 个指向 OpenStreetMap（ODbL 1.0）。建筑主题集合经 Overture release 2026-12-16.0 分发。推荐引用：

> Shi, Q., Zhu, J., Liu, Z., Guo, H., Gao, S., Liu, M., Liu, Z., & Liu, X. (2024). *The Last Puzzle of Global Building Footprints—Mapping 280 Million Buildings in East Asia Based on VHR Images.* Journal of Remote Sensing, 4, 0138. DOI: 10.34133/remotesensing.0138. Dataset: doi:10.5281/zenodo.8174931 (CC BY 4.0).

这 1253 个面全部是 `Polygon`、没有 `height` 或 `num_floors` 字段（`has_parts` 均为 false）；它们是图像提取/众源的**平面足迹**。总投影面积约 41.17 ha 只是全量下载面的面积和，包含伸出采样框的部分，不等于“框内建筑基底面积”。不得把机器学习提取的轮廓当作实测；建模前对屋顶边界、层数、挑檐和附属建筑复核。

**OSM 完整度**：本框 OSM 仅有 6 个 `building`，明显不足以做建筑群；因此主底图用 Overture 建筑，但单独保留 `buildings_osm.geojson` 说明原始素材不足。OSM 道路/地块标注可能过时（例如“澄江福地”的 OSM 命名、店招不等同当前 2026 年实际商铺）。

**可复现**：在 `map/` 下（Python 3.9+，`shapely pyproj rasterio Pillow numpy`）：

```bash
python scripts/build_reference_layers.py   # raw OSM + Overture -> GeoJSON/CSV
python scripts/render_basemap.py           # -> base_map_overview.png + base_map_wgs84.tif
python scripts/clip_sentinel2.py           # 需联网读 COG -> Sentinel GeoTIFF + preview
```

三个脚本都只读取本目录 `raw/`。Sentinel 脚本使用 Earth Search 公共 STAC item 的 COG，仅下载研究框窗口，不整幅下载。生成图的固定日期/样式可能随字体或库版本有微小变化；本目录提交的图是最终呈现。

**已知缺口（保持未知）**：① 亚米级可再分发正射/航拍；② 建筑尺度控制点与精确高度/层数/层高；③ 公园与福地的法定红线；④ 各街巷精确路缘、铺装、树池、台阶尺寸；⑤ 中山公园 7.2 万 m² 与 OSM 6.37 万 m² 的边界差异。均由 `street/`、`park/`、`history/` 的实景与文献补证，或待现场实测。**不要把本目录质心当入口、把 10 m Sentinel 当立面证据、把 OSM 绿地边界当公园规划界线。**
