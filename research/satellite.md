# 江阴中心街区 · 影像检索与平面校核

本次把可核查的道路连接点、地标和商铺地址放在同一张图里。图中深色线段由简化路网生成。**尚未取得该街区可用的卫星原图或正射航片**，因此无法据图核实外墙折角、屋顶、逐株树位或建筑物高度。

[查看原尺寸配准图](network.png) · [读取局部路网及地标](../data/osm-local.json)

![江阴人民路步行街与中山公园周边路网，叠加商铺点位](network.png)

## 可用的资料

| 来源 | 实际取得的材料 | 用途与限制 |
| --- | --- | --- |
| [Where2Go 数据包 data-v1](https://github.com/illumiratio/Where2Go/releases/tag/data-v1) | 无锡市 graph.bin 和 mask.bin，发布页标示 2026-12-23 | 从 OSM 简化的步行、骑行连接图中提取穿越图框的 54 段线，计 46 个不同端点，含框外相接端点。60 米格网掩膜只能辅助辨认外围障碍带，无法辨认园内小水面。 |
| [Where2Go 无锡地标](https://github.com/illumiratio/Where2Go/blob/71f64d0ddc17aa7ac7f8c60208dbd31092f403c5/web/data/cities/wuxi/places.json) | 8 条框内 POI | 区分公园、仪门、商业建筑的相对方位。面状地标的代表点不一定在入口。版本日期不能代表每个地物的测绘日期。 |
| [Wadesha 门店资料](https://github.com/Wadesha/china-brand-poi-maps/tree/80776cb059c3945a173fd3e16fc64e6c524c7f1d/data/poi_data) | 2026-05 批次选用 19 条框内地址记录 | 在图中单独叠加位置。邻近点可能属于同一建筑或不同楼层，店名、营业状态、门面范围均需现场更新。 |
| [长三角土地利用研究](https://github.com/Dr-Jiemo/ArcGIS-Project/tree/08b230c85e349685594541d73dea9c0c6fca361a) | 已检查基于 GlobeLand30 的《地类2020.jpg》，4816 × 5743 像素，覆盖三省一市 | 文件是区域土地分类图，没有可用的地理配准。街区仅占几个像素，故未据此绘制任何建筑、道路或植被。原图未随项目分发。 |

## 交叉核对

- **福地商业街南口**的连接点约在局部坐标 (172.7, −91.3)。蜜雪冰城澄江福地二店的地址描述为交叉口正北约 124 米。其点位与连接点相距约 119 米，方位接近正北，支持该段街道的方向。两处距离数值接近不代表绝对位置误差在 5 米内。
- **中山公园**的代表点在 (−42.5, 221.8)，仪门代表点在 (−117.2, 42.1)。据此可确定公园在步行街北侧、仪门靠近公园南缘。两点不足以确定园界、轴线和游径。
- **华联商厦**的 OSM 代表点与星巴克江阴华联店记录相距约 112 米。两条记录各自保留在图中，待补街景、历史楼名或商场平面资料。不能据此断定是测绘误差、入口偏移还是商场更名。
- **人民中路 18 号**周边存在多条相近的门店记录。图中“华帝购物中心”沿用 OSM 资料原名，商铺资料还出现八佰伴、华地百货等名称。仅凭位置接近无法确认产权、名称变迁或楼座范围。

## 局部坐标与提取方法

图框采用场景原点 GCJ-02 东经 120.273°、北纬 31.906°，东为 X 正方向，北为 Y 正方向。范围为 X 从 −265 到 345 米，Y 从 −202 到 355 米。约 610 × 557 米，合 0.340 平方公里。与 WGS84 底图叠加时需要先统一坐标系，再检查多个可辨认路口。不能把以上经纬度直接当作 WGS84。

1. 从 data-v1 的 `where2go-data.tar.gz` 取 `web/data/cities/wuxi/graph.bin`。按 [build_graph.py](https://github.com/illumiratio/Where2Go/blob/71f64d0ddc17aa7ac7f8c60208dbd31092f403c5/scripts/build_graph.py) 的 W2G1 小端格式，读取节点数、边数、保留位、城市中心经纬度、X 和 Y 数组、邻接偏移、目标编号、长度及通行标志。
2. 对图中浮点坐标反算 GCJ-02 经纬度。下式角度计算使用弧度，最后转为度。原点取文件头中的无锡城市中心，不能用本场景中心代入。
3. 以场景原点作线性近似。去除相反方向重复的连接，若线段与图框相交就保留整段，便于相邻街区衔接。地标按代表点落入框内筛选。原始 `network.png` 的图框左上像素为 (114, 165)，每米 2 像素。
4. [osm-local.json](../data/osm-local.json) 的 `roads` 每条包含两端坐标、从第一端出发的通行标志和原网络累计长度。它不适合直接导航。简化路网会丢掉弯道中间点，例如公园北侧约 211 米的一条连接，直线长约 203 米。图中未将距离差强行分配为弯道。`places` 每条为名称、X、Y。

```text
lon0 = 120.302°
lat0 = radians(31.575)
R = 6378137 * cos(lat0)
lon = 120.302 + degrees(X_graph / R)
lat = degrees(atan(sinh(Y_graph / R + asinh(tan(lat0)))))
x = (lon - 120.273) * 94500
y = (lat - 31.906) * 110885
u = 114 + 2 * (x + 265)
v = 165 + 2 * (355 - y)
```

## 影像缺口与补测

本次对 [Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) 和 [EOX Sentinel-2 cloudless](https://tiles.maps.eox.at/) 的试取均在云环境建立连接时返回 HTTP 403。无法据此判断源站覆盖或拍摄时间，也没有把候选图源列为建模依据。后续如能获得授权正射影像，建议优先核对人民路与虹桥路交叉口、福地商业街南口、高巷路转角及公园北缘，分别记录影像日期、坐标系、分辨率和配准偏差。树冠、巷内屋顶和建筑退界宜用亚米级资料检查。10 米级 Sentinel-2 只能辅助判断成片绿地、宽河道等。

## 署名与使用

局部路网、地标及其衍生道路坐标数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，经 [illumiratio/Where2Go](https://github.com/illumiratio/Where2Go) 提取，按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。图中商铺点来自 Wadesha 的独立门店资料，来源说明列出腾讯、高德。其使用条件另行适用，未将原始门店数据库收录在 OSM 提取文件中。公开或商业发布前应核查各数据源的授权与署名要求。
