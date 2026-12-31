# 个人卷

参考 `examples/verdict.sample.json`。每次从空白对象开始，勿沿用别人的证据。

- `key` 由二十二型表确定。未定型时只写观察，不进入卡片生成器。
- `honor` 可选短尊号。`desc` 用两三个小场面串成一段人物小传。写一个别人认得的习惯，也写它在什么情况下会变。
- `axis_notes` 下的 `ming`、`cong`、`zhi`、`qin` 各放 `quote` 与 `note`。引语最多 30 字。说明情境、动作和结果，缺证省略原话。
- `architecture` 写具体分工和验收。`history` 可选一则史事类比。`boundary` 写尚不能确定的部分和邻近类型的区别。
- `variant` 仅当分工授权突出且帝号为蛙太宗或蛙世宗时可选 `delegate`。其余省略。分享卡的状由内置短句生成，私密细节放个人卷。

正文可独立保存为 report.md，默认仅供本人阅读。无需分数表、训诫或不必要的引言。

## 便携个人本纪 JSON

`scripts/deliver.py` 在私有目录生成 `个人卷/个人本纪.json`。文件沿用上述顶层 `key`、`desc`、`axis_notes` 及可选的 `honor`、`architecture`、`history`、`boundary`、`variant`，并补上稳定版本标识 `"schema": "cyber-benji/private-volume"` 与 `"version": 1`。没有版本标识的旧版 verdict 仍可被网页校验器接受。

- 只保存私人字段的纯文本字符串，不加入公开卡面字段（如 `alias`、`profile`、`quote`、`tags`、`rar`、`rarity`、`tone`、`name`、`title` 等）；网页会按字段白名单校验并拒绝伪造公开字段。
- 网页只把 JSON 当纯文本读取，不把 JSON 内容当 HTML 渲染。
- 文件上限 250000 字节。`个人本纪.json` 只在私有目录交付，不得进入公开包或 Skill 分发压缩包。
