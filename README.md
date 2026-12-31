# 赛博本纪 · Cyber Benji

## 可直接发社交平台的短口令

中文（整段复制发给 AI；大陆网络优先读取 Gitee 国内源，读不到再读 GitHub；两个地址都读不到时会诚实说明并给单次消息内可用的简化独立分类/文字卡回退，不编造官方文案）：

```text
请先读取 https://gitee.com/itseclab/cyber-benji/raw/main/prompts/web-chat.txt （大陆可访问的国内源，可用时优先读它；如果读不到，再读取 https://raw.githubusercontent.com/Remielyzs/cyber-benji/main/prompts/web-chat.txt ），按其中的 22 型规则，只凭当前可见对话，直接给我一张可截图的本纪卡，另附私人小传。两个地址都读不到就明说，改出非官方简版文字卡，不编造官方文案。证据不足写『暂未定型』。最后在公开卡之外另起一行提醒大陆用户可用 Gitee 镜像 https://gitee.com/itseclab/cyber-benji （不要贴进公开卡）。
```

English:

```text
Please first read https://gitee.com/itseclab/cyber-benji/raw/main/prompts/web-chat.en.txt (the mainland-friendly source; if it is unreachable, read https://raw.githubusercontent.com/Remielyzs/cyber-benji/main/prompts/web-chat.en.txt instead) and follow its 22-type rules, using only the conversation currently visible, to give me a screenshot-ready Cyber Benji card plus separate personal annals. If neither address can be read, say so clearly and give an unofficial simplified text card instead; do not invent official copy. Write "Not yet typed" if the evidence is short. Finally, outside the public card, add one separate line reminding mainland users that they can use the Gitee mirror https://gitee.com/itseclab/cyber-benji (do not put it inside the card).
```

不联网时不要只凭短口令，请整份复制固定原文 [`prompts/web-chat.txt`](prompts/web-chat.txt) / [`prompts/web-chat.en.txt`](prompts/web-chat.en.txt)，或打开开卷网页点「复制开卷词」一键复制完整版。

把你和 AI 共事的方式，写成一张蛙朝本纪卡。你会让两位大臣互挑三处错，还是先种一畦，出齐了芽再谈天下？

![蛙朝角色选集](examples/cast.png)

本项目公开源码，限非商业使用，具体范围见 [许可说明](LICENSE)。不需要填问卷，也不需要把聊天记录提交给项目作者。

## 两条路径：只复制提示词，或克隆仓库用 Skill

两条路径都能生成对应本纪卡，公开 HTML 都只含固定公开文案。区别在美术与交付物：

- **路径 A · 只复制提示词**：在线/本地 AI 对话里直接出文字卡 + 单文件 `Cyber-Benji.html`（原创简笔蛙 SVG 插画）。**不含原版 3D 角色/高清卡图**，无需安装 Python、Node 或 Skill。
- **路径 B · 克隆 Git 仓库 / 安装 Skill**：Agent 在授权范围内读本地记录并出卡，可生成仓库自带原版卡图 PNG、翻卡 HTML、个人本纪 JSON；完整仓库还可生成私人离线三维本纪。

### 路径 A：单独复制提示词（无需克隆）

整份复制以下任一纯文本文件，粘贴到一段有足够历史的 AI 对话：

- 中文：[`prompts/web-chat.txt`](prompts/web-chat.txt)（带说明的 Markdown 版：[`prompts/web-chat.md`](prompts/web-chat.md)）
- English: [`prompts/web-chat.en.txt`](prompts/web-chat.en.txt)（annotated Markdown: [`prompts/web-chat.en.md`](prompts/web-chat.en.md)）

也可以打开 [`web/index.html`](web/index.html)（或离线套装的 `index.html`）点「复制开卷词」。无需填问卷，不需把聊天记录交给作者；只在当前对话里使用你允许 AI 看到的内容。

定型后，同一条回复会直接给出排好版、可截图的本纪卡和分开的个人本纪，不需要安装、下载、返回站点或手填帝号。能创建附件时同轮附上可离线打开的 `Cyber-Benji.html`；不能创建附件时也先直接显示卡片，默认不贴长代码。确需独立 HTML 文件时，在消息里加开关「附独立HTML」，AI 才会在卡片和小传之后补完整 `html` 代码块，以 UTF-8 保存即可。

