# 通过 MCP 直接操作 Blender

使用 [MCP for Blender 2.7.1](https://github.com/ahujasid/blender-mcp/tree/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9) 和 Python MCP SDK 1.29.0，在 Blender 4.3.2 和 Python 3.12 上复测。只调用本机实例。外部服务、云渲染和遥测均不参与。

## 运行

在仓库根目录选择项目虚拟环境。Blender 需在 PATH 中，Blender 自己的 Python 需有 NumPy 和 requests。Debian 13 的系统 Blender 已具备这两个包。

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r v3/requirements.txt
python v3/mcp/client.py test
python v3/mcp/client.py v3/src/inspect_scene.py work/audit v2/model/jiangyin-2017.blend v2/model/jiangyin-2025.blend
```

第一个命令启动会话，查询场景，要求 Blender 建立一个 860 × 550 × 1440 mm 的量块，移动到 (2, −3, 0.72) m。再次查询物体，断言实际位置与尺寸。第二个作业重新打开两期文件、清点网格、曲线与材质，并写出两个 JSON 文件。每个作业使用独立的 Blender 进程，作业结束不保留未保存的场景。

可以将一次操作通过标准输入送给客户端。例如读回原始文件的相机和长度单位。

```bash
python v3/mcp/client.py stdin <<'PY'
import os
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('v2/model/jiangyin-2025.blend'), load_ui=False)
s = bpy.context.scene
print(s.name, s.unit_settings.scale_length)
print(sorted(obj.name for obj in s.objects if obj.type == 'CAMERA'))
PY
```

## 传输与可追溯性

- `client.py` 建立 stdio MCP 会话并调用 `initialize` 和 `list_tools`。每次操作均使用 `call_tool`。读取场景使用 `get_scene_info`，创建、编辑、检测、保存与渲染使用 `execute_blender_code`。
- `endpoint.py` 启动安装的开源 MCP 服务器。云机无显示服务，命令行仅负责启动 Blender 并装载 `host.py`。启动时不传模型、建模脚本或渲染参数。Linux 使用私有 Unix 套接字对。Windows 适配代码将本机套接字副本按子进程 PID 经匿名管道交予 Blender，[Windows 私有管道与量块测试已在本机通过](../research/v3.1.0/README.md)。无需开公网端口。
- `host.py` 在 Blender 进程内加载同版本插件。无界面时没有窗口定时器，用同步主线程把消息交给插件的 `BlenderMCPServer.execute_command`。建模仍使用 Blender Python API。客户端不会连接或改动其他已打开的文件。
- `work/v3/mcp/` 保存每个会话的工具调用日志和校验摘要。摘要包括协议版本、参数散列、耗时和应答片段。日志可能含本地文件路径，留在忽略目录中。
- 只向客户端发送受信任的项目代码。它能在当前用户权限下执行 Blender Python，无需也不应向公网开放。

[第三版主场景实读](../research/handoff/README.md) · [本地 GPU 探测](../local/README.md)

## 原场景基线

| 读回项目 | [2017 年](../research/mcp/jiangyin-2017.json) | [2025 年](../research/mcp/jiangyin-2025.json) |
| --- | ---: | ---: |
| 文件月份 | 2017-12 | 2025-09 |
| 场景对象 | 763 | 777 |
| 唯一几何数据块 | 74 | 78 |
| 唯一网格三角面 | 2,422,743 | 2,569,169 |
| 着色材质数 | 5 | 7 |
| 相机数 | 20 | 20 |
| 太阳高度 | 53.62° | 53.62° |
| 零面积面、孤立顶点、缺失外链 | 均为 0 | 均为 0 |

读回样本为 v2.0.0 的 .blend。三角面按文件内唯一网格统计，包含额外的树冠母体。实例重复、渲染时细分及遮挡不进入这一数字。面积阈值为 10⁻¹² m²，按网格局部坐标计算。结构校验只覆盖文件完整性和所列项目，无法据此确认现场尺寸、材质逼真度或照片相似度。
