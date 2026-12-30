# 江阴老城 · 2017 年 12 月与 2025 年 9 月

[拖动查看八组今昔街景](compare.html)　·　[三维查看器](viewer/index.html)　·　[实拍与误差](research/verification.md)　·　[街道年代依据](research/epochs.md)

从人民中路步行街西端的虹桥路口，到东端高巷路、青果路交会处，向北纳入中山公园和澄江福地。模型底板 **671 × 603 米，约 0.405 平方公里**。两套文件可以独立打开。先看学院广场、华联钟楼、仪门和人民中路 100 号，最容易辨认变化。

| 2017 年 12 月 | 2025 年 9 月 |
|---|---|
| [Blender](model/jiangyin-2017.blend) · [GLB](model/jiangyin-2017.glb) | [Blender](model/jiangyin-2025.blend) · [GLB](model/jiangyin-2025.glb) |
| ![2017 学院广场](renders/2017/plaza.jpg) | ![2025 学院广场](renders/2025/plaza.jpg) |
| ![2017 仪门](renders/2017/yimen.jpg) | ![2025 仪门](renders/2025/yimen.jpg) |
| ![2017 井院](renders/2017/spring.jpg) | ![2025 井院](renders/2025/spring.jpg) |
| ![2017 街面](renders/2017/street.jpg) | ![2025 街面](renders/2025/street.jpg) |
| 68 个网格组，2,126,919 个三角面，674 株树 | 72 个网格组，2,273,345 个三角面，675 株树 |

上表是模型统计。GLB 使用较轻的树冠和顶点色。Blender 4.3.2 文件另有六种枝叶网格实例、玻璃与金属参数、表面颗粒、天空和光源。两版各有 20 个相机，`overview` 为初始取景。大纲中选中其他相机，用 Ctrl 加数字键盘 0 切换。模型以米为单位，文件自带字形网格，不需要另外安装中文字体才能观看。

## 先看哪里

- **只看图片**　打开 [compare.html](compare.html)，选择左侧地点，左右拖动。下方“查看实拍与对应模型”可展开四组照片。此页面使用相对路径，请保留 renders 与 references 两个目录，另提供内嵌照片的单文件下载版。
- **自己选角度**　解压后打开 [viewer/index.html](viewer/index.html)，点击“选择 GLB 文件”，在 model 中同时选取两个 GLB。按空格在两期之间切换，保留当前机位。若浏览器限制本地页面，在解压出的仓库根目录运行 `python -m http.server 8080 --bind 127.0.0.1`，访问 `http://127.0.0.1:8080/v2/viewer/`。浏览器版本建议使用支持 WebGL 2 的电脑，详见[使用说明](viewer/README.md)。
- **查看建模证据**　[输入与实拍复核](research/verification.md)记录哪些文件能用、照片的拍摄日期和局部投影误差。按区域还可查[步行街](research/epochs.md)、[福地和广济古泉](research/fudi.md)、[园路与水系](research/garden.md)、[仪门与遗址单体](research/monuments.md)。

## 两个时间点如何确定

**旧景以 2017 年 12 月 16 日的街口和公园照片为主。** 保留华联钟楼的钟表橱窗、学院广场临时献血亭、杆旗、菱格栏和黄银出租车。地铁尚未通车。仪门按当年易居房产门面布置。2016 年照片中的宝玺阁和饮品铺另作[独立研究图](research/yimen-2016.png)。广济古泉的旧井院借用 2016 年 10 月照片，部分陈设是否持续至 2017 年 12 月未知。

**近景取 2025 年 9 月。** 使用 8 月站口实拍及 9 月商场开业记录。S1 一、二号口为钢玻平顶，三号口为灰瓦坡顶。华联有苏宁易购门面，人民中路 100 号设京东奥莱。公园内加入书房门面、通道护栏和更新后的紫藤廊平台。书房完整立面、摊位与街具取相邻年份参考，未逐店核实该月营业情况。

两版有明确的目标月份，证据覆盖不连续。近年资料含 2024–2026 年照片和观察，部分可变商户可能与目标月份有出入。无同期测量的外围建筑与绿化以同一份空间参照表示。缺失的招牌、房屋或街具不证明当年不存在。人车只作尺度和活动示意，日照统一方便看变化。**目前不能确认全区与实拍的相似度达到 90%。**

## 校正和细化过程

