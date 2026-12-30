# 江阴老城｜2026 年夏冬卫星实景

[分文件出处与成像方位](index.csv) · [四角、原始窗口和校验值](manifest.json) · [逐区云判读](quality.csv) · [同区定位图](../fieldwork/detail.png)

首期 1.846 km²，覆盖江苏江阴虹桥路、高巷口两端，步行街北侧中山公园与澄江福地。**看最近一期选 12 月 28 日，看福地整体优先对照 7 月 26 日和[库内 11 月 30 日](../sentinel2_20261130_truecolor_10m_utm51n.tif)**。后者曾重采样，不可按行列号直接叠合。

|成像日期（北京时间）|10 m 真彩色|20 m 分类|全框云或云影|中山公园|福地|步行街两侧各 20 m|
|---|---|---|---:|---:|---:|---:|
|2026-12-28|[S2C](20261228_TCI.tif)|[SCL](20261228_SCL.tif)|43 / 4626|0 / 157|8 / 74|0 / 46|
|2026-12-20|[S2A](20261220_TCI.tif)|[SCL](20261220_SCL.tif)|87 / 4626|0 / 157|6 / 74|1 / 46|
|2026-07-26|[S2B](20260726_TCI.tif)|[SCL](20260726_SCL.tif)|0 / 4626|0 / 157|0 / 74|0 / 46|

**怎么读**　分母为中心点落入对应几何的 20 m 像元数。分子合计 [SCL](https://docs.sentinel-hub.com/api/latest/data/sentinel-2-l2a/) 的云影 3、中高概率云 8/9、薄卷云 10。12 月两景所列均为 10。未标云仍可能有薄霾和楼影。公园和商业地块用 [OSM 面](../fieldwork/districts.geojson)，街道用[步行线](../fieldwork/walk.geojson)两侧各 20 m 含圆端的分析范围，不代表真实路宽。范围可以重叠。整景云量不能代替本地统计，7 月 26 日所在整景云量约 14.26%，老城样区未标云。

**能看见什么**　中山公园表现为虹桥路东侧成片深绿色区域，西侧隔路可见两块红色跑道，商业街方向是较密集屋面。7 月太阳高度约 69°，12 月约 32°，冬季阴影更长。影调差不能用于判断拆建。10 m 像元混合树冠、屋顶和地面，无法辨认入口、单棵古树、门窗和楼层。三景均为真实卫星观测，没有使用超分辨率或生成式补图。

**文件**　L2A TCI 为显示用预制 RGB，不能直接做定量反射率分析。7 月 26 日和 12 月 28 日另存 B04 红光、B08 近红外原生 uint16 值，未自行扣减偏移量。做定量分析前核对相应 STAC 的处理基线和偏移说明。SCL 是分类产品，不当作实拍影像使用。

**配准**　原始 WGS84 经纬框为 120.260–120.276 E、31.904–31.915 N。转换到 EPSG:32651 后取向外覆盖的完整像元。各期 TCI、B04、B08 同网格，156 × 127 像元，左上角外边界 (240870, 3534300) m。SCL 为 79 × 64 像元，边缘与 10 m 窗略有不同。全部像元均按原始网格读取，无插值。GIS 应按坐标系叠加，不能把经纬度、GCJ-02、BD-09 或本地场景米制值直接粘入像素位置。

**复核**　在本目录运行 `python check.py` 校验 SHA-256、网格与分区计数。依赖 numpy、pyproj、rasterio、shapely。`python clip.py` 从 [Earth Search](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a) 读取清单中的具体场景并重新裁切，需联网，会写回同名文件与清单，建议在副本运行。不同版本压缩库可能导致文件校验值改变。

**来源及许可**　Contains modified Copernicus Sentinel data 2026. 数据来自 EU / ESA Copernicus，经 Element 84 Earth Search 获取，仅提取局部并重写 GeoTIFF 标签。[许可](https://cds.climate.copernicus.eu/licences/ec-sentinel)及[署名说明](https://documentation.dataspace.copernicus.eu/FAQ.html)。分区计算引用 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)（ODbL 1.0）。
