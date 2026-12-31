# 蛙朝三维预览

在仓库根目录运行。分发用的 `web/stage` 自带 Three.js 和解码器，页面按角色加载一个模型。模型脚本只封装压缩的 GLB 数据，支持无服务器的本地文件预览。

```powershell
npm ci --prefix three
python -X utf8 three/build.py
uv run --with playwright python -X utf8 three/smoke.py
```

`build.py` 一次生成三类页面，并在每个页面里写入相同的公开数据契约：

- `window.court[key]`：二十二型各一行八字段，顺序与旧版一致（帝号、外号、收藏等级、主色、尊号、同型说明、分享句、话题词）。
- `window.stills[key]`：二十二张立像的 `data:image/webp;base64,...`，供静态回退与本地画布使用，避免 `file://` 图片污染画布。
- `window.annals`：按 `scripts/annals.py` 的传印次序排列的全部二十二篇小传，`{key:{name,title,body,order}}`，`order` 为任次说明。
- 独立的 `<script id="benji-i18n">` 里嵌入 `window.courtEn`、`window.annalsEn`、`window.ui`（取自 `references/ui.json`）。中文数据仍只在 `benji-data` 里，`three/private.py` 只需要摘除 `benji-data`。语言由 `?lang=en|zh`、`<html lang>` 或页头 `#lang` 按钮运行时切换。
- `web/en/stage/index.html` 是 179 字节的跳转桩，指向 `../../stage/index.html?lang=en`。

输出与用途：

- `web/stage/index.html`：网页部署，模型从同目录 `models/<key>.js` 加载；立像同时写入 `models/<key>.webp` 供旧版页面和私人卷复用。
- 仓库上一级的 `赛博本纪·三维登场.html`：离线单文件，内嵌全部 22 个模型，兼容旧版文件名与全局变量。
- 仓库上一级的 `赛博本纪·开卷模板.html`：可双击的离线模板，同样内嵌全部 22 个模型与立像。搬到任意目录单独打开、浏览器支持 WebGL 时即可播放完整三维，不依赖旁边的 `models/`。

`build.py` 重建网页舞台、离线单文件和离线模板。同一份数据只嵌入一次，模板与单文件共用同一段内联查看器脚本。验收脚本使用本机 Edge。需要重新导出时，模型作者可将以下两个参数替换为原始 .blend 文件夹和空的临时目录。导出操作只在内存中合并曲线与网格，不保存修改到源文件。

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P three/export.py -- 原始模型目录 临时GLB目录
python -X utf8 three/build.py 临时GLB目录
```

`adjust.py` 在导出时调整冕、笔、书、舟、结五个角色的附件并检查连接和相交关系。只改导出副本。浏览器用简化的标准材质保留基础色、金属感、粗糙度和发光，替代高成本透射与清漆通道。星盘静止后停止连续绘制，滚动以合成层变换为主。

`python -X utf8 three/private.py 路径/verdict.json 仓库外目录/三维本纪.html` 可生成单角色离线私人卷。私人卷只含当前角色的 `window.court`、`window.stills` 和 `window.embeddedModels`，但 `window.annals` 仍保留按传印次序的完整二十二篇；不要把该文件放入公开站点、演示包或分享目录。

角色沿用静态姿势。实时材质使用原有基础色、金属度、粗糙度及可导出的清漆属性。程序化微纹理未烘焙。舞台使用实时环境光与轮廓光，表面扫光由片元着色器绘制，星盘与光带分为前后两层。WebGL 画面与 Blender 渲染的静态卡面会有光泽差异。
