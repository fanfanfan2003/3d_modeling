# 江阴人民路 · 三维年代对照

打开 [index.html](index.html)，点击“选择 GLB 文件”，在相邻的 `model` 目录同时选择 `jiangyin-2017.glb` 和 `jiangyin-2025.glb`。浏览器只在本机读取文件。若通过 HTTP 打开，页面会按需加载 `../model/` 下相应的模型。页面无需 CDN 或网络地图。

使用上方按钮切换年代，当前相机位置、观察目标和缩放随之保留。左键拖动环绕，右键拖动平移，滚轮缩放。点击画面后可按空格切换年代。下方菜单及左右箭头切换 13 个预设视角，复位恢复当前预设。

建议使用开启硬件加速的桌面 WebGL 2 浏览器。两份模型合计约 141 MB，首次切换时需等待读取和显卡上传。软件渲染可能较慢。浏览器采用 GLB 自带的顶点色、半球环境光与平行光，和 Blender 的材质、树冠及光照有差异。地铁站口的预设在两期对应同一地点。

## 开发说明

[main.js](main.js) 的读取器仅支持本项目导出的内嵌 GLB 数据布局。相机坐标沿用 [studio.py](../src/studio.py)，转换为 Three.js 的 Y 向上坐标。鸟瞰采用透视投影。打包后的 [viewer.js](viewer.js) 含 Three.js 0.180.0 和 OrbitControls，见 [MIT 许可](THREE-LICENSE.txt)。底图数据 © OpenStreetMap contributors，ODbL 1.0。

重新打包时在仓库根目录执行以下命令。仅构建需要 Node.js 与 npm。

```sh
npm install --prefix work/v2/viewer three@0.180.0 esbuild@0.25.11
NODE_PATH="$PWD/work/v2/viewer/node_modules" work/v2/viewer/node_modules/.bin/esbuild v2/viewer/main.js --bundle --minify --outfile=v2/viewer/viewer.js
cp work/v2/viewer/node_modules/three/LICENSE v2/viewer/THREE-LICENSE.txt
```
