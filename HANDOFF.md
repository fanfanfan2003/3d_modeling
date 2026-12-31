# 江阴市中心交接 · v3.0.0

> 后续进度见 [v3.4.0 · 人民路西口、钟楼与轮胎接地](v3/research/v3.4.0/README.md) · [v3.3.0 · 古泉碑刻、檐椽和井台](v3/research/v3.3.0/README.md) · [v3.2.0 南侧门店和北沿侧窗](v3/research/v3.2.0/README.md) 与 [v3.1.0 本机复核与步行街](v3/research/v3.1.0/README.md)。下文保留原始交接状态。开发请以建模分支最新 VERSION 为准。

用户决定转到本地会话，云端在此版本收尾。正式开发分支为 `modeling/jiangyin`，交接标签为 `v3.0.0`。原始调查资料保留在仓库。新会话先读 [AGENTS.md](AGENTS.md)，再看 [笔记本操作步骤](v3/local/README.md)、[核验与未解决项](v3/research/handoff/README.md) 和 [工程说明](v3/README.md)。

## 可直接交给本地会话的提示词

> 请接手 fanfanfan2003/3d_modeling 的 modeling/jiangyin 分支，保留本地已有改动，先核对 v3.0.0 交接基线并阅读 AGENTS.md、HANDOFF.md 和 v3/local/README.md。在我的 RTX 5060 Laptop、i7-14650HX、32 GB 机器上，先验证 29 个 Blender 文件，再通过仓库的 MCP 客户端探测 OptiX，确认日志记录了正确 GPU 和零缺失资源。先试拍 2025 年 street 与 2017 年 fudi_spring，给我看同机位预览及实测耗时。无法使用显卡时先说明实际后端和原因。
>
> 保持 2017 年 12 月和 2025 年 9 月两个独立场景。所有 Blender 场景读取、修改、检查、保存及渲染都通过 MCP 操作。以真实同期地图、照片和文字为依据，先处理 street_walk 的路人避让、步行街光影与南侧门店，再精修广济古泉、钟楼与中山公园。重视地砖接缝、玻璃和窗框、店内尺度、植物、座椅、路人面部与肢体，人物采用虚构身份。每轮记录尺寸、几何、材质、连续帧检查和同机位前后对照，再对入选画面做 4K 渲染。把实测、照片估计和缺资料的推演分开。90% 相似度及外部 100 分是目标，不能自行认定达标。每轮完成后按 AGENTS.md 编号、提交、推送并核对远端。

## 先打开这两份

| 年代 | 主场景 | 首批机位 |
|---|---|---|
| 2017 年 12 月 | [jiangyin-2017.blend](v3/model/jiangyin-2017.blend) | `fudi_spring` 古泉，`clock_west` 西口，`traffic_taxi` 出租车 |
| 2025 年 9 月 | [jiangyin-2025.blend](v3/model/jiangyin-2025.blend) | `street` 步行街，`shops` 店前，`park_read` 书房，`station_entry` 站口 |

**完整保留 `v3/model`。** 两个主文件依赖 17 个分区库和 10 个人物库。主场景不需要云机、远程连接、原来的临时缓存或重新下载人物源数据。交接 ZIP 提供 V3 文件和说明，开发、重建和推送请使用完整 Git 工作树。请勿只下载 GitHub 上的单个 .blend。`main` 不作为本轮开发入口。

[步行街过程样片](v3/renders/preview/2025/street.jpg) · [广济古泉过程样片](v3/renders/preview/2017/fudi_spring.jpg) · [书房 4K 试片](v3/renders/park-test/park_read.jpg) · [公园连续帧](v3/renders/review/park_walk/review.mp4) · [地铁口连续帧](v3/renders/review/station_walk/review.mp4)

## 验证边界和建议顺序

1. **本机验证。** Linux、Blender 4.3.2、Cycles CPU 已经通过两期主场景冷启动、资产检查、单帧试渲和路线几何扫描。无缺失外链、孤立顶点或零面积三角面。Windows 为推定平台，真实 OptiX、峰值显存和速度尚未实测。先做 `probe` 与 `smoke`，再做 `preview`。两张 CPU 试渲噪点多，只用于验证完整链路。
2. **镜头和光影。** [路线记录](v3/research/handoff/README.md)列出 2017 年 12 m 附近和 2025 年 10.4、35.7 m 附近的行人干涉，以及旧分区视频需回看帧号。先处理遮挡和步行街黑位截断，再评估朝向、天空亮度、阴影软硬、玻璃反射与路面粗糙度。固定机位、曝光及同一输出尺寸比较。`shops` 近处人物可能被裁切。
3. **沿街证据。** [人民路](v3/research/street/README.md)文献长 450 m，地图中心线 438.344 m，模型保留后者。优先修[南侧三段店铺](v3/research/south/HANDOFF.md)，目前仍用 V2 几何。[北沿与福地](v3/research/fudi/verification.md)只有部分首层室内可用，店铺陈设、内部隔断、未见楼层均不能按实测介绍。2017 年西口旧临时亭与护栏组已经移出 V3，待用同期原片复建。[车辆](v3/research/traffic/HANDOFF.md)已合并，轮胎接地、遮挡、车内和两轮车队列仍需复核或补建。
4. **年代和评分。** [广济古泉](v3/research/fudi/README.md)部分 2017 临时布景依据 2016 年 10 月照片推定延续。2025 版已去除部分旧临设，后景轮廓仍有假设。[钟楼](v3/research/clock/README.md)、[站口](v3/research/station/README.md)、[书房与公园](v3/research/park/README.md)均有单独的投影、尺寸和材料记录。范围约 0.405 km²，尚无全区实测图纸、逐室资料和统一评分集。外部给旧图的 50 分不等于对 V3 的评审，本版未获 100 分复评，未验证照片相似度超过 90%。
5. **发布。** 只暂存已核实且可分发的文件，模型变更后刷新 SHA-256 清单和读回报告。使用 `python tools/finish_iteration.py "本轮中文说明"` 生成下个版本。若推送中断，检查远端后用 `--retry` 重试原标签。保留版本历史。