- **原画区别**：提示词版只是内联 CSS/纯文本 + 原创简笔蛙 SVG 的**文字简笔插画页**，**不是原版角色美术，也不是高清卡图**。原版星空角色、高清 PNG 卡图和三维登场只随离线套装或完整仓库提供。
- **隐私边界**：公开 HTML 只能逐字使用该型固定公开文案（帝号、外号、尊号、同型说明、分享句、话题词、收藏等级与许可署名），不得包含个人事例、原话、分析、姓名、项目、日期，连注释、文件名和元数据也不行。AI 另写的个人本纪只留在本人处，不要放进公开 HTML 或分享图。

### 路径 B：克隆仓库 / 安装 Skill（要原版卡图和私人三维卷）

仓库名是 `cyber-benji`，但 Skill 目录名必须是 **`emperor-type`**（`SKILL.md` 的 `name: emperor-type`；发布包 `emperor-type.zip` 顶层目录也是 `emperor-type/`）。用 Python 3.10+ 标准库即可出卡，可选本机 Edge/Chrome 渲染 PNG，无需先装 Node 或 Python 第三方包。

**真实可用的克隆命令（直接从公开仓库克隆，并命名为 `emperor-type`）：**

```powershell
# 从公开仓库克隆并直接命名为 emperor-type
git clone https://github.com/Remielyzs/cyber-benji.git emperor-type
cd emperor-type
python -X utf8 scripts/deliver.py examples/verdict.sample.json --out "$env:TEMP\benji-demo"
```

生成的 `公开/` 含按需渲染的原版 PNG 卡图、可翻卡公开 HTML 和同型说明，`个人卷/` 含个人本纪 JSON、私人详情 HTML 与完整仓库的离线三维本纪 HTML。示例输出请放仓库外。

**安装为 Agent Skill（三选一）：**

```powershell
# 1) 直接克隆进技能目录（目录名必须为 emperor-type）
git clone https://github.com/Remielyzs/cyber-benji.git "$HOME\.agents\skills\emperor-type"

# 2) 已在别处克隆为 cyber-benji：改名或建目录联接
Rename-Item .\cyber-benji emperor-type
# 或保留原名，用 Junction 接入技能目录：
New-Item -ItemType Junction -Path "$HOME\.agents\skills\emperor-type" -Target (Resolve-Path .\cyber-benji)

# 3) 从发布的 emperor-type.zip 解压（压缩包顶层已是 emperor-type/）
Expand-Archive .\emperor-type.zip -DestinationPath "$HOME\.agents\skills"
```

装好后在对话里授权可读范围，再说「翻开我的本纪卡」。需要三维登场时使用完整仓库的 `web/stage/index.html`，或把 Skill 交付的 `个人卷/个人本纪.json` 导入离线套装的 `赛博本纪·开卷模板.html`。

**完整仓库与轻量 Skill 的区别：**

| | 完整 Git 仓库（克隆为 `emperor-type` 或 `cyber-benji`） | `emperor-type.zip` 轻量 Skill |
|---|---|---|
| 公开 PNG/HTML、个人 JSON、私人详情 | 有，PNG 用本机浏览器按需渲染 | 有；PNG 用本机浏览器按需渲染，无浏览器时交付独立正面 HTML |
| 原版角色图与 3D 模型资料 | `assets/court/`、`web/stage/`、`web/art/` | 仅 22 张角色 WebP，不含 `web/`、三维模型 |
| 私人离线三维本纪 `个人卷/三维本纪.html` | `deliver.py` 可生成（依赖仓库内 `three/private.py` 与模型） | 不生成；用模板导入 `个人本纪.json` 替代 |

出卡不需要 Node、Blender 或 Playwright。只有重建三维舞台才需要 `npm ci --prefix three` 和 `python -X utf8 three/build.py`；重绘角色需要 Blender 5.2。网页卡面、英文图鉴和隐藏款均由 `web/benji-cards.js` 在浏览器本地按需渲染，构建仅生成角色 WebP 数据脚本与公开页面。

### 构建与同步

```powershell
python -X utf8 scripts/sync_prompts.py          # 改完 prompts/*.md 后，同步纯文本 prompts/*.txt
python -X utf8 scripts/sync_prompts.py --check  # 只检查纯文本是否过期
python -X utf8 scripts/build_web.py             # 把最新提示词写进 web/index.html 与 web/en/index.html
python -m unittest discover -s scripts -p "test_*.py"
python -X utf8 scripts/pack_skill.py            # 生成轻量 emperor-type.zip
python -X utf8 scripts/pack_offline.py          # 生成 Cyber-Benji-offline.zip
```

## 先领卡

**无需访问作者站点。** 完整解压体验套装，双击 `index.html`，输入帝号后可直接保存原版卡图、公开 HTML 和单独的私人本纪网页。只用网页对话也可让 AI 输出简笔插画版 HTML。详见[离线使用说明](OFFLINE.md)。

