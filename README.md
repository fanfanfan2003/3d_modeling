# 江阴老城 · 人民路步行街、澄江福地与中山公园

**[第三版双年代 Blender 模型与本地交接](HANDOFF.md)**　[RTX 5060 本地操作](v3/local/README.md) · [分区、预览与重建](v3/README.md) · [合并场景校验](v3/research/handoff/README.md)

![人民路步行街，2025 年场景过程预览](v3/renders/preview/2025/street.jpg)

## 第二版存档

**[第二版 · 2017 年 12 月与 2025 年 9 月](v2/README.md)**　[今昔对照](v2/compare.html)　·　[三维浏览](v2/viewer/index.html)　·　[资料与误差复核](v2/research/verification.md)

模型覆盖约 0.405 平方公里。两期保留同一原点和 20 个机位，可对比西口广场、地铁口、华联商厦、学政署仪门及澄江福地。下方保留第一版的原始资料情况与建模假设。

[Blender MCP 操作与两期几何检查](v3/mcp/README.md)

## 第一版存档

**第一版空间草模**　610 × 557 米，约 0.34 km²。以步行街为主轴，在同一场景里连接虹桥路、中山公园、福地商业街、青果路与高巷路。此版适合判断街道连接、讨论取景和安排补拍。建筑轮廓、立面和园林仍待实景校核，不能用于施工、导航或历史原貌认定。

[Blender 场景](model/jiangyin.blend) · [通用 GLB](model/jiangyin.glb) · [路网与地标图](research/network.png) · [给资料搜集助手的提示词](research/collection-prompt.md)

![建模示意，全区鸟瞰](renders/3-overview.jpg)

| 人民路步行街，向西 | 澄江福地，向北 |
|---|---|
| ![步行街示意](renders/3-street.jpg) | ![商业街示意](renders/3-lane.jpg) |
| **公园南入口假设造型** | **学政署与公园假设布局** |
| ![入口示意](renders/3-gate.jpg) | ![公园示意](renders/3-park.jpg) |

[澄江福地斜俯视](renders/3-fudi.jpg) · [第一轮步行街视角](renders/1-street.jpg)

## 证据与假设

- [道路与商铺配准](research/satellite.md)采用 [Where2Go](https://github.com/illumiratio/Where2Go) 的无锡路网和地名表。框内或与图框相接的 54 段连接线及 8 个地标保存在 [osm-local.json](data/osm-local.json)。图上另叠加 19 条商铺记录。连接线是简化数据，模型合并双线，并对节点和街道端头做过调整。宽度和通行方式按视觉效果设定。
- [街面线索](research/street.md)记录人民中路门牌、商场、澄江福地 2 幢与 7 幢等。南口到一组店铺点位约 119 米，与地址描述的约 124 米相近。华联商厦两条线索相差约 112 米，暂用 85 号店铺定位。未确认的商铺以空白店招和图形占位。商场实测楼层、营业状态、地下空间和室内均未复原。
- [公园线索](research/park.md)包含仪门点位、公园代表点和小区距离交会结果。两个公园候选点相差约 130 米。模型在仪门点附近布置了一组传统建筑，用于比较尺度。公园边界、南牌坊、院落、亭廊、桥池、游径及植被分布均为假设。四眼井栏依地方记载提取外八角特征，其位置暂放在步行街北侧示意巷内。地铁入口只表示站名与线路。
- 本轮网络未能取得清晰卫星或正射原图、街景照片和可核验的视频帧。所有渲染图均是程序生成的三维设计示意。门面开间、屋顶、材质、人员和车辆来自场景设计。25 个临街建筑块、117 个周边填充体量、165 个店面开间、540 株树都是模型统计，不是实地清点数量。

## 分阶段查看

| 阶段 | 主要变化 |
|---|---|
| [0 基础体量](renders/0-overview.jpg) | 依据道路和地址布置地块，排查沿街体量相互穿插与占道 |
| [1 建筑](renders/1-overview.jpg) | 商铺、窗框、层间线、屋顶、仪门与院落构件 |
| [2 环境](renders/2-overview.jpg) | 园路、水岸、桥、植被、树池、遮棚与外摆 |
| [3 街道细部](renders/3-overview.jpg) | 校正机位与部分门店招牌，增加街具、交通设施、地铁口、行人及车辆 |

阶段图保留每轮实际输出。后续微调过取景、灯光、巷道间距和部分树位，所以用最终代码重建旧阶段时，图像存在小幅差别。

## 打开和继续修改

Blender 4.3.2，单位米。打开后从相机视角看全区，在大纲中选择其他相机并按 Ctrl + 数字键盘 0 切换。若视口颜色未显示，启用材质预览。文件按用途拆成 42 个网格，含 7 个相机，约 128 万三角面。GLB 使用顶点色，无外部纹理。Blender 的 X 向东，Y 向北，Z 向上。GLB 按规范转换成 Y 向上。

[布局参数](data/layout.json)使用局部近似坐标。以 GCJ-02 经度 120.273°、纬度 31.906° 为原点。X = 经差 × 94500，Y = 纬差 × 110885。导入 WGS84 或 BD-09 资料之前先统一坐标系。用虹桥路口、青果路口、福地商业街南口、高巷路口做多点校核。每个 lot 依次记录名、临街线两端、进深、层数、类型与店铺名。建筑方向和招牌对应表按数组序号处理，增减行时同步更新 build.py。树木、店铺、传统建筑、街具分别位于 src 下独立模块。

将有权分享的新材料分批放入 references/map、references/street、references/park 或 references/history。请保留来源和拍摄日期。先对齐路口及楼廓，再按照片修改层高、门窗、树位。核实前保留假设与实证的区分。

## 重建

Linux x86-64 上使用 Python 3.12，系统安装 Blender 和 Noto Sans CJK Bold。其他字体路径可设置 CJK_FONT 指向包含简体中文的同类 TTC。下面的命令会重新生成模型文件，请先另存手工修改的版本。

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p work model renders
python src/build.py 3
blender -b --factory-startup --python-exit-code 1 -P src/render.py -- 3 save 1920 32
blender -b model/jiangyin.blend --python-exit-code 1 -P src/check_scene.py
blender -b --factory-startup --python-exit-code 1 -P src/render.py -- 3 overview 1960 10
blender -b --factory-startup --python-exit-code 1 -P src/render.py -- 3 gate,street,lane,fudi,park 1344 8
python src/finish.py renders/3-*.png
```

只生成 GLB 时无需 Blender、Pillow 或 OIDN。将 build.py 的参数换成 0、1、2 可分别在 work 下得到阶段模型。渲染脚本使用同一阶段编号，视角还可选 plan 正北向俯视。finish.py 使用 Open Image Denoise 对渲染结果降噪并输出 JPG。

**地图署名**　© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，经 Where2Go 提取。局部路网及其衍生道路数据按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。其余来源及限制见 research 目录。项目不包含第三方街景影像或视频。
