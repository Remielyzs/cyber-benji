# 赛博本纪 · 离线使用

完整解压后用 Edge、Chrome 或 Firefox 打开 `index.html`。英文入口是 `en/index.html`。源码目录下这两个入口在 `web/` 内。不要在压缩包预览窗口里运行，也不要只移动入口文件。卡图、英文图鉴图与隐藏款 PNG 都在浏览器本地按需渲染，压缩包不再包含预渲染大图；请保留同目录的 `benji-cards.js` 与 `art/` 文件夹。

1. 复制开卷词，发给有你授权历史的 AI。可以用网页对话或本地模型。使用云端对话仍需联网，领卡、看小传和导出不需要联网。没有可用历史时，AI 可能暂不定型。
2. 在本机输入帝号。中文可用「蛙敬宗」试用，英文请保留声调，以区分 Jìngzōng 和 Jǐngzōng。保存高清卡，如浏览器直接打开图片，请右键或长按保存。
3. 点「保存公开网页」下载内嵌原版角色、说明和小传的单个 HTML，可以单独移动和离线打开。需要私人版时，展开「生成私人本纪网页」，仅粘贴 AI 写好的个人本纪，另存。私人文件是明文，请勿分享。输入内容不会发送到作者站点。
4. 想看三维角色可点「看 3D 登场」，在舞台里粘贴文字或选择本地 JSON。导出的静态 HTML 不含三维模型。支持本地 Agent 的用户可选装 `emperor-type.zip`。本地网页无需安装 Agent、Python 或服务器。

只有提示词时，使用 `prompts/web-chat.md` 或 `prompts/web-chat.en.md` 中的正文。AI 可直接交付简笔插画 HTML，不能生成附件时将完整代码保存成 UTF-8 的 `.html`。不要执行来历不明的脚本或向聊天窗口发送隐私文件。原版美术需要本套装。

许可详见 `license.html`。如需自行构建，请在完整源码目录用 Python 3.10+ 运行 `python -X utf8 scripts/pack_offline.py`。只打包列明的公开文件，无需私人数据。

# Cyber Benji offline

Extract the entire archive. Open `en/index.html` in a browser, or `web/en/index.html` in a source checkout. Copy the prompt to a conversation with sufficient history, then enter the accented emperor name locally. Cloud chat still needs a connection. A local model can work offline. No server or account on the author's site is needed.

Card, gallery and secret-card PNGs are rendered locally by canvas on demand; keep `benji-cards.js` and the `art/` folder beside the pages. Save the image or choose **Save public HTML** for a portable page with the original portrait and story. To keep personal notes, choose **Create a private HTML page** and paste just the annals. The private file is unencrypted. Do not share it. The separate 3D stage can open a local JSON file. The exported pages are static. The Agent Skill is optional.

The prompts in `prompts/` can also request a simpler illustrated HTML file from the chat alone. If attachments are unavailable, save the complete HTML as UTF-8. Only the kit includes the original portraits. See `license.html` for terms and credits.
