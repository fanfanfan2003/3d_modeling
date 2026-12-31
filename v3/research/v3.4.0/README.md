# v3.4.0 · 人民中路西口与华联钟楼

[2017 年复拍](../../renders/v3.4.0/after/2017-clock_west.jpg) · [同机位改动前](../../renders/v3.4.0/before/2017-clock_west.jpg) · [2025 年同机位](../../renders/v3.4.0/after/2025-clock_west.jpg) · [可旋转模型的打开方法](../../local/README.md)

## 范围与依据

[西口照片 E17](https://commons.wikimedia.org/wiki/File:江阴人民中路步行街2017.jpg) 由 Huanokinhejo 拍摄，许可为 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。[库内原片](../../../references/江阴老城中心/street/licensed/renmin_street_west_entrance_2017_CC-BY-SA-4.0_Huanokinhejo.jpg) 为 4032 × 3024，EXIF 记载 iPhone X、2017 年 12 月 16 日 13:50:09。沿用[西口控制点](../street/west-2017.csv)的 1240 × 930 坐标。两期 `clock_west` 相机位置均为 (−22.419, 3.537, 1.828) m，镜头为模型中的 29.167 mm。这些数值描述场景与画面配准。未获得现场测绘图。

- **2017 年 12 月** 增加独立 [west 分区](../../model/tiles/west-2017.blend)的 34 组 W3 几何，补齐宣传亭、六根护栏立柱与菱格、双旗灯、灯箱、信号灯、两轮车队列、树冠和南侧沿街商业。保留原车流位置，调整前景白车和路面。西口可辨的无偿献血、爱心、生命等字样按原照建模，有疑义的小字或遮挡图案仅保留色块或作近似。
- **2025 年 9 月** 保留该期商铺、车流和地铁口。模型读回未见 W3 组、旧亭及 `west_walk`，也未将 2017 年的广告和队列移至秋景。两个年代共用坐标，分别保存钟楼与地形文件。
- 右侧 V2 地块原对象名为“20 · 百乐城”，2017 版以原有约 37 × 43 m 控制范围重建可见立面。依据画面保留 sunshine 标识、屋面广告可辨的 THE MO 部分及外挑支架。[2019 年江苏阳光收购报告书摘要](https://vip.stock.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?id=5654960&stockid=600220)第 1-8-2 页记载阳光时尚服饰（江阴）有限公司地址为江阴市人民中路 87–91 号，仅作邻近地址佐证。原照片以外的广告内容、2017 年整幢权属与各层经营状况均未核实。
- [电子屏](../../renders/v3.4.0/after/2017-west_screen.jpg)有独立箱体、边框与显示面。仅在 E17 的屏幕四边形内做透视校正、邻域取样、色值变换，得到 161 × 97 的顶点色网格，读回为 15,617 点、9.51 × 5.91 m。屏幕图像改编部分沿用 Huanokinhejo 的 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。[实现](../../src/west_retail.py)不依赖运行时外部照片，未将整帧街景映射为背景。

## 几何和材质读回

[西口读回](west.json) · [MCP 检查程序](../clock/read_west.py) · [宣传亭](../../renders/v3.4.0/after/2017-west_kiosk.jpg) · [菱格护栏](../../renders/v3.4.0/after/2017-west_rail.jpg) · [南沿标牌](../../renders/v3.4.0/after/2017-west_signal.jpg) · [钟面](../../renders/v3.4.0/after/2017-west_dial.jpg) · [檐口](../../renders/v3.4.0/after/2017-west_cornice.jpg)

1. 宣传亭底座读回 8.5213 × 2.443 m，含屋顶构件的墙板组高 3.35 m。进深、背侧开门、花池和树石依照片推断。14 个支撑点相对各自局部表面的最大绝对间隙为 1.09 mm。西北、西南两角底点误差 0.020、0.022 px，屋檐高度投影有 −0.44、−0.56 px 偏移。三盏灯顶高度偏移在 0.02 px 以内。原表上沿只记录纵坐标，按底点横坐标比较，灯箱上沿的二维误差为 14.071 px。护栏广告右端为避开铺装边界，底点偏移 1.191 px。对同一照片的拟合精度不能转换为现场定位精度。
2. [南侧铺装](../../src/west_square.py)按道路边界、步行区和商建控制范围裁切，补足约 1240.346 m²，板缝 4 mm，顶面 z = 0.0297 m。此处铺装范围及转角均属推演。[紫篷车](../../renders/v3.4.0/after/2017-west_canopy.jpg)和[右侧五辆两轮车](../../renders/v3.4.0/after/2017-west_cycles.jpg)的 12 处轮底与地面间距按 0.001 mm 取整均为零。逐车和已检查的其余两轮车、信号灯、标牌、矮绿篱及前景机动车做网格相交测试，未检出交叠。检查范围不包括所有街区物件。
3. 五组冬冠新增枝条均与原树枝干相交，和检查范围内的亭体、旗灯及标牌未检出交叠。2017 年新增八名虚构成年行人，复用四种冬装原型。逐人核对位姿和[鞋底](soles.json)，每人较低一脚的最小间距在 0 到 0.4 mm 之间，另一脚允许随步态抬起。冬季 32 个位置、秋季 31 个位置均与[人流生成程序](../../src/pedestrian_sites.py)一致。
4. [钟楼](../../src/clock_finish.py)增加镂空配重、金属针尖、紧固件、边框和檐口石材的连续顶点色雨痕。西侧时针和分针从轴心到针尖分别为 1.530 和 2.065 m，按模型局部坐标相对十二时方向的弧度为冬季 1.021、−1.092 和秋季 1.165、−1.023。时钟显示是造型值，未将其当作拍摄时间。
5. [白色旅行车](../../renders/v3.4.0/after/2017-west_wagon.jpg)保留车身位置和轮胎，修改后侧窗轮廓、深色玻璃、车顶架、尾翼和尾柱。背面和内饰缺乏对应视角。移除西口车道上方约 162.556 m² 的重叠步行底面，补路缘。两期斑马线标线顶面从高出沥青 4.5 mm 调到 1.2 mm。

[轮胎检查程序](../traffic/contact_wheels.py)在每个 T3 低位接地区的中心和四个极值点向下检测道路、底面和铺地。缺支撑或有一点离地、穿地超过 3 mm 即计异常。共 2500 次取样，[改动前](tyres-before.json) 2017 年 15/256、2025 年 11/244 处异常，最大穿入 49 mm。[改动后](tyres.json)分别为 0/256 和 0/244，所有样点的间距介于 −1.2 至 +0.4 mm。新增两轮车的检测单列。该检查描述静态模型，未模拟载荷或轮胎受压。

## 光照、材质和同机位复拍

[25 张检查图与 8 组前后记录](stills.json) · [36 个照片取样区](photo.json) · [取样程序](../clock/west_samples.py) · [西口光照](../../src/west_light.py)

以 v3.3.0 主文件作基线。Blender 5.3.1、Cycles OptiX、RTX 5060 Laptop GPU、1440 px 宽、48 采样、AgX。两期分开比较，机位与曝光固定，2017 为 +0.016，2025 为 −0.093。西口 4∶3 画幅为 1440 × 1080。

2017 主场景常规太阳高度角、方位角为 19.22°、224.76°。仅复拍 2017 的 `clock_west`、`traffic_west`、`west_*` 时按 E17 的拍摄时间估算冬日下午光源。假定 EXIF 为东八区，太阳高度角为 28.277°，方位角为 210.287°，Blender 能量参数取 3.84，角直径取 0.091 rad。天空的云层、方向亮度和光源宽度由画面拟合。2025 主场景保留 41.2304°、118.2985°。直接从默认场景按 F12 与脚本复拍可能存在光照差异。

| 对照区域 | 数量 | 改动前 ΔE76 中位数 | 改动后 ΔE76 中位数 | 色差减小 |
|---|---:|---:|---:|---:|
| 钟楼与华联 | 17 | 11.15 | 10.01 | 8 |
| 天光 | 4 | 8.83 | 3.64 | 4 |
| 街景 | 15 | 18.93 | 6.06 | 13 |

各取样框以中位 RGB 转 Lab 比较。拱侧青玻璃由 11.92 增至 17.23，门头石材由 11.56 增至 18.56，出租车前轮由 9.79 增至 14.70。2017 西口全图黑位截断从 0.4921% 升到 1.5254%，亮端从 0.0035% 降至 0.0030%。[驾驶位](../../renders/v3.4.0/after/2017-traffic_driver.jpg)仪表板、方向盘与脚部空间偏暗，黑位截断 46.2604%，仅作内部结构检查。[前轮特写](../../renders/v3.4.0/after/2017-traffic_tire.jpg)黑位截断 8.3217%。2025 年沿用出租车检查机位时，该处未布置 2017 年同一辆车。

同源照片同时用于拟合和复核，颜色变化包含几何、取景遮挡、材料和天空的共同影响。西口左侧尖顶及墙体与现有公园边界存在定位疑问，暂未补出。背景楼层、车窗反射、远处人流及店内陈设仍有推断。未取得独立相似度测评或外部复评分数。

## 路线与画面检查

[西口宣传亭](../../renders/v3.4.0/2017/west_walk/review.mp4) · [2017 钟楼店面](../../renders/v3.4.0/2017/clock_walk/review.mp4) · [2025 钟楼店面](../../renders/v3.4.0/2025/clock_walk/review.mp4)

三段共 112 帧，512 × 288，每帧 8 采样，Cycles OptiX，OpenImageDenoise 在 CPU 降噪。逐段回看标记帧和其余缩略帧。仅相机移动，人物为静态姿势。两期钟楼以相同路线从街角进入首层门店。

| 路线和帧记录 | 长度 | 帧数 | 黑位截断标记帧 | 黑位峰值 | 相邻曝光偏移绝对值峰值 |
|---|---:|---:|---|---:|---:|
| [2017 西口](../../renders/v3.4.0/2017/west_walk/frames.json) | 12.2149 m | 36 | 0000–0021 | 3.3664% | 0.0024 EV |
| [2017 钟楼](../../renders/v3.4.0/2017/clock_walk/frames.json) | 26.4855 m | 38 | 0000–0016 | 4.7092% | 0.0120 EV |
| [2025 钟楼](../../renders/v3.4.0/2025/clock_walk/frames.json) | 26.4855 m | 38 | 0000–0021、0036–0037 | 6.1035% | 0.0196 EV |

西口前半程树冠暗部较重，后半程红衣行人从画面右缘掠过亭前。钟楼两期的柱面、门楣及标牌有暗部截断，2025 年 0004 和 0005 两帧还标记了暗区占比，最高为 17.3672%。商店后墙采用暗色材质，终点仍可见截断。三段的中心近景遮挡和直射光突跳检测峰值均为 0，局部帧间亮度差异仍有检出。小尺寸低采样检查不排除细枝、反光与噪点闪烁。

## 模型交付与 4K

[2017 年西口 3840 × 2880](../../renders/v3.4.0/2017-clock_west-4k.jpg) · [渲染和显卡采样记录](2017-clock_west-4k.json)

Cycles OptiX 128 采样，512 px 分块，耗时 328.27 s，黑位截断 2.1361%，亮端截断 0.0043%。用 nvidia-smi 约每 0.5 s 采集一次，664 个样本中整卡已用显存最大 7645 MiB，利用率最大 99%。启动采样时已用 5557 MiB。数据包含其他程序的负载，不能作为 Blender 独占显存或连续峰值。

| 主文件检查 | 顶点 | 三角面 | 材质 | 场景对象 | 链接库 | 净空采样 |
|---|---:|---:|---:|---:|---:|---:|
| [2017 年 12 月](jiangyin-2017.json) | 8,875,810 | 10,850,046 | 258 | 2,047 | 14 | [4163 点](route-2017.json) |
| [2025 年 9 月](jiangyin-2025.json) | 8,235,348 | 10,519,824 | 289 | 2,125 | 16 | [4631 点](route-2025.json) |

两期各 123 个相机，外链缺失、孤立顶点和零面积三角面各为 0。[清单](../../model/SHA256SUMS)有 32 个 Blender 文件。两期各 10 条路线，共 8794 个检查点，头部、肩部、地面、顶部告警与相机接触均为 0。本轮渲染三段连续画面，其余路线仅检查几何。

[5.3.1 读回](startup.json) · [4.5.18 LTS 读回](startup-lts.json) · [检查脚本](../../local/check_open.py)。两期均从独立交付目录启用文件界面、禁用内嵌脚本读回。默认打开可旋转透视视图，实体着色、顶点色，2017 主相机为 `clock_west`，2025 为 `street`。2025 年场景另在本机从 Windows 文件资源管理器经 Blender 5.3.1 的图形启动器以默认配置、OpenGL 视口打开，已见街区和视角变化。2017 年仅验证后台读回。早先桌面启动未留下窗口，无对应的明确崩溃日志，未确定单一原因。OpenGL 用于桌面浏览，正式渲染仍使用 Cycles OptiX。

## 重建和回归检查

按[本机说明](../../local/README.md)准备 MCP 和 Python 环境，模型写入使用 Blender 4.5.18 LTS。下列步骤说明从 v3.3.0 基础模型加上本版源码和人物数据构建的顺序。保持旧分区只读，先复制旧 `tiles`、`people` 到独立暂存目录，将 `JY_TILE_DIR` 指向其中的 `tiles`。独立 Python 的模块搜索路径应包含 `v3/src`、`v2/src`、`src`，`CJK_FONT` 指向 NotoSansCJK-Bold.ttc，`CJK_FONT_DIR` 指向字体目录。字体文件不随分区分发。

1. 对 `west 2017`、`terrain 2017`、`terrain 2025`、`canopy 2017` 依次执行 `python v3/src/detail.py 分区 年份` 和 `python v3/mcp/client.py v3/src/look.py 分区 年份 save 640 6`。西口分区会读取库内原照。
2. 用 `detail.py tower_fabric 年份` 生成两期钟楼改动组，`detail.py wagon_fabric 2017` 生成旅行车。各次经 `python v3/mcp/client.py v3/src/replace_groups.py 原分区文件 缓存.npz 暂存分区文件` 替换同名组。两份分区源文件均用 `clock-年份.blend`，车辆用 `traffic-2017.blend`，对应缓存为 `work/v3/组名/年份.npz`。
3. 每个年代单独调用 `python v3/mcp/client.py v3/src/district_scene.py 年份 暂存目录`。对暂存目录分别运行下列检查。核对通过后才更新模型清单。

```powershell
& $py v3/mcp/client.py v3/local/check_open.py work/stage34 work/open34.json
& $py v3/mcp/client.py v3/research/clock/read_west.py work/stage34 work/west34.json
& $py v3/mcp/client.py v3/research/traffic/contact_wheels.py work/stage34 work/tyres34.json
& $py v3/mcp/client.py v3/src/check_walkers.py work/stage34 work/soles34.json
& $py v3/mcp/client.py v3/src/inspect_scene.py work/audit34 work/stage34/jiangyin-2017.blend work/stage34/jiangyin-2025.blend
& $py v3/mcp/client.py v3/src/clearance.py work/stage34/jiangyin-2017.blend work/audit34/route-2017.json
& $py v3/mcp/client.py v3/src/clearance.py work/stage34/jiangyin-2025.blend work/audit34/route-2025.json
```