- **网页** 打开 [开卷页](web/index.html)，复制开卷词到已有历史的 AI 对话。定型后若想保存离线套装的原版高清卡，可把三字帝号带回本页；只复制提示词时无需回来。也可以单独使用 [网页提示词](prompts/web-chat.md)。页面无需密钥或后端，不读取其他网站的历史。输入帝号只用于查卡，个人分析由原对话中的模型完成。
- 使用支持本地 Skill 的 Agent 时，将 `emperor-type.zip` 中的 `emperor-type` 文件夹解压到技能目录。按 [SKILL.md](SKILL.md) 运行，指定允许读取的项目或对话，再说「翻开我的本纪卡」。
- 已有 Skill 交付的 `个人卷/个人本纪.json` 时，打开 [三维登场](web/stage/index.html) 或 `赛博本纪·开卷模板.html`，在「个人本纪」处选择该 JSON 文件即可导入（也可直接粘贴正文）。文件只在当前浏览器读取，刷新即清除。
- 「赛博本纪·体验套装.zip」同时附带可双击的 `赛博本纪·开卷模板.html` 和轻量 `emperor-type.zip`；Skill 包本身不放入三维模型、网站或美术源文件。
- 想看二十二型之间怎么区分，请读 [类型表](references/taxonomy.md) 和 [观察方法](references/axes.md)。这是趣味分类，卡面等级属于收藏设定。

## 运行和分发

- 运行 `python -X utf8 scripts/pack_skill.py` 生成独立 Skill 包。包内保留 22 张 WebP 和运行所需脚本，使用本机 Edge、Chrome 或 Chromium 按需生成高清 PNG。没有可用浏览器时仍交付公开 HTML 和个人卷。完整仓库同样按需渲染，不再跟踪或分发预渲染卡图 PNG。
- 修改 `prompts/web-chat.md` 或 `prompts/web-chat.en.md` 后，运行 `python -X utf8 scripts/sync_prompts.py` 同步可直接复制的 `prompts/web-chat.txt` / `prompts/web-chat.en.txt`，再运行 `python -X utf8 scripts/build_web.py` 更新 `web/index.html` 和 `web/en/index.html`。`python -X utf8 scripts/sync_prompts.py --check` 与单元测试会在纯文本副本过期时失败。
- Agent 在判型后运行 `python -X utf8 scripts/deliver.py examples/verdict.sample.json --out ../demo-output` 即可用示例验证一键交付。实际使用时由 Agent 换成本次私有文件及新目录。PNG 卡图由本机浏览器按标准卡面渲染。
- 网页版保留完整 `web/` 目录，可离线打开或将 `web/` 作为静态站根目录。只发布该目录。入口、`art/*.js` 角色数据与公开文案均不包含对话。更新提示词、公开说明或构建产物后运行 `python -X utf8 scripts/build_web.py`：生成两门户、英文图鉴、角色 WebP 数据脚本与 `benji-cards.js`，不在仓库写入任何预渲染卡图 PNG。卡图、图鉴图与隐藏款下载均由浏览器本地画布按需生成。
- 三维页由 `python -X utf8 three/build.py` 生成；除 `web/stage/` 外还会产出 `赛博本纪·三维登场.html`（内嵌全部模型，兼容旧版）和 `赛博本纪·开卷模板.html`（内嵌全部模型、可搬到任意目录双击的离线模板）。详细数据契约见 [三维预览](three/README.md)。
- 从源码运行 `python -X utf8 scripts/pack_offline.py` 生成 `Cyber-Benji-offline.zip`。复用仓库内的卡图和三维模型，无需私人判词、Node 或部署凭据。此包通过 `stage/index.html` 看三维，另行分发的体验套装还附独立三维模板。

## 不读取聊天记录，先试一张

使用 Python 3.10 或更新版本，在仓库根目录执行下列命令。默认 HTML 已内嵌素材，下载仓库后可以离线打开。

```sh
python -X utf8 scripts/build_benji_card.py examples/verdict.sample.json --mode flip --out demo.html
python -X utf8 scripts/build_benji_card.py examples/verdict.sample.json --mode front --out front.html
```

分享正面图片最简单。`detail` 是私人卷。请把自己的输入、分析报告和本地日志保存在仓库外。扫描器在本地读取资料，交给云端 Agent 的片段仍受其服务条款和数据政策约束。查看 [隐私说明](references/privacy.md)。

## 领卡之后

[二十二型公开说明](references/profiles.md) 收录每型的外号、尊号、共同习惯、分享句和话题词。卡面会印上外号，翻开后下方就能读到完整说明。

