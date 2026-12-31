# 笔记本接手与单帧渲染

本机复核始于 [v3.1.0](../research/v3.1.0/README.md)。Windows 11 上已用 4.5.18 LTS 保存、5.3.1 读回与 OptiX 渲染，v3.4.0 已另在 4.5.18 LTS 核对两个年代的链接与默认视图。下述首批数据来自 v3.0.0 交接时，后续新增分区时以当前 SHA256SUMS 与对应版本读回报告为准。

交接时按 Windows 11、PowerShell、Python 3.12 和 RTX 5060 Laptop 编写。本机已核对 i7-14650HX、约 32 GB 内存和 8151 MiB 独显显存。建议使用支持该显卡的官方 Blender 4.5 LTS 和匹配的 NVIDIA Studio 驱动。最初的 v3.0.0 文件由 Linux Blender 4.3.2 写出。当时的云端没有 NVIDIA 设备，首轮 Windows 实测数据见上方 v3.1.0 链接。

## 直接查看两期模型

本地已备齐文件时，直接用 Blender 的“文件 → 打开”载入 `v3/model/jiangyin-2017.blend` 或 `v3/model/jiangyin-2025.blend`。保留同级 `tiles` 与 `people`。v3.4.0 包含 2 个主场景、20 个分区和 10 个人物库。无需 Python 环境即可浏览。建议一次只打开一个年代。

保持“加载界面”启用。默认从斜上方看向街道，采用实体着色和顶点色。鼠标置于三维视图区，拖中键旋转，Shift 加中键平移，滚轮缩放。小键盘 0 切换主相机和自由视角，2017 指向西口，2025 指向步行街。自由视角中 Shift 加反引号可进入导航，W A S D 移动，鼠标控制方向，左键确认，Esc 取消。以上按 Blender 默认键位。专用镜头光照只在渲染脚本中按名称应用，实体视图和从主文件直接渲染的天空会与脚本出图有差别。

可在按下文准备好环境后，用 `& $py v3/mcp/client.py v3/local/check_open.py v3/model work/open-v34.json` 复核启动布局、镜头、顶点色及相对链接。结果见 [5.3.1](../research/v3.4.0/startup.json) 和 [4.5.18 LTS](../research/v3.4.0/startup-lts.json)。

在 Windows 上若直接打开仅有控制台闪过，可先等高显存任务结束。此机已成功打开 2025 场景的快捷方式指向安装目录中的 `blender-launcher.exe`，参数是 `--factory-startup --gpu-backend opengl "主文件完整路径"`。这只指定此次启动的配置与视口后端，可能再次出现快捷设置界面。正常打开时无需更改全局设置或文件关联。最初的无窗口退出未确定根因。

## 先保留完整目录

开发优先使用 Git。新工作目录可运行以下命令。已有仓库先用 `git status -sb` 保护现有修改，获取远程建模分支并快进到最新发布。仅预览时可以完整解压交接包，进入含 `HANDOFF.md` 的目录并跳过克隆。

```powershell
git clone --branch modeling/jiangyin --single-branch --depth 1 https://github.com/fanfanfan2003/3d_modeling.git
cd 3d_modeling
```

以下从项目根目录运行。保留 `v3/model/tiles` 和 `v3/model/people` 的相对位置。已有合适虚拟环境时可复用。不需要全局安装 Python 包、手动注册 Blender 插件、打开网络端口或启动另一个 Blender 窗口。

```powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r v3/local/requirements.txt
& $py v3/local/verify.py
& $py v3/local/render.py --edition v3 --year 2025 --level probe --device OPTIX
```

`verify.py` 比对当前版本的全部清单文件。v3.0.0 有 29 个，v3.2.0 新增 2 个 south 库，v3.4.0 新增 1 个 west 库。若显示文件已改动，先确认本地是否有未提交的修改。`--record` 仅用于发布新模型，不能用来绕过校验。`probe` 通过 MCP 加载场景并探测设备，不渲染图像。在输出所指的 `work/v3/local/<日期时间>-2025-street-probe` 里检查两份文件。

- `request.json` 记录 Blender 路径和请求参数。如果找得到 `nvidia-smi`，还会记录驱动版本及当时的可用显存和总显存，单位 MiB。探测时的空闲值无法代替渲染峰值。
- `blender.json` 应显示 `chosen=OPTIX`、`cycles_device=GPU`、`active_cards` 包含目标显卡、`missing_assets=[]`，并列出相机。v3.0.0 两期主文件分别有 12 和 15 个相对链接库。v3.4.0 对应 14 和 16 个。

## 试拍通过再提高采样

```powershell
& $py v3/local/render.py --edition v3 --year 2025 --level smoke --camera street --device OPTIX
& $py v3/local/render.py --edition v3 --year 2017 --level smoke --camera fudi_spring --device OPTIX
& $py v3/local/render.py --edition v3 --year 2025 --level preview --camera street --device OPTIX
& $py v3/local/render.py --edition v3 --year 2017 --level preview --camera fudi_spring --device OPTIX
```

