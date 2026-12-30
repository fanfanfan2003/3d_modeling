# 江阴老城｜沿人民中路定位

[首期 1.846 km² 总图](../base_map_overview.png) · [全幅 GeoTIFF](../base_map_wgs84.tif) · [本图 GeoTIFF](detail_wgs84.tif) · [9 个定位点](anchors.csv) · [逐件来源](index.csv)

![江阴市人民中路步行街及连接街巷](detail.png)

## 位置和证据

江苏省无锡市江阴市澄江街道。表中均为 **WGS84（EPSG:4326），经度在前**。坐标是公开地物的代表点，不能按小数位数判断精度。GCJ-02 与 BD-09 的近似换算仅见[旧表各自字段](../landmarks.csv)，不作为本批几何输入。

|地物|经度 E|纬度 N|怎么取点|
|---|---:|---:|---|
|P03 人民中路步行街|120.268696|31.907578|[人民路步行街中心线](https://www.openstreetmap.org/way/744523157)沿线半程，距西端约 219.18 m|
|P04 澄江福地商业地块|120.269428|31.908259|[零售用地面](https://www.openstreetmap.org/way/1218064301)质心，区别于园内同名牌坊|
|P01 中山公园|120.267639|31.909605|[公园面](https://www.openstreetmap.org/way/263045206)质心，包含 [P02 江苏学政衙署仪门](https://www.openstreetmap.org/node/5529989321)|
|P05 虹桥路口|120.266511|31.908235|[西端共用节点](https://www.openstreetmap.org/node/9904067732)，取步行街一侧，未平均两幅车道|
|P06 高巷口|120.270895|31.906955|[东端共用节点](https://www.openstreetmap.org/node/4163302804)，北接高巷路，南接青果路|

[江阴市政府澄政规发〔2026〕1号](https://www.jiangyin.gov.cn/doc/2026/02/27/1382882.shtml)附件二（一）、三第 3、4 项同时给出东端路名前后关系、商业片区四周和公园的邻接对象。[《江阴地名故事丨大街》](https://www.cnjsjy.cn/article?from=zjy&id=575144)把原政府大院与学政衙署遗址公园对应到这段路北侧，南侧可对照华联。江阴市内其他乡镇也有人民路，须同时满足上述拓扑条件。通告描述管理范围，不提供地籍。福地的 88 / 118 号异说不参与定位。

## 接入建模

- [roads_clip.geojson](roads_clip.geojson) 在全幅采样框 120.260–120.276 E、31.904–31.915 N 裁剪 101 个道路要素。筛选 `main=true` 得 63 个主路要素。保留分幅，`in_frame_m` 是每条框内线长，不宜直接求和充当道路里程。[两地块](districts.geojson)、[建筑足迹](../buildings_overture.geojson)、[河道](../water.geojson)、[原始 OSM](../raw/osm_jiangyin_old_city_20261230.osm) 分层使用。园内水池、店铺退界和漏绘楼栋仍未知。
- [anchors.geojson](anchors.geojson) 的几何为 WGS84，属性 `x_east_m, y_north_m` 是以西端为原点的局部米制坐标。投影为 `+proj=aeqd +lon_0=120.266511 +lat_0=31.9082347 +ellps=WGS84 +units=m +type=crs`。X 东、Y 北，高程未知。P01、P04 经过局部投影复算，与旧表相差小于 0.1 m，属于算法一致性，不能证明实地误差。
- [walk.geojson](walk.geojson) 和 [walk.csv](walk.csv) 以 WGS84 椭球逆解计算每段长度与起点方位，正北 0°，顺时针增加。向东走实际略偏南，拍北侧立面宜朝约 18–20°，拍南侧约 198–200°。这是取景建议，实拍时会受退界与遮挡影响。各段保留两位小数，合计可能相差 0.01 m。
- JX、S、N 是与进贤街、南侧步行支路、北侧支路共用的拓扑节点。S 和 N 相距约 15 m，不能并为同一十字口。OSM [841180688](https://www.openstreetmap.org/way/841180688) 将 N 以北支路标为青果路，市政府通告所列青果路在人民中路以南，因此保留原标签另注疑义。**N 不是高巷口，也不是已核福地入口**。
- 详图仅放大核心，四角见图框。GeoTIFF 覆盖相同内框，不含页边文字。比例尺按图中纬度计算。底图绘制日期和 OSM 要素最后编辑日期均非拍摄日期。无控制点的图形不宜直接量建筑宽高。

## 来源、许可与复算

本图使用 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，派生数据库按 [ODbL 1.0](../licenses/ODbL-1.0.txt) 提供。建筑层经 [Overture Maps](https://docs.overturemaps.org/guides/buildings/) 2026-12-16.0，含 [Shi 等，2024](https://doi.org/10.5281/zenodo.8174931)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）与 OSM，详见[原始属性](../raw/overture_extract_manifest.json)。本次裁切、配色、标注，灰块为提取轮廓，未补绘缺失建筑。政府及媒体仅存链接和事实摘要。运行 `python build.py` 使用上级归档数据，依赖 Pillow、numpy、pyproj、rasterio、shapely。默认 macOS 字体，其他环境可设置 CJK_TTC 为支持常规、粗体的中文字库文件。