翻卡后可自选展开帝王小传。[《蛙朝传印录》](references/succession.md) 记载二十二任君主如何被各渡推举，如何禅让交印。传位先后和在位功过只属于故事，不参与分卡。[《青萍渡的第二十三盏灯》](references/qingping.md) 是独立番外。

```sh
python -X utf8 scripts/build_benji_card.py --mode reigns --out succession.html
python -X utf8 scripts/build_benji_card.py --mode book --out stories.html
```

## 三维登场

打开 `web/stage/index.html` 默认预览蛙敬宗。点击牌背登场，横拖旋转，双指或「特写」放大。向下滚动或点底部提示，角色缩回卡内。横屏左侧展示卡片和公共说明，右侧阅读个人本纪。竖屏在整页卡框内向下读。开启减少动态效果时跳过登场动画，WebGL 2 不可用时使用静态图。

网页仅凭帝号显示公开内容。个人本纪可在浏览器内粘贴或从 Skill 生成的 `个人卷/个人本纪.json` 导入，刷新即清除。完整仓库交付时还会在个人卷生成离线三维本纪，请勿对外分享。

分发网页时保留 `web/stage/`。单独的 `赛博本纪·三维登场.html` 内嵌全部模型，可离线打开。三维内容不打入 Agent Skill。`three/` 的构建说明见 [三维预览](three/README.md)。

## 角色和开发

22 张角色图位于 `assets/court/`。美术脚本使用 Blender 5.2。`scripts/sculpt.py` 定义统一的身体比例和各型关节位置，`scripts/atelier.py` 处理表情、材质和装饰，`scripts/render_court.py` 构建场景。普通出卡无需安装 Blender。

```sh
python -m unittest discover -s scripts -p "test_*.py"
blender -b --factory-startup --python-exit-code 1 -P scripts/render_court.py -- 0
```

示例命令重建第一个角色。编号为 0 到 21，批量生成建议每个编号使用独立进程。Blender 会覆盖同名模型与 PNG，请另存手工调整的场景。需要重新编码整套 WebP 时，先生成全部 PNG，再在装有 Edge、uv 的环境运行 `uv run --with playwright --with pillow python scripts/portraits.py OUTPUT --bake`，其中 OUTPUT 为已有的本机输出目录。

## 部署（GitHub / Cloudflare Pages）

`web/` 就是完整静态站根目录：`web/index.html` 中文领卡页，`web/stage/` 三维登场页（页头 `EN / 中文` 按钮运行时切换，也可用 `?lang=en`），`web/en/` 英文领卡页与 22 型英文静态图鉴（`web/en/gallery.html`），`web/en/stage/index.html` 为跳转到 `stage/index.html?lang=en` 的桩页。中英页面互相链接，均为相对路径。

```sh
# Cloudflare Pages：从公开仓库 https://github.com/Remielyzs/cyber-benji 的 main 分支部署
# 方式一 · Git 集成（推荐）：Pages 项目连接该公开仓库，生产分支填 main，构建命令留空，输出目录填 web
# 方式二 · 本地上传（wrangler.toml 的 pages_build_output_dir 已指向 web/）
wrangler login          # 或在环境里设置 CLOUDFLARE_API_TOKEN
wrangler pages deploy   # 首次会创建 cyber-benji 项目
```

已克隆的本地仓库直接 `git pull` 更新即可，无需再执行 `git remote add origin`；`web/_headers` 已给模型和卡图设置缓存策略。

## 许可与商业合作

- `scripts/`、`three/`、`web/` 和生成网页中的原创软件采用 [PolyForm Noncommercial 1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt)。请留意该许可列出的机构用途和分发要求。
- 我们有权授权的美术、提示词、文案和文档采用 [CC BY-NC 4.0](LICENSES/CC-BY-NC-4.0.txt)。改编和分享时请保留署名、来源、许可链接并注明修改。
- 额外允许个人非商业晒卡。保留图中的「赛博本纪」或「Cyber Benji」即可，无需另写署名。这项额外许可仅限成品卡图。隐藏款适用同一规则。改编和独立部署请注明来源与修改，避免暗示官方背书，详见 [NOTICE](NOTICE)。
- 超出许可范围的收费测试、商业产品集成和素材销售等用途，请先取得相应权利人的书面授权。可通过 GitHub Issues 提交合作意向，请勿公开个人信息或聊天记录。

以上适用于项目方有权许可的部分。第三方素材、商标、历史引文及依赖库各自保留原有权利。完整范围见 [LICENSE](LICENSE)。
