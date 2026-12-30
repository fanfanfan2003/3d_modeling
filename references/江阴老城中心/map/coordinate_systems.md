# 坐标系与换算约定

本目录所有可下载矢量数据默认是 **WGS84（EPSG:4326），经度在前、纬度在后**。  
GCJ-02、BD-09 只作为另列字段，供在高德/百度等相应底图上对照；**严禁把三套数值当成同一坐标直接混贴**。

| 名称 | 用途 / 谁在用 | 本目录中的字段 / 文件 | 说明 |
|---|---|---|---|
| WGS84 / EPSG:4326 | OpenStreetMap、GeoJSON（RFC 7946）、本目录全部矢量、`base_map_wgs84.tif` | `lon_wgs84`, `lat_wgs84`；所有 `.geojson`；`landmarks.csv` | 主坐标。经纬度单位是度，经度东正、纬度北正。 |
| WGS84 / UTM 51N (EPSG:32651) | 几何长度/面积、局部平面质心、Sentinel-2 切片 | `sentinel2_20261130_truecolor_10m_utm51n.tif`；脚本内部 | 米制投影，仅用于量算与影像。不是行政坐标系统。 |
| GCJ-02 | 高德、腾讯等中国大陆网络地图 | `lon_gcj02`, `lat_gcj02`（仅 `landmarks.csv`、`landmarks.geojson`） | 即“国测局坐标/火星坐标”；由 WGS84 经公开近似公式换算。 |
| BD-09 | 百度地图 | `lon_bd09`, `lat_bd09`（仅 `landmarks.csv`、`landmarks.geojson`） | 由 GCJ-02 再经公开近似公式换算；City8 页面嵌的 `api.map.baidu.com/staticimage?...center=` 也按 BD-09 读取。 |

## 换算方法与量级

脚本：[`scripts/coordinate_transforms.py`](scripts/coordinate_transforms.py)。公式为长期公开流传的 GCJ-02 偏移公式（见 `wandergis/coordtransform`、`googollee/eviltransform` 等实现）；GCJ-02→WGS84 用迭代反算，BD-09↔GCJ-02 用公开双向公式。它们是**近似换算，不是官方或测绘机构发布的参数**，通常米级误差、无保证误差界；不能用于界桩、权属、放样或精确量距。

以步行街中段锚点 WGS84 `(120.26869614, 31.90757756)` 为例：

- WGS84→GCJ-02：`(120.27330383, 31.90560477)`，此处的相对位移约 **0.488 km**；
- 再 GCJ-02→BD-09：`(120.27980708, 31.91153915)`，相对 GCJ-02 再位移约 **0.901 km**；
- WGS84 与 BD-09 相差约 **1.139 km**。

所以在江阴老城，**把百度/高德坐标当作 WGS84 直接叠到 OSM 上会造成几百米到约一公里的错位**，不是“小偏差”。

## 用 City8 的 BD-09 数值做的交叉核对

在本轮可访问的 City8（无锡门址，页面署名杰图软件）页面中，地图脚本明确向 `api.map.baidu.com` 请求地图，因此其 `center=` 数字按 BD-09 读取：

| 页面 | 页面内 `center=`（BD-09，原始） | 逆算至 WGS84 | 与 OSM 几何的关系 |
|---|---:|---:|---|
| 澄江福地 `wuxi.city8.com/leisure/8c60k779jk0zbf5480` | 120.28066, 31.91242 | 120.2695441, 31.9084737 | 落在 OSM `澄江福地` 多边形内，距其面积质心约 26 m |
| 澄江福地 4 号楼首层 `wuxi.city8.com/shopping/8c60s879jjyqb83e8a_address` | 120.28095, 31.91234 | 120.2698327, 31.9083988 | 同样落在 OSM 多边形内，距质心约 41 m |
| 人民路步行街 `wuxi.city8.com/commercial-circle/8c604s79jis0b39cbe_location` | 120.28011, 31.91080 | 120.2689982, 31.9068439 | 距 OSM 步行街中心线约 59 m（页面是附近 POI 的标注位置，不是中心线中点，故只作“在江阴、位置邻近”的旁证，**不作为坐标锚点**） |

页面日期、作者、许可与限制见 [`index.csv`](index.csv)。City8 的页面文字/地图不被转存；只记录其公开坐标字段与观察。

## 几何规则

- **OSM 原始要素**：坐标保持 Overpass WGS84 数值；节点保留在 `landmarks.geojson` 的 `lon_wgs84`/`lat_wgs84` 和 `osm_id`。官方可查链为 `https://www.openstreetmap.org/{node|way}/{id}`。
- **面要素质心（P01/P04）**：将 WGS84 环变换到 EPSG:32651，在 UTM 平面计算面积质心，再逆变换回 WGS84。**质心是标注锚点，不是门、入口或测绘点。**
- **线路中点（P03）**：沿 OSM 中心线各段用 WGS84 椭球测地长度累计至 50% 后线性插值，不是包围盒中心。
- OSM 边界、Overture 建筑轮廓都是众源/自动提取的几何，通常有数米误差；本目录**不能据此声称亚米级精度**，建模前需实地/高精度影像复核。
- `base_map_wgs84.tif` 是 **WGS84 的制图底图（GeoTIFF）**，不是正射影像。`base_map_overview.png` 是排版图，本身不含地理变换；需要地理坐标时用 GeoTIFF 或 GeoJSON。
- `sentinel2_20261130_truecolor_10m_utm51n.tif` 为 **EPSG:32651、10 m 像素** 的 Sentinel-2 L2A TCI 真彩色显示产品；像元重采样至研究框。TCI 不是定量地表反射率，更不是亚米级航拍。

## 引用与许可

- OpenStreetMap：© OpenStreetMap contributors，**ODbL 1.0**。许可全文见 [`licenses/ODbL-1.0.txt`](licenses/ODbL-1.0.txt)；原始数据来自 Overpass API。
- Overture 建筑：逐要素来源字段见 `buildings_overture.geojson`。本框中 1247 个来自 **Shi et al. East Asian building footprints（Zenodo DOI 10.5281/zenodo.8174931，CC BY 4.0，Overture 中版本 2024-11-01）**，6 个来自 **OSM（ODbL 1.0）**；Overture 发布为 2026-12-16.0。
- Sentinel-2：**Copernicus Sentinel data**（欧盟/ESA，经 sinergise 的公开 COG 档案），按 Copernicus 条款免费开放、须署名。建议署名 `Contains modified Copernicus Sentinel data 2026`。
- City8 页面内容归其权利人所有，未转存截图/图库。
