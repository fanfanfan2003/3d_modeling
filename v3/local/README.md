# 笔记本接手与单帧渲染

这里按 Windows 11、PowerShell、Python 3.12 和 RTX 5060 Laptop 编写。用户提供了 GPU、i7-14650HX 和 32 GB 内存，操作系统与显存尚待本机确认。建议使用支持该显卡的官方 Blender 4.5 LTS 和匹配的 NVIDIA Studio 驱动。交付文件由 Linux Blender 4.3.2 写出。云端没有 NVIDIA 设备，尚未实测 Windows 的进程通信、OptiX、显存占用或耗时。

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

`verify.py` 比对发布的 29 个文件。若显示文件已改动，先确认本地是否有未提交的修改。`--record` 仅用于发布新模型，不能用来绕过校验。`probe` 通过 MCP 加载场景并探测设备，不渲染图像。在输出所指的 `work/v3/local/<日期时间>-2025-street-probe` 里检查两份文件。

- `request.json` 记录 Blender 路径和请求参数。如果找得到 `nvidia-smi`，还会记录驱动版本及当时的可用显存和总显存，单位 MiB。探测时的空闲值无法代替渲染峰值。
- `blender.json` 应显示 `chosen=OPTIX`、`cycles_device=GPU`、`active_cards` 包含目标显卡、`missing_assets=[]`，并列出相机。两期主文件分别应有 12 和 15 个相对链接库。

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
