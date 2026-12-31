# v3.2.0 · 人民路南侧三段及北沿侧窗

[南侧交接和出处](../south/HANDOFF.md) · [形制与地坪生成](../../src/south_detail.py) · [陈列](../../src/south_merchandise.py) · [北沿侧窗](../../src/fudi_retail.py)

## 有据范围和推定

保留 V2 的三个矩形控制框。沿人民路中心线设站 169、216、259 m，向南侧偏移 19 m，使用原 `district.station`。按模型平面测得距人行区边界均约 1.50 m，西段距机动车道约 4.70 m。没有把未经投影校正的屋盖外轮廓当作墙脚，也没有用 2026 年 POI 给两期安店名。

| 西向东 | 沿街宽 × 进深 | 旧楼层设定 | 分成的店面数 |
|---|---|---|---|
| 进贤街东南 | 37 × 32 m | 4 | 4 |
| 南街商铺 | 51 × 30 m | 4 | 5 |
| 沿街零售 | 29 × 22 m | 3 | 3 |

- 本轮使用[库内逐图记录](../../../references/江阴老城中心/street/supplemental/index.csv)。S-D17 记录多级红台阶，D20、D34 帮助判断拍摄面，S-A7 是较晚的金色竖条和檐灯线索。缺少能逐户定位的南立面正射实拍。当前红色踏步和立面金属竖条在 2025 店面中的具体落点属于推演。S-A7 的 2026 年日期不能证明 2025 年已如此布置。外部图片没有随本次发布。
- 2017 年使用无字底板、较密的窗框、灰石踏步，未回填 2025 招牌。2025 的“金饰、茶饮、鞋履、服饰”是可整组隐藏的品类字。按旧框形成的 12 个分格、四种陈列、灰色遮阳百叶、空调和排水也都未获现场测绘支持。茶饮品类、价签形状和货品只是陈列试样。未指定租户、售价、门牌或营业状态。
- 每户前室按 10.60 m 进深、3.47 m 净高构建，含台阶排水、门轴和拉手、橱窗、收银与展示。后部和楼上为围护体块。门扇按固定开启角显示，未模拟开合。该模型没有测绘与通行合规结论。

## 从缓存和主场景分别复核

[两期生成记录](geometry_south.json)核对了控制框、窄三角形和同组内完全重合的三角面。南侧分别为 1,121,996 和 1,120,836 个三角面，75 和 76 个网格组，各 129 盏面灯。同组内未找到重复面。此检查不排除跨组穿插。三组旧网格仅在新库成功加载并提供替换表后移除。

[两期门口和北沿射线记录](thresholds.json)来自 MCP 重新打开完整主场景。每期 12 户，玻璃门名义洞宽 2.04 m，两个开启的门扇与拉手之间按 10 mm 间隔、3 个高度抽样，最窄约 1.19 m。入口中心及左右 0.30 m 三列，各取五个高度向里投射 3.38 m，均未击中阻挡物。按前后七个位置、中线和左右偏置共 504 个地面读数，踏步板面为 +0.155、+0.280、+0.405 m。初稿偶数块的中缝会探到 30 mm 下的底层，加入填缝后缝深约 3 mm。门槛顶 +0.417 m，室内板面 +0.413 m。测试只针对模型。

v3.1.0 北沿两店之间的黑色矩形在 3840 × 2400 的 (619,1322) 等四处穿过福地北沿中段侧窗。两期都先击中烟色玻璃、再击中金属、随后又穿出玻璃。旧整片金属背板与玻璃重叠约 2 mm。调整共用侧窗模块后，窗框收边、玻璃、局部百叶、隔空背衬分离，玻璃后至背衬净距设计为 125 mm。保留封闭侧墙。重建福地内院、北沿西段和中段三个建筑基底组。其余商铺分户和铭牌保持原样。

## 保存文件复核

|主场景|外链库|三角面|资源缺失、孤点、零面积面|
|---|---:|---:|---|
|[2017 年 12 月](jiangyin-2017.json)|13|9,165,669|均为 0|
|[2025 年 9 月](jiangyin-2025.json)|16|10,402,495|均为 0|

[冬季路线](route-2017.json)和[秋季路线](route-2025.json)合计 17 条，8,139 个位置。相机碰撞和头、肩、上下净空警报均为 0。两期主场景独立引用同年的分区，地铁站仅出现在 2025 年。两期各新增一个 south 文件，SHA-256 清单合计 31 项。保留整个 model 目录。

### 从上一轮重建

单看成品或渲染已有机位无须字体和旧文件。下面的局部重建需先将上个标签的完整 model 放入 work/old32，在 work/rebuild32 中另存一份含 tiles 与 people 的副本。另建 work/base32，给前后对照用，也要有旧模型的 tiles 和 people。使用 Python 3.12，依赖见[工程说明](../../README.md)和[本机步骤](../../local/README.md)。字体采用 Noto Sans CJK Bold TTC 2.004 的简体中文面，本轮生成机所用文件 SHA-256 为 `FAA5F3656A78B2E2D450D27FE8382C778BC2B6BB5EA29C986664A6A435056CEB`。本轮不分发字体。