先看行人脚底、门窗反射、树下接触阴影、灯罩和白墙。若构图和材质已确认，再选择所需机位输出大图。图像为 16 位 RGB PNG，每次写入独立目录，主场景保持原样。

```powershell
& $py v3/local/render.py --edition v3 --year 2025 --level final --camera street --device OPTIX
& $py v3/local/render.py --edition v3 --year 2017 --level final --camera fudi_spring --device OPTIX
```

| 档位 | 宽度 | 采样上限 | 用途 |
|---|---:|---:|---|
| `smoke` | 416 | 2 | 验证能否生成图像 |
| `preview` | 1440 | 48 | 复核构图、光照、可见细节 |
| `final` | 3840 | 128 | 按相机比例输出。`street` 为 3840 × 2400 |
| `detail` | 4096 | 256 | 近景检查 |

参数可用 `--width 1920 --samples 64` 覆盖。Cycles 使用自适应采样，默认用 CPU Open Image Denoise 处理降噪，`--raw` 关闭降噪。广济古泉的 `fudi_spring`、`fudi_rims`、`fudi_stone`、`fudi_west` 前缀机位会切换为对照照明。其他机位沿用当期太阳。场景默认保存的渲染配置和脚本一次性覆盖的参数有区别。

## 排查

- 找不到 Blender 或找到旧版时，给 `render.py` 追加 `--blender "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"`，按实际位置调整。独立测试 MCP 时设置 `$env:JY_BLENDER` 指向同一文件，再运行 `& $py v3/mcp/client.py test`。日志在 `work/v3/mcp`。
- 若 OptiX 不可用，程序会报错并退出。检查驱动、Blender 版本和设备列表。可以明确试 `--device CUDA` 或 `--device CPU --raw`，并在评审记录中保留实际后端。GPU 主要缩短等待，模型的尺度和光影问题仍要调整。
- 显存不足时，先关闭占用独显的其他程序，单次只跑一个场景，试 `--tile 256`、降低输出宽度。分块只减轻部分缓冲区压力。若几何和纹理本身超出预算，需按机位裁减不可见分区或改用 CPU。
- `work` 为本地缓存。MCP 插件有执行 Python 的权限，只发送可信项目脚本。图像序列检查和分区重建另见 [工程说明](../README.md)。

## Windows 连续帧和灰度检查

在仓库根目录操作。以下同时演示检查已保存场景与导出连续帧。将路径改为本机实际值，先确认输出目录为空。单帧入口仍只依赖 requirements.txt。

```powershell
$env:JY_BLENDER = "D:\application\Blender\blender.exe"
$env:PYTHONUTF8 = "1"
$env:THREADS = "18"
& $py -m pip install -r v3/local/review-requirements.txt
$env:IMAGEIO_FFMPEG_EXE = (& $py -c "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())")
& $py v3/mcp/client.py v3/src/check_walkers.py v3/model work/check/feet.json
& $py v3/mcp/client.py v3/src/inspect_scene.py work/check v3/model/jiangyin-2017.blend v3/model/jiangyin-2025.blend
& $py v3/mcp/client.py v3/src/clearance.py v3/model/jiangyin-2025.blend work/check/route-2025.json
& $py v3/mcp/client.py v3/src/walkthrough.py v3/model/jiangyin-2025.blend work/seq25 street_walk 45 512 8 OPTIX
& $py v3/src/review.py work/seq25/street_walk work/review25
& $py v3/src/contact.py work/review25 work/seq25/street_walk 45
```

附加 OPTIX 参数会要求 Cycles 启用 GPU，在 Blender 内使用 CPU OIDN。检查程序依据同目录的 device.json 跳过二次降噪，保留多层 EXR 检查。旧 Linux CPU 流程仍需 Python oidn。避免复用旧批次文件夹。分镜使用系统微软雅黑。发布前人工回看 index.jpg 及被标记的原帧，保留相机表、阈值和发现。Windows 上按需设置 JY_TILE_DIR 指向草稿目录的 tiles 子目录，分块 save 会写到那里，总装的目标目录另传。

## 同光照机位连拍与拆分检查

单机位可按上文冷启动。对同一年、同一光照的连续静帧，可将相机名用英文逗号连成字符串，复用同一个已打开的场景。每张图仍重建 Cycles 数据。不要把古泉参考阴天机位与街区日照混在一批。本机完整 2025 模型在其他程序占用较多显存时速度波动大，可分成单相机运行。不存在自动回落到 CPU 的成功记录，遇到问题要查看 blender.json 中的 issue 和实际启用设备。

```powershell
& $py v3/mcp/client.py v3/local/cycles_job.py v3/model/jiangyin-2017.blend work/batch OPTIX "fudi_spring,fudi_rims" 1440 48 512 denoise
```

[南侧分区](../research/v3.2.0/README.md)记录了按组替换、老版本机位复核、门槛净距、分层剖视和暗部反查的调用方法。
