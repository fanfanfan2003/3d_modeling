# 江阴老城 V3 工程说明

[v3.4.0 · 人民路西口、钟楼与轮胎接地](research/v3.4.0/README.md) · [v3.3.0 · 古泉碑刻、檐椽和井台](research/v3.3.0/README.md) · [v3.2.0 · 南侧店面和北沿侧窗](research/v3.2.0/README.md) · [v3.1.0 · Windows 实机与步行街前后复拍](research/v3.1.0/README.md)

[交接与本地提示词](../HANDOFF.md) · [RTX 笔记本操作步骤](local/README.md) · [MCP 架构](mcp/README.md) · [主场景检查](research/handoff/README.md)

| 2025 年 9 月人民路 | 2017 年 12 月澄江福地 |
|---|---|
| ![人民路](renders/preview/2025/street.jpg) | ![广济古泉](renders/preview/2017/fudi_spring.jpg) |

这两张为总装过程中的 Cycles 样片。另有[书房室内 3840 × 2560 分区试片](renders/park-test/park_read.jpg)、[北沿橱窗](renders/preview/2025/fudi_window.jpg)、[铜像](renders/preview/2017/sculpture_carrier.jpg)、[人物头部](renders/preview/lin/portrait.jpg)、[步态](renders/preview/lin/walk.jpg)及[手部](renders/preview/lin/hand.jpg)。分区试片不含全部环境，人物为虚构的着装成年人。书房陈设为推演。

## 文件与定位

- `model/jiangyin-2017.blend` 与 `model/jiangyin-2025.blend` 是两个入口。主文件含基础街区及相机，按相对路径链接分区和人物。保留整个 `v3/model` 即可加载，首次查看不需运行建模脚本。打开默认自由旋转，小键盘 0 切到当期主镜头。见[浏览操作](local/README.md)和[启动读回](research/v3.4.0/startup.json)。V2 的网页和 GLB 仍展示旧版。
- `src/district_scene.py` 从 V2 保留外围建筑并按分区的替换清单更新。`terrain`、`paving`、`canopy`、`mall` 表示地形道路、附加铺地、树冠实例和步行街设施。`park`、`fudi`、`clock`、`traffic` 表示公园与书房、福地和北沿店面、钟楼商业街角、交通。`south` 表示人民路南侧三段店面。`west` 的宣传亭、右侧商业立面、两轮车与补植冬冠仅在 2017 年引入。`station` 仅 2025 年使用。两个年代使用相同的 ENU 米制坐标，原点为 WGS84 120.266511° E，31.9082347° N。X 向东、Y 向北、Z 向上，零高程为建模基准。范围沿用 V2，约 0.405 km²。
- `src/finishes.py` 定义材质与表面细节，`src/daylight.py` 设置方向光、天空和间接光，`src/look.py` 包含相机、分区保存及阴天对照。2017 冬季阳光由照片估计。2025 采用 9 月 17 日约 09:08 的示例太阳方位，气象与曝光仍需实景标定。
- `data/people-*.json` 由 `src/pedestrian_sites.py` 生成，`src/casting.py` 实例化。四个冬装原型用于 32 个位置，六个暖季原型用于 31 个位置。近景仍看得出重复和衣发细节不足。`model/people` 内的 .blend 已打包所用眼睛和皮肤遮罩。
- [人民路路网和截面](research/street/README.md) · [北沿及福地](research/fudi/verification.md) · [广济古泉铜像](research/sculpture/README.md) · [南侧证据](research/south/HANDOFF.md) · [公园和书房](research/park/README.md) · [站口](research/station/README.md) · [钟楼](research/clock/README.md) · [车辆](research/traffic/HANDOFF.md)。各页记录原始证据、测算、假设和授权。初始底图及历史资料见 [V2 资料核查](../v2/research/verification.md)。地图含 © OpenStreetMap contributors，[ODbL](https://www.openstreetmap.org/copyright)。

## 复现与修改

以下重建步骤适用于完整 Git 工作树的 Linux 环境。只做本地单帧渲染请用 [Windows 说明](local/README.md)。保留未提交修改，先用临时输出路径验证。分区 `save` 和总装会覆盖对应 .blend，重建前请确认手工编辑已保存到独立文件或源码。

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r v3/requirements.txt
export MCP_PYTHON="$PWD/.venv/bin/python"
export PYTHONUTF8=1
python v3/mcp/client.py test
python v3/local/verify.py
```

需要 Blender 及其内置 Python 的 NumPy 和 requests。复现文字几何使用 Debian `fonts-noto-cjk`，字体路径为 `/usr/share/fonts/opentype/noto`。连续帧后处理使用 OpenEXR、OIDN、Pillow 和系统 ffmpeg。Linux 的 OIDN 辅助包不属于 Windows 单帧流程。

仅重建人物或含人物雕塑的分区才需取上游数据。`python v3/fetch_people.py` 从 MakeHuman Community 的固定提交获取 [MakeHuman](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/LICENSE.ASSETS.md) HM08 网格、形态、骨架权重及眼睛与 [MPFB2](https://github.com/makehumancommunity/mpfb2/blob/33c2ef9af463d4e3c245026dfb5e27902584102c/LICENSE.ASSETS.md) 皮肤遮罩。所用美术资产按各自 LICENSE.ASSETS.md 的 CC0 许可。脚本会核对已存在的检出，不重置本地仓库，不导入上游程序。不要把原始检出和工作缓存加入本仓库。

```bash
# 示例，仅按改过的分区执行
python v3/fetch_people.py
bash v3/actor.sh lin save
bash v3/preview.sh fudi 2017 save
bash v3/preview.sh mall 2025 save
# 改过人流源坐标时再执行
PYTHONPATH=v3/src:v2/src:src python v3/src/pedestrian_sites.py
# 组装并冷启动复核
python v3/mcp/client.py v3/src/district_scene.py 2017
python v3/mcp/client.py v3/src/district_scene.py 2025
python v3/mcp/client.py v3/src/inspect_scene.py work/audit v3/model/jiangyin-2017.blend v3/model/jiangyin-2025.blend
python v3/mcp/client.py v3/src/clearance.py v3/model/jiangyin-2025.blend work/audit/route-2025.json
```

`v3/src/detail.py` 在独立 Python 中生成 NumPy 网格缓存。场景操作、保存和渲染均经 MCP。区分脚本的 `save` 模式与临时机位试片，后者可能含测试地面。改动分区链接、相机、人物摆位或日期后要重新总装。若改动模型并验证通过，发布前更新 `python v3/local/verify.py --record` 并再次验证。

## 连续帧审查

```bash
THREADS=2 bash v3/render.sh v3/model/jiangyin-2025.blend work/v3/test/2025 work/v3/review/2025 street_walk 25 640 6
```

此处为 Linux 的 CPU 检查流程，与笔记本单张 OptiX 入口分开。`walkthrough.py` 以路径距离插值位置和镜头朝向，保存多层 EXR、PNG 和相机矩阵。`review.py` 通过深度和矩阵将相邻帧重投影，排除无效深度与遮挡变化，检查截断、曝光、近景、直射光和帧间异常。`contact.py` 写分镜索引和静音 MP4。保留参考帧、阈值及人工判断。更换镜头、分区或光照后需要重拍。自动检测不量化实景相似度。