```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = "v3/src;v2/src;src"
$env:CJK_FONT = (Resolve-Path "work/fonts/NotoSansCJK-Bold.ttc").Path
$env:JY_TILE_DIR = "work/rebuild32/tiles"
# JY_BLENDER 指向本机 4.5.18 LTS，$py 为虚拟环境的 Python
foreach ($y in 2017,2025) {
    & $py v3/src/detail.py south $y
    & $py v3/src/detail.py north_shell $y
    & $py v3/mcp/client.py v3/src/look.py south $y save 640 6
    & $py v3/mcp/client.py v3/src/replace_groups.py work/old32/tiles/fudi-$y.blend work/v3/north_shell/$y.npz work/rebuild32/tiles/fudi-$y.blend
    & $py v3/mcp/client.py v3/src/comparison_rig.py work/old32/jiangyin-$y.blend work/v3/south/$y.npz work/base32/jiangyin-$y.blend
    & $py v3/mcp/client.py v3/src/district_scene.py $y work/rebuild32
}
& $py v3/research/south/check_geometry.py
# JY_BLENDER 改为 5.3.1
& $py v3/mcp/client.py v3/research/south/readback.py work/base32 work/rebuild32 work/check32.json
& $py v3/mcp/client.py v3/local/cycles_job.py work/rebuild32/jiangyin-2025.blend work/sample32/2025-south_entry OPTIX south_entry 1440 48 512 denoise
```

逐组更新只接受已有名称、年份相同的纯网格缓存。替换前后集合中的对象名必须完全一致。旧版对照用副本只增设相机。读回程序同时核对两期各五个机位的相机参数。

## 固定机位复拍

[设置、耗时与读数](stills.json)来自 5.3.1 Cycles OptiX、RTX 5060 Laptop，降噪使用 CPU Open Image Denoise。下列机位宽 1440 px，48 样本上限，512 分块。重新打开两版主场景时保持每个机位的画幅、曝光和视图变换不动。统计取 PNG 解码成 8 位后最大 RGB 通道除以 255 小于 0.025 的像素比例。JPEG 仅作浏览。两次测量间的显存和系统竞争不同，秒数不适合作为模型增量的单独性能测试。

|机位|旧黑位占比|新黑位占比|旧 / 新渲染秒数|
|---|---:|---:|---:|
|2017 步行街 [前](../../renders/v3.2.0/before/2017-street.jpg) · [后](../../renders/v3.2.0/after/2017-street.jpg)|0.2660%|0.1104%|10.12 / 15.35|
|2025 步行街 [前](../../renders/v3.2.0/before/2025-street.jpg) · [后](../../renders/v3.2.0/after/2025-street.jpg)|0.3876%|0.1522%|26.81 / 196.19|
|2017 入口 [前](../../renders/v3.2.0/before/2017-south_entry.jpg) · [后](../../renders/v3.2.0/after/2017-south_entry.jpg)|11.8053%|0.1691%|11.92 / 23.59|
|2025 入口 [前](../../renders/v3.2.0/before/2025-south_entry.jpg) · [后](../../renders/v3.2.0/after/2025-south_entry.jpg)|4.8700%|0.0847%|17.35 / 35.88|
|2017 西 [前](../../renders/v3.2.0/before/2017-south_west.jpg) · [后](../../renders/v3.2.0/after/2017-south_west.jpg)|1.6251%|0.8463%|11.37 / 22.13|
|2025 西 [前](../../renders/v3.2.0/before/2025-south_west.jpg) · [后](../../renders/v3.2.0/after/2025-south_west.jpg)|1.0869%|0.6701%|13.33 / 186.48|
|2025 中 [前](../../renders/v3.2.0/before/2025-south_middle.jpg) · [后](../../renders/v3.2.0/after/2025-south_middle.jpg)|2.6473%|1.1771%|21.32 / 153.25|
|2025 东 [前](../../renders/v3.2.0/before/2025-south_east.jpg) · [后](../../renders/v3.2.0/after/2025-south_east.jpg)|1.3990%|0.8883%|13.19 / 221.44|

北沿黑窗局部取 1440 × 900 的 x=215…243、y=471…515。局部黑位占比 2017 年由 32.1839% 降至 0，2025 年由 86.2835% 降至 1.3793%。玻璃后仍有暗檐和百叶。看[茶饮门框](../../renders/v3.2.0/after/2025-south_tea.jpg)能看到黑色窗框、拉手和阴影，近景全图仍有 1.73% 黑位。中段有近树遮挡。只靠全图降黑位会冲淡应有的暗面。

[金饰颈托](../../renders/v3.2.0/after/2025-south_display.jpg) · [内柜](../../renders/v3.2.0/after/2025-south_cases.jpg) · [进店](../../renders/v3.2.0/after/2025-south_inside.jpg) · [槛前](../../renders/v3.2.0/after/2025-south_sill.jpg) · [2017 回望](../../renders/v3.2.0/after/2017-south_return.jpg)。展示商品、统一装修与室内灯具位置均为推演。服装从近处看仍有规则化的问题。台阶位置未按现场复测，未核实无障碍入口。