| 阶段 | 改动和复核 |
|---|---|
| [平面校正](renders/0-overview.jpg) | 用 WGS84 步行街四段中心线和 32 段道路重新组网。修正青果路接点和八佰伴所在街侧，采用公园与福地边界。 |
| [第一轮 · 建筑](renders/1-overview.jpg) | 复原九层华联弧面和塔钟、暨阳大厦、沿街百货。区分天开文运石坊、仪门和大堂展示棚。依据规划许可布置福地 12 个主体及 6 个外围体量。 |
| [第二轮 · 环境](renders/2-overview.jpg) | 调整园路、岸线、桥亭和植被，加入商铺格窗、遮棚、花箱、围凳、旧井院与雕塑。 |
| [第三轮 · 街面](renders/2025/street.jpg) | 细化钟盘、单瓦、梁架、楹柱、铺装、扶梯、红联、交通和街边设施。按商户与建设时间拆分两个场景。 |
| [第四轮 · 照片复查](research/verification.md) | 修正华联转角方向及相机，按站口照片调宽台阶、抬高雨棚并重做灯光。重排仪门背后的树冠，调整亮暗和反射。用 2017 年 12 月实拍覆盖更早的门面记录。 |

![2025 全区](renders/2025/overview.jpg)

[公园鸟瞰](renders/2025/park.jpg) · [天开文运石坊](renders/2025/gate.jpg) · [地铁三号口](renders/2025/exit3.jpg) · [澄江福地](renders/2025/fudi.jpg) · [四眼井](renders/2025/well.jpg) · [高巷口](renders/2025/east.jpg)

## 空间基准与检查

局部原点为 P05，WGS84 经度 120.266511°、纬度 31.9082347°。X = 经差 × 94585，Y = 纬差 × 110885。Blender 的 X 向东、Y 向北、Z 向上。GLB 转为 (X, Z, −Y)。第一版为另一套近似坐标，叠加前须重投影。步行街在资料中有 450 米文献长度与 438.36 米中心线长度，本版按后者定位，宽度取文献的 35 米。

[两版相机](data/cameras-2025.json)的全部参数一致。[基底检查](data/parcels.json)针对 29 个商业主体的二维基底。[格式检查](data/validation.json)针对交换模型。[分组变化](data/differences.json)核对两版实际网格。两期 189 个外围建筑体量的层数均为估算。未复原地铁地下空间、完整商铺室内、屋面设备全貌与全部车辆。估计高度和推断位置不适用于工程放样。

## 从源码重新生成

在仓库根目录运行。建模用 Python 3.12、Blender 4.3.2 和 Noto Sans CJK Bold 的简体字面。必要时把环境变量 CJK_FONT 指向相应的 TTC 文件。重建会覆盖 v2 下的同名成品。

```sh
python -m pip install -r v2/requirements.txt
bash v2/build.sh
# 另行重算 22 张成品图、3 张过程图和本地对照页
bash v2/build.sh --render
# 生成不依赖外部文件的对照页，放到仓库上一级
python v2/src/gallery.py --embed
# 可选的格式检查
npm install --prefix work/verify gltf-validator@2.0.0-dev.3.10
NODE_PATH=work/verify/node_modules node v2/src/validate.cjs
```

使用 [v2/src](src/) 的年代开关和区域模块。基础几何、字体三角化、通用街具及 CPU 降噪复用 [src](../src/)。仅复查资料用 `PYTHONPATH=v2/src:src python v2/src/audit.py`，仅核对地块用 `PYTHONPATH=v2/src:src python v2/src/verify_parcels.py`。

## 署名与使用

- 道路、地块和部分建筑资料 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。涉及裁剪、局部坐标换算和场景规整。
- 建筑足迹经 Overture Maps Foundation 2026-12-16.0 分发，保留来源和许可字段。Shi, Q. et al. (2024), *The Last Puzzle of Global Building Footprints—Mapping 280 Million Buildings in East Asia Based on VHR Images*, [论文](https://doi.org/10.34133/remotesensing.0138)，[数据集](https://doi.org/10.5281/zenodo.8174931)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。模型仅沿用部分轮廓并进行了裁切、分组与简化。详见[地图说明](../references/江阴老城中心/map/README.md)。
- Contains modified Copernicus Sentinel data 2026. [观测与来源](../references/江阴老城中心/map/observations/README.md)。
- 原图按各自许可保留。[街道照片署名](../references/江阴老城中心/street/licensed/README.md)和[公园照片署名](../references/江阴老城中心/park/images/ATTRIBUTION.md)列出作者、时间与链接。对照页内包含 Huanokinhejo、猫猫的日记本及 4084470 0.smil 的未改动照片。外链视频及未授权街拍未嵌入。三维文件不含实拍贴图。[浏览器引擎许可](viewer/THREE-LICENSE.txt)。