### 分层剖视

[壳体与踏步](../../renders/v3.2.0/layers/1-south.jpg) · [地面和柜台](../../renders/v3.2.0/layers/2-south.jpg) · [陈设座椅](../../renders/v3.2.0/layers/3-south.jpg) · [橱窗门头](../../renders/v3.2.0/layers/4-south.jpg) · [分组记录](section.json)

从当前 2025 西段第二间店做的四次正交渲染。临时裁掉相邻店、上层、吊顶和后场，局部展示灯光，保持同一个正交机位。展示构件关系。各张图里已经加入了哪些对象可查分组记录，第二张图里已有部分商品。没有改写库文件。已有统计时可以直接将本目录的 geometry_south.json 传给剖视脚本。

```powershell
& $py v3/mcp/client.py v3/local/south_cutaway.py v3/model 2025 work/cutaway v3/research/v3.2.0/geometry_south.json 1440 48
```

### 连续行进

使用 MCP 和 Cycles OptiX，以 512 × 288、8 样本上限导出 140 组 PNG 和多层 EXR，再按深度重投影进行相邻帧检查。采用 [review.py](../../src/review.py) 现有阈值。对四组索引逐一回看，保留所有标记。视频里行人保持定姿。

|独立场景与镜头|帧数|标记帧|全程单帧黑位峰值|相邻帧最大绝对曝光差|
|---|---:|---:|---:|---:|
|[2017 入店](../../renders/v3.2.0/2017/south_walk/review.mp4)|25|0|0.1078%|0.0138 EV|
|[2025 入店](../../renders/v3.2.0/2025/south_walk/review.mp4)|25|0|0.0244%|0.0109 EV|
|[2017 步行街](../../renders/v3.2.0/2017/street_walk/review.mp4)|45|0|0.1492%|0.0120 EV|
|[2025 步行街](../../renders/v3.2.0/2025/street_walk/review.mp4)|45|12|1.8717%|0.0316 EV|

两期入店路线约 13.24 m。第 10–12 帧玻璃门框从视野两侧经过，至 13 帧越过入口，末段左转看柜。中心近物比例峰值为 0。走街相机表与 v3.1.0 逐项相同（不含执行秒数）。2017 需复看帧从 3 减到 0。2025 从 20 减到 12，平均黑位截断 0.6495% 降至 0.4283%。

[2025 全帧记录](../../renders/v3.2.0/2025/street_walk/frames.csv)和[索引](../../renders/v3.2.0/2025/street_walk/index.jpg)。逐张查看 0028、0029、0034 至 0041 及 0043、0044。前两帧能看到树池、近处过客、暗色侧窗和檐下座椅。后十帧沿雨棚下前进，0039 黑位峰值与人物后脑、木椅和花箱暗部重叠。这 12 帧均为黑位报警，未见突发全屏变亮或通道被挡死。

从相应 PNG 每帧随机取 320 个黑位像素，固定种子，按相机内外参向同版主场景投射。[首次命中记录](street_dark.json)里花箱与花卉占 1,837 / 3,840，中心坐凳 944 次，树池角钢 246 次。0039 单帧花箱与花卉 180 次，发根和发髻合计 78 次。采样是各帧等权。透明面、多次反射、像素滤波与降噪都可能影响画面。后续宜分别检查花箱、长凳和树池的局部材料，避免为此调整整区曝光。

```powershell
& $py v3/mcp/client.py v3/src/dark_hits.py v3/model/jiangyin-2025.blend work/seq25/street_walk work/review25/frames.json work/street_dark.json
```

## 4K 入选

两张都是完整主场景 3840 × 2400、128 样本上限、512 分块，视图变换 AgX。用 nvidia-smi 每 500 ms 采一次整卡占用，包含桌面和其他进程。Blender 报告的是渲染时间，不含 MCP 启动和读取。保留原尺寸 JPEG、PNG 摘要与设备记录，未把本机工作目录送入 Git。

|成片与检测|渲染秒数|采样显存峰值|黑位 / 白位|
|---|---:|---:|---:|
|[2017 南侧入口](../../renders/v3.2.0/2017-south_entry-4k.jpg) · [记录](2017-south_entry-4k.json)|214.46|7,474 MiB|0.2601% / 0.0026%|
|[2025 步行街](../../renders/v3.2.0/2025-street-4k.jpg) · [记录](2025-street-4k.json)|257.17|7,280 MiB|0.4523% / 0.0212%|

2017 年原片未能定位该户，保留无字牌面。检查门扇、收边、踏步缝与橱窗后，近景仍可看到首饰托架的重复。与[上一版同视角 4K](../v3.1.0/2025-street-4k.json)对照，秋季整街黑位从 0.7447% 降至 0.4523%，北沿百叶和衬面开始可见。中景雨棚内的人物和长椅仍暗。两期未做现场逐户复核，没有新的外部评分。
