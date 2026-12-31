#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""史官案牍：扫描本地 AI 会话日志，抽取「断事 / 纳谏 / 驭臣 / 勤逸」四轴信号。

读取来源（自动探测）：
  pi      ~/.pi/agent/sessions/*/*.jsonl
  claude  ~/.claude/projects/*/*.jsonl
  也支持：
    --file <单个 jsonl / 目录>
    --chatgpt <conversations.json>        ChatGPT 数据导出
    --text   <纯文本对话记录>              通用：按 "用户:" / "AI:" 之类的角色行播放
    --stdin                               从标准输入读纯文本对话

输出：一份 JSON（机器读）+ 一份 Markdown 摘要（LLM 读，含原话证据）。

用法示例：
  python -X utf8 scan_sessions.py --source pi --project 项目名 --out out.json
  python -X utf8 scan_sessions.py --source all --since 2026-11-01 --out out.json --md out.md
  python -X utf8 scan_sessions.py --file "conversation.txt" --format text --md out.md

设计原则：全部是启发式计数，只作为「案牍统计」，不是庭断；每项都带原话样本，最终定性由主审（模型）看样本后裁量。
注意：脚本只统计可观察的对话行为，不推断「谁对谁错」；AI 口头认错只记录，不作为用户正确的证据，
简单「继续」/正常委托也不计为懒政（懒政只看明确的甩手原话）。
"""
import argparse
import collections
import glob
import json
import os
import re
import sys
import time
from datetime import datetime, timezone

HOME = os.path.expanduser("~")

# ---------------------------------------------------------------- 信号表

RE_USER_CORRECTION = re.compile(
    r"(不对|错了|搞错|弄错|写错|看错|读错|理解错|说错|记错|不是这样|并不是|你那|你搞|你不是|"
    r"哪里[来是]的|凭空|幻觉|瞎编|编造|重(新)?(来|做|查|算|写|生成)|再(检查|看看|核对|算)|"
    r"漏了|漏掉|缺了|没(有)?(考虑|注意|看到|核对)|其实|纠正|更正|改一下|回滚|撤销|"
    r"不(是|该).{0,12}而是|你确定|确定吗|哪来的|依据是|出处)")
RE_AI_ADMIT = re.compile(
    r"(你说得对|你说得没错|你说的是对|确实(是我|如你|是)|抱歉|对不起|我错了|是我错|我看错|我搞错|"
    r"我的疏忽|我疏忽了|是我误解|我误解|误解了|你说得对|我修正|更正一下|收回|重新确认|"
    r"你指出得对|谢谢指出|我读错|我漏|我弄错|我搞混|sorry|you're right|my mistake|good catch)", re.I)
RE_AI_PUSHBACK = re.compile(
    r"(不建议|风险|但是需要|但需要|但这样|不过|需要注意|注意：|更好的(做法|办法|方案)|我建议|"
    r"建议(你|改|用|先|不要)|可能会.{0,12}(失败|出错|报错|有问题|偏差)|谨慎|替代方案|两个(方案|办法|选择)|"
    r"权衡|代价是|会(带来|导致|造成)|不宜|不大可行|不可行|其实不行|反例)")
RE_USER_ADOPT = re.compile(
    r"^[\s【\(（]*(好|可以|行|行吧|那就|按你说|照办|采纳|用这个|就这么|同意|听你的|对|OK|ok|嗯嗯|okay|行，|好，|"
    r"有道理|明白了|原来如此|收到)")
RE_USER_INSIST = re.compile(
    r"(不用(管|了|说|再|在乎|理)|别管|不需要|我就要|必须|坚持|还是按|不管|按我说的|我要的|别问|"
    r"不用解释|别(再)?啰嗦|我决定|我自己(来|弄|写)|就按我)")
RE_USER_VERIFY_VERB = re.compile(
    r"(检查|验证|跑一下|跑一遍|试一下|测试|复验|核对|复核|确认|看(看|下).{0,6}(结果|日志|输出|文件)|读一下|对一下|"
    r"重新算|复算|再跑)")
RE_USER_SPEC = re.compile(
    r"(要求|验收|输出格式|不要|必须|禁止|规范|约束|标准|只(输出|报)|先.{0,10}再|必须给|需要包含|别忘了|"
    r"留(下|存)|记录|证据|引(用|述)原话)")
RE_USER_CONTEXT_POINTER = re.compile(
    r"(文件|路径|[A-Za-z]:[\\/]|/[\w.-]+/|\.(py|md|json|txt|csv|ts|js|tsx|yaml|yml|toml)|第\s*\d+\s*行|行\s*\d+|"
    r"上次|之前|上面|前面|那段|这个表|那张图|日志|报错|错误信息|输出里|结果里)")
RE_USER_FOLLOWUP = re.compile(
    r"^[\s]*(继续|接着|然后呢?|还有呢?|再来|下一个|go on|continue|还有|然后|好，?继续|谢谢|辛苦了)")
# 只有明确把判断权交出去的「甩手原话」才算懒政线索；
# 简单继续（继续/然后/再来）和正常委托（帮我/你去/交给你）不算。
RE_USER_LAZY = re.compile(
    r"(你看着(?:办|决定|定)|随你(?:便)?|随便你|你(?:自己)?决定就好|你定(?:就)?(?:行|吧)|"
    r"无所谓|不关心|不在乎|懒得(?:管|看|想|弄)|不用(?:给|让)我看|别(?:给|让)我看|我不看|任你)")
# pi / paseo 子代理会话里，user 消息往往是调度模板而不是人写的。命中以下模式就不算「上朝」。
RE_DISPATCH = re.compile(
    r"^(Read the task file|执行任务|你是.{0,12}子代理|You are a subagent|## 任务|任务目标：)"
    r"|(paseo-system|source-agent-id=|kind=\"agent-message\")"
    r"|^Agent\s+[0-9a-f]{8}-[0-9a-f]{4}"
    r"|<agent-response>|Server:\s*srv_"
    r"|^cd\s+[A-Za-z]:[\\/]"
    r"|^(?:Base directory for this skill|\[Image: original)"
    r"|读并执行\s+\S+\.md|完整执行。", re.M)

# 工具 / 系统注入（harness 塞进 user 角色的内容）。整块剥掉后再看是否还剩真人文字。
_INJ_TAGS = (
    "system-reminder|command-name|command-message|command-args|local-command-stdout|"
    "local-command-caveat|environment_context|user_instructions|project_instructions|"
    "available_skills|paseo_system_prompt|paseo-message"
)
RE_INJECTION_BLOCK = re.compile(
    r"<(?:%s)\b[^>]*>.*?</(?:%s)>" % (_INJ_TAGS, _INJ_TAGS), re.I | re.S)
RE_INJECTION_OPEN = re.compile(r"<(?:%s)\b[^>]*>.*\Z" % _INJ_TAGS, re.I | re.S)
RE_INJECTION_TAG = re.compile(r"</?(?:%s)\b[^>]*>" % _INJ_TAGS, re.I)
RE_INJECTION_LINE = re.compile(
    r"^\s*(?:"
    r"Caveat: The messages below were generated"
    r"|\[Request interrupted by user"
    r"|\[Tool[:\s]"
    r"|Tool\s+(?:result|output|call)\b"
    r"|工具(?:结果|输出|调用)\s*[:：]"
    r"|This session is being continued from a previous conversation"
    r"|#\s*AGENTS\.md instructions for"
    r"|" + _INJ_TAGS +
    r")\s*[:：>]?", re.I | re.M)
RE_TOOL_RESULT_MARKER = re.compile(
    r"^\s*(?:\[?Tool\s+(?:result|output|call)|工具(?:结果|输出|调用)\s*[:：]|\[tool_result)", re.I | re.M)


def _strip_injections(txt):
    """剥掉 harness 注入块/行，只留下这一段里真人写的部分。"""
    if not txt:
        return ""
    t = RE_INJECTION_BLOCK.sub("", txt)
    t = RE_INJECTION_OPEN.sub("", t)
    t = RE_INJECTION_TAG.sub("", t)
    out = []
    for line in t.splitlines():
        if RE_INJECTION_LINE.match(line):
            continue
        out.append(line)
    return "\n".join(out).strip()
RE_USER_DIRECTIVE_DELEGATE = re.compile(
    r"(帮我|你去|给我|替我|让你|随便|你看着|全权|交给你|你来|搞定|处理掉|弄一下|自己(决定|看着办)|无需(问我|确认)|"
    r"不用问我|直接(做|改|提交)|一口气)")
RE_USER_HEDGE = re.compile(r"(可能|大概|也许|应该|好像|不确定|记不清|不太确定|好像是|大概是)")
RE_ASSISTANT_QUESTION = re.compile(r"[？?]\s*$")

DELEGATE_TOOLS = ("paseo_run", "paseo_send", "paseo_committee", "paseo_advisor", "paseo_handoff",
                  "subagent", "task", "delegate", "agent_spawn", "Agent", "Task")
VERIFY_TOOLS = ("read", "bash", "powershell", "grep", "rg", "web_search", "WebFetch", "WebSearch")
WRITE_TOOLS = ("write", "edit", "bash", "powershell")

SECONDS_PER_TURN_NUDGE = 0

# ---------------------------------------------------------------- 规范化


def _text_of(content):
    """把 content（字符串或 block 列表）抽成纯文本。"""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, dict):
        content = [content]
    out = []
    if isinstance(content, list):
        for b in content:
            if isinstance(b, str):
                out.append(b)
            elif isinstance(b, dict):
                t = b.get("type")
                if t in ("text", "input_text", "output_text"):
                    out.append(b.get("text", ""))
                elif t == "thinking":
                    pass
    return "\n".join(x for x in out if x)


def norm_pi(path):
    """pi jsonl → [(role, text, tools, ts)]"""
    msgs = []
    meta = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                t = d.get("type")
                if t == "session":
                    meta["cwd"] = d.get("cwd")
                    meta["id"] = d.get("id")
                    meta["ts"] = d.get("timestamp")
                elif t == "model_change":
                    meta.setdefault("models", []).append(d.get("modelId"))
                elif t == "message":
                    m = d.get("message") or {}
                    role = m.get("role")
                    ct = m.get("content")
                    if role == "user":
                        txt = _strip_injections(_text_of(ct))
                        if not txt.strip():
                            continue  # 纯 tool_result / 系统注入，不算真人发言
                        msgs.append(["user", txt, [], d.get("timestamp")])
                    elif role == "assistant":
                        tools = []
                        if isinstance(ct, list):
                            for b in ct:
                                if isinstance(b, dict) and b.get("type") == "toolCall":
                                    tools.append(b.get("name"))
                        msgs.append(["assistant", _text_of(ct), tools, d.get("timestamp")])
                    # toolResult 不计入「对话轮」
                    elif role in ("toolResult", "tool"):
                        msgs.append(["toolResult", _text_of(ct), [], d.get("timestamp")])
    except Exception as e:
        return [], {"error": str(e)}
    return msgs, meta


def norm_claude(path):
    msgs = []
    meta = {}
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                t = d.get("type")
                if t in ("user", "assistant"):
                    if d.get("isSidechain"):
                        continue  # 子代理侧链，不算「上朝」
                    if d.get("isMeta"):
                        continue  # harness 注入的 caveat / 系统提示
                    m = d.get("message") or {}
                    if meta.get("cwd") is None and d.get("cwd"):
                        meta["cwd"] = d.get("cwd")
                    if meta.get("ts") is None and d.get("timestamp"):
                        meta["ts"] = d.get("timestamp")
                    ct = m.get("content")
                    if t == "user":
                        if d.get("toolUseResult") is not None:
                            continue  # 纯工具结果条目（无真人文字）
                        txt = _strip_injections(_text_of(ct))
                        if not txt.strip():
                            continue
                        msgs.append(["user", txt, [], d.get("timestamp")])
                    else:
                        tools = []
                        if isinstance(ct, list):
                            for b in ct:
                                if isinstance(b, dict) and b.get("type") == "tool_use":
                                    tools.append(b.get("name"))
                        msgs.append(["assistant", _text_of(ct), tools, d.get("timestamp")])
    except Exception as e:
        return [], {"error": str(e)}
    return msgs, meta


def norm_chatgpt(obj):
    """ChatGPT data export: conversations.json → 单条会话。"""
    msgs = []
    mapping = obj.get("mapping") or {}
    nodes = list(mapping.values())
    nodes = [n for n in nodes if n.get("message")]
    nodes.sort(key=lambda n: (n.get("message") or {}).get("create_time") or 0)
    for n in nodes:
        m = n.get("message") or {}
        if (m.get("metadata") or {}).get("is_visually_hidden_from_conversation"):
            continue
        role = (m.get("author") or {}).get("role")
        ct = m.get("content") or {}
        txt = _text_of(ct) or (ct.get("parts") if isinstance(ct.get("parts"), str) else "")
        if isinstance(ct, dict) and not txt:
            parts = ct.get("parts")
            if isinstance(parts, list):
                txt = "\n".join(p if isinstance(p, str) else "" for p in parts)
        if role == "user":
            txt = _strip_injections(txt)
            if not txt.strip():
                continue
            msgs.append(["user", txt, [], m.get("create_time")])
        elif role == "assistant":
            msgs.append(["assistant", txt, [], m.get("create_time")])
    return msgs, {"cwd": obj.get("title") or "chatgpt"}


RE_ROLE_LINE = re.compile(r"^\s*(?:\[|\()?(用户|我|User|user|Human|你|提问|Prompt)\s*[:：\]\)]\s*(.*)$")
RE_AI_LINE = re.compile(r"^\s*(?:\[|\()?(助手|AI|Assistant|assistant|ChatGPT|Claude|回复|答)\s*[:：\]\)]\s*(.*)$")
RE_SYSTEM_LINE = re.compile(r"^\s*(?:\[|\()?(系统|System|SYSTEM|system)\s*[:：\]\)]\s*(.*)$")
RE_TOOL_LINE = re.compile(
    r"^\s*(?:\[|\()?(工具|工具输出|工具结果|Tool|tool|Tool result|Tool output)\s*[:：\]\)]\s*(.*)$")


def norm_text(raw):
    """纯文本对话：按角色行切。工具/系统行不计入 user/assistant。"""
    msgs = []
    cur_role = None
    buf = []

    def flush():
        if cur_role in ("user", "assistant"):
            txt = "\n".join(buf).strip()
            if cur_role == "user":
                txt = _strip_injections(txt)
            if txt:
                msgs.append([cur_role, txt, [], None])

    for line in raw.splitlines():
        m = RE_ROLE_LINE.match(line)
        if m:
            flush()
            cur_role, buf = "user", [m.group(2)]
            continue
        m = RE_AI_LINE.match(line)
        if m:
            flush()
            cur_role, buf = "assistant", [m.group(2)]
            continue
        m = RE_SYSTEM_LINE.match(line)
        if m:
            flush()
            cur_role, buf = "system", [m.group(2)]
            continue
        m = RE_TOOL_LINE.match(line)
        if m:
            flush()
            cur_role, buf = "tool", [m.group(2)]
            continue
        buf.append(line)
    flush()
    return msgs, {"cwd": "pasted", "id": "pasted"}


# ---------------------------------------------------------------- 分析


def pct(a, b):
    return round(100.0 * a / b, 1) if b else None


def avg(xs):
    return round(sum(xs) / len(xs), 1) if xs else 0


RE_AGENT_TEXT = re.compile(
    r"(阶段回报|启动回报|交付完成|已交付|已按[^，。]{0,10}修复|已复跑|未动\s*Git|未改稿|未提交|未跟踪"
    r"|(?:只|仅)(?:新增|改|写|动|新建|重构)[^\n]{0,14}[/\\A-Za-z_.]"
    r"|读并执行|完整执行|继续同一.{0,24}任务|^身份[：:]|^任务[：:]|^交付[：:]"
    r"|^Schedule\s+\"|回包|ARCHIVE_VERIFIED|已写\s*audit|审计通过|独立审核完成|全量独立审核)", re.M)
RE_MACHINE_WORDS = re.compile(
    r"(audit|READY\.json|\.csv|\.json|SHA2|sha256|HPC|worker|receipt|自证|HEAD\s[0-9a-f]{6,}|[A-Za-z]:[\\/])")


def _is_human(txt):
    """判断这条 user 消息是不是真人写的（而不是工具输出/系统注入/agent 派单回报）。"""
    t = _strip_injections(txt or "").strip()
    if not t:
        return False
    if len(t) > 20000:         # 极长粘贴（系统提示/整份文件）兜底
        return False
    if RE_DISPATCH.search(t[:400]) or RE_AGENT_TEXT.search(t[:800]):
        return False
    if RE_TOOL_RESULT_MARKER.search(t[:300]):
        return False
    return True


def analyze(msgs, meta, max_quotes=40):
    """从规范化消息里抽四轴信号。"""
    raw_users = [m[1] for m in msgs if m[0] == "user"]
    n_user_filtered = sum(1 for t in raw_users if not _is_human(t))
    msgs = [m for m in msgs if not (m[0] == "user" and not _is_human(m[1]))]
    users = [(i, m[1]) for i, m in enumerate(msgs) if m[0] == "user" and _is_human(m[1])]
    assts = [(i, m) for i, m in enumerate(msgs) if m[0] == "assistant"]
    tool_calls = collections.Counter()
    for _, m in assts:
        for t in m[2]:
            tool_calls[t] += 1
    n_user = len(users)
    n_asst = len(assts)
    n_tool = sum(tool_calls.values())

    # ---- 断事
    corr_hits = []
    evidence_pointer = 0
    spec_hits = 0
    verify_verb = 0
    for i, txt in users:
        if RE_USER_CORRECTION.search(txt):
            corr_hits.append((i, txt))
        if RE_USER_CONTEXT_POINTER.search(txt):
            evidence_pointer += 1
        if RE_USER_SPEC.search(txt):
            spec_hits += 1
        if RE_USER_VERIFY_VERB.search(txt):
            verify_verb += 1

    # 被纠正后 AI 口头认错（只记录，不证明用户正确，也不参与打分）
    admits = 0
    admit_quotes = []
    counted = set()
    corr_indices = [i for i, _ in corr_hits]
    for i in corr_indices:
        for j in range(i, min(i + 8, len(msgs))):
            if msgs[j][0] == "assistant" and RE_AI_ADMIT.search(msgs[j][1] or ""):
                if j not in counted:
                    counted.add(j)
                    admits += 1
                    admit_quotes.append((i, msgs[j][1][:180]))
                break
    # 另一类：AI 主动认错（用户指认不一定用关键词）
    ai_admit_total = sum(1 for _, m in assts if RE_AI_ADMIT.search(m[1] or ""))

    # ---- 纳谏
    pushback = 0
    adopt = 0
    insist = 0
    adopt_quotes = []
    insist_quotes = []
    for idx, m in assts:
        if not RE_AI_PUSHBACK.search(m[1] or ""):
            continue
        pushback += 1
        # 找下一条 user
        nxt = None
        for j in range(idx + 1, len(msgs)):
            if msgs[j][0] == "user":
                nxt = msgs[j][1]
                break
        if nxt is None:
            continue
        s = nxt.strip()
        if len(s) <= 2:
            continue
        if RE_USER_INSIST.search(s):
            insist += 1
            insist_quotes.append((idx, s[:160]))
        elif RE_USER_ADOPT.search(s):
            adopt += 1
            adopt_quotes.append((idx, s[:160]))

    # ---- 驭臣
    delegate = sum(v for k, v in tool_calls.items() if k in DELEGATE_TOOLS or "paseo" in (k or "").lower())
    delegate_sessions = sum(1 for _, m in assts if any("paseo" in (t or "").lower() or t in DELEGATE_TOOLS for t in m[2]))
    verify_tools = sum(v for k, v in tool_calls.items() if k in VERIFY_TOOLS)
    write_tools = sum(v for k, v in tool_calls.items() if k in WRITE_TOOLS)
    dir_delegate = sum(1 for _, t in users if RE_USER_DIRECTIVE_DELEGATE.search(t))
    hedge = sum(1 for _, t in users if RE_USER_HEDGE.search(t))
    followup = sum(1 for _, t in users if RE_USER_FOLLOWUP.search(t))
    lazy = sum(1 for _, t in users if RE_USER_LAZY.search(t))

    # 用户消息长度分布
    lens = [len(t) for _, t in users]
    user_chars = sum(lens)
    # 时序
    stamps = []
    for m in msgs:
        if m[3]:
            t = parse_ts(m[3]) if isinstance(m[3], (int, float)) is False else float(m[3])
            if t:
                stamps.append(t)
    dur_hours = 0.0
    if len(stamps) >= 2:
        dur_hours = round((max(stamps) - min(stamps)) / 3600.0, 2)

    # ---- 综合分（0-100）
    # 明（断事）：纠错抓到率 + 自证比例（给了文件/原文/上下文）
    catch_rate = pct(admits, len(corr_hits)) if corr_hits else None
    evidence_rate = pct(evidence_pointer, n_user) if n_user else None
    miss_rate = pct(ai_admit_total, n_asst) if n_asst else None  # AI 主动认错越多，说明用户越容易抓到错

    f = {
        "n_messages": len(msgs),
        "n_user": n_user,
        "n_assistant": n_asst,
        "n_tool_calls": n_tool,
        "user_chars": user_chars,
        "user_msg_len_avg": avg(lens),
        "user_msg_len_median": sorted(lens)[len(lens) // 2] if lens else 0,
        "duration_hours": dur_hours,
        # 断事
        "user_corrections": len(corr_hits),
        "correction_rate": pct(len(corr_hits), n_user),
        "corrections_that_ai_admitted": admits,
        "correction_catch_rate": catch_rate,
        "ai_admissions_total": ai_admit_total,
        "ai_admission_rate": miss_rate,
        "user_evidence_pointer_rate": evidence_rate,
        "user_spec_rate": pct(spec_hits, n_user),
        "user_verify_verb_rate": pct(verify_verb, n_user),
        "user_hedge_rate": pct(hedge, n_user),
        "user_evidence_pointers": evidence_pointer,
        "user_spec_hits": spec_hits,
        "user_verify_verbs": verify_verb,
        "user_hedges": hedge,
        "user_followups": followup,
        "user_directive_delegates": dir_delegate,
        "n_user_filtered": n_user_filtered,
        # 纳谏
        "ai_pushbacks": pushback,
        "user_adopts": adopt,
        "user_insists": insist,
        "adopt_rate": pct(adopt, adopt + insist),
        # 驭臣
        "delegate_tool_calls": delegate,
        "delegate_tool_calls_per_100msg": round(100.0 * delegate / max(1, n_tool), 1),
        "user_directive_delegate_rate": pct(dir_delegate, n_user),
        "lazy_directives": lazy,
        "lazy_directive_rate": pct(lazy, n_user),
        "verify_tool_calls": verify_tools,
        "write_tool_calls": write_tools,
        "followup_rate": pct(followup, n_user),
        "tool_hist": dict(tool_calls.most_common(20)),
        # 原始引用
        "quotes_corrections": [q[:240] for _, q in corr_hits[:max_quotes]],
        "quotes_admissions": [q[:200] for _, q in admit_quotes[:max_quotes]],
        "quotes_adopts": adopt_quotes[:max_quotes],
        "quotes_insists": insist_quotes[:max_quotes],
        "quotes_user_samples": [t[:220].replace("\n", " ") for _, t in users[:max_quotes]],
    }
    return f


def verdict(f):
    """四轴 0-100 打分 + 主类型（启发式草案，模型可覆写）。"""
    def clamp(x):
        return max(0, min(100, round(x)))

    def p(x, d=0):
        return d if x is None else x

    def shrink(score, n, prior=50, k=3):
        """样本太少时向中性值收：n=0 完全归 prior。"""
        w = min(1.0, n / float(k))
        return prior + (score - prior) * w

    # 明：只看可观察行为——给原料（evidence）、验收要求（spec）、验证动作（verify）、
    # 提出异议（correction）。不拿 AI 的口头认错（catch_rate / ai_admission_rate）
    # 推断用户是否正确：认错可能只是顺从。相关字段保留输出，但不参与打分。
    ev = p(f.get("user_evidence_pointer_rate"))
    sp = p(f.get("user_spec_rate"))
    vv = p(f.get("user_verify_verb_rate"))
    cr = p(f.get("correction_rate"))
    ming = 30 + 0.18 * ev + 0.14 * sp + 0.14 * vv + 0.10 * cr
    n_ming = (f.get("user_corrections", 0) + f.get("user_evidence_pointers", 0)
              + f.get("user_verify_verbs", 0) + f.get("user_spec_hits", 0))
    if n_ming == 0 and (ev or sp or vv):
        n_ming = 1
    ming = shrink(ming, n_ming, prior=50, k=4)

    # 从：采纳率
    ar = f["adopt_rate"]
    n_ar = f["user_adopts"] + f["user_insists"]
    if ar is None or n_ar == 0:
        cong = 50
    else:
        cong = shrink(20 + 0.75 * ar, n_ar, prior=50, k=3)

    # 制：派工架构（委托比例）+ 验证
    dl = p(f["delegate_tool_calls_per_100msg"])
    ver = f["verify_tool_calls"]
    zhi = 30 + min(35, dl * 3.0) + min(25, (ver / max(1, f["n_user"])) * 12)
    zhi = shrink(zhi, f["user_corrections"] + (1 if dl > 0 else 0), prior=50, k=2)

    # 勤：投入与验收意愿。短句“继续”/正常委托本身不加不减（中性），
    # 只有明确甩手原话（你看着办/随便你/无所谓…）才扣分。
    med = p(f.get("user_msg_len_median"))
    av = p(f.get("user_msg_len_avg"))
    follow = p(f.get("followup_rate"))
    lazy_rate = p(f.get("lazy_directive_rate"))
    qin = (45 + min(15, med / 8.0) + min(10, av / 20.0) + 0.10 * sp + 0.05 * vv
           + 0.05 * follow - 0.35 * lazy_rate)
    qin = shrink(qin, f.get("n_user", 0), prior=50, k=6)

    return {"ming": clamp(ming), "cong": clamp(cong), "zhi": clamp(zhi), "qin": clamp(qin)}


def suggest_type(v, f):
    """旧版兼容接口，仅供脚本调用。正式分析不使用数值猜测帝号。"""
    ming, cong, zhi, qin = v["ming"], v["cong"], v["zhi"], v["qin"]
    med = f.get("user_msg_len_median") or 0
    follow = f.get("followup_rate") or 0
    dl = f.get("delegate_tool_calls") or 0
    # ① 蛙荒宗（qin 低只可能来自明确甩手原话；继续/委托不下沉到这里）
    if f.get('lazy_directives', 0) >= 2 and qin <= 30:
        return "huangdi", "需核对后续是否确实反复放弃验收"
    # ② 蛙献宗
    if cong >= 60 and ming <= 40:
        return "xiandi", "从高而明低（少有证据/验收动作，多为顺从）"
    # ③ 蛙厉宗 / ④ 蛙炀宗（需证据，启发式只能给候选）
    if ming < 50 and cong <= 45:
        if f.get("user_insists", 0) >= 1:
            return "lidi", "明低从低 + 有坚持己见原话"
        return "yangdi", "明低从低（待主审看是否好大喜功/焦躁不改）"
    # ⑤ 蛙幽宗
    if ming < 45 and cong < 45 and (med <= 20 or follow < 10):
        return "youdi", "消息短、不追问、少给上下文"
    # ⑥ 蛙太祖
    if zhi >= 70 and qin >= 50 and dl >= 3:
        return "xiangtaizu", "制高勤高 + 有委托/造规矩痕迹（需主审确认写过规则）"
    # ⑧ 昭太宗（只描述行为，不判定用户是否‘抓准’）
    if ming >= 55 and cong >= 55:
        return "zhaotaizong", "给证据/验收 + 采纳过异议，纳谏在线"
    # ⑨ 蛙敬宗
    if zhi >= 65 and ming >= 50:
        return "gongjingzong", "制度证据：分工/复核/留痕"
    # ⑩ 蛙文宗
    if qin <= 50 and ming >= 50:
        return "wendi", "勤低而明高：少而精"
    # ⑪ 蛙思宗
    if qin >= 70 and ming < 65:
        return "wensizong", "勤高而明不高：返工型"
    # ⑫ 蛙仁宗
    if cong >= 65 and ming <= 55:
        return "huirenzong", "听劝证据：采纳率高但主见薄"
    # ⑬ 蛙武宗
    if ming >= 55 and cong <= 45:
        return "wuzong", "有主见：明高、纳谏低"
    # ⑭ 蛙世宗
    if zhi >= 60 and qin <= 50 and ming >= 45:
        return "shizong", "制高勤低：遥控/规则型"
    # ⑮ 蛙徽宗
    if ming < 50 and qin >= 40:
        return "huizong", "明低而重文风/美感"
    # ⑯ 蛙宣宗
    if ming >= 45 and cong >= 45 and zhi >= 40:
        return "xuanzong", "务实按流程"
    # 兜底
    if ming >= 50 and cong >= 50:
        return "zhaotaizong", "兜底"
    if ming >= 50:
        return "wuzong", "兜底"
    if cong >= 50:
        return "huirenzong", "兜底"
    return "youdi", "证据不足，暂拟"



def fmt_pct(x):
    return "—" if x is None else f"{x}%"


def to_markdown(f, meta, label=""):
    v = verdict(f)
    lines = []
    lines.append(f"# 史官案牍{(' · ' + label) if label else ''}")
    lines.append("")
    lines.append(f"- 目录：`{meta.get('cwd')}`")
    lines.append(f"- 消息 {f['n_messages']} 条（用户 {f['n_user']} / AI {f['n_assistant']} / 工具调用 {f['n_tool_calls']}）")
    lines.append(f"- 用户总字数 {f['user_chars']}，中位 {f['user_msg_len_median']} 字，时长 {f['duration_hours']} 小时")
    lines.append('- 仅作检索线索。还需核对前后文、反例与独立结果，缺证时不定型。')
    lines.append("")
    lines.append("## 四轴草案（启发式，待裁）")
    lines.append("")
    lines.append("| 轴 | 分 | 依据 |")
    lines.append("|---|---|---|")
    lines.append(f"| 断事（明） | {v['ming']} | 用户提出异议 {f['user_corrections']} 次；AI 口头认错 "
                 f"{f['corrections_that_ai_admitted']} 次（{fmt_pct(f['correction_catch_rate'])}，仅记录，不据此判定用户正确）；"
                 f"带文件/原文指针 {fmt_pct(f['user_evidence_pointer_rate'])}；带验收要求 {fmt_pct(f['user_spec_rate'])} |")
    lines.append(f"| 纳谏（从） | {v['cong']} | AI 提出异议 {f['ai_pushbacks']} 次；用户采纳 {f['user_adopts']} / 坚持 {f['user_insists']}"
                 f"（采纳率 {fmt_pct(f['adopt_rate'])}） |")
    lines.append(f"| 驭臣（制） | {v['zhi']} | 委托工具调用 {f['delegate_tool_calls']} 次；验证类工具 {f['verify_tool_calls']} 次；"
                 f"用户明示“交给你/帮我” {fmt_pct(f['user_directive_delegate_rate'])}（正常委托不视为懒政） |")
    lines.append(f"| 勤逸（勤） | {v['qin']} | 追问/继续率 {fmt_pct(f['followup_rate'])}；用户消息中位长度 {f['user_msg_len_median']}；"
                 f"明确甩手原话 {fmt_pct(f.get('lazy_directive_rate'))}；含糊用语 {fmt_pct(f['user_hedge_rate'])} |")
    lines.append("")
    lines.append("## 原话证据（给主审看）")
    lines.append("")
    if f["quotes_corrections"]:
        lines.append("### 用户提出异议/纠错（不判定是否真的错）")
        for q in f["quotes_corrections"][:8]:
            lines.append(f"- 「{q}」")
    if f["quotes_admissions"]:
        lines.append("### AI 口头认错（仅记录，不证明用户正确）")
        for q in f["quotes_admissions"][:6]:
            lines.append(f"- 「{q}」")
    if f["quotes_adopts"]:
        lines.append("### 用户采纳 AI 异议")
        for _, q in f["quotes_adopts"][:6]:
            lines.append(f"- 「{q}」")
    if f["quotes_user_samples"]:
        lines.append("### 用户原话采样（前 12 条）")
        for q in f["quotes_user_samples"][:12]:
            lines.append(f"- 「{q}」")
    if f["quotes_insists"]:
        lines.append("### 用户坚持己见")
        for _, q in f["quotes_insists"][:6]:
            lines.append(f"- 「{q}」")
    lines.append("")
    lines.append("## 工具分布")
    for k, v in list(f["tool_hist"].items())[:12]:
        lines.append(f"- {k}: {v}")
    return "\n".join(lines)


# ---------------------------------------------------------------- 入口


def find_pi():
    root = os.path.join(HOME, ".pi", "agent", "sessions")
    return sorted(glob.glob(os.path.join(root, "*", "*.jsonl")))


def find_claude():
    root = os.path.join(HOME, ".claude", "projects")
    return sorted(glob.glob(os.path.join(root, "*", "*.jsonl")))


def parse_ts(s):
    if not s:
        return None
    if isinstance(s, (int, float)):
        return float(s)
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


def collect_file(path, fmt=None):
    if fmt == "pi" or (fmt is None and path.endswith(".jsonl")):
        msgs, meta = norm_pi(path)
        if not msgs or not any(m[0] == "user" for m in msgs):
            msgs, meta2 = norm_claude(path)
            meta2["format"] = "claude"
            return msgs, meta2
        meta["format"] = "pi"
        return msgs, meta
    if fmt == "claude":
        return norm_claude(path)
    if fmt == "chatgpt":
        objs = json.load(open(path, encoding="utf-8"))
        if isinstance(objs, dict):
            objs = [objs]
        out = []
        for o in objs:
            m, mt = norm_chatgpt(o)
            out.append((m, mt))
        return out
    raw = open(path, encoding="utf-8", errors="replace").read()
    m, mt = norm_text(raw)
    mt["format"] = "text"
    return m, mt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="auto", choices=["auto", "pi", "claude", "all", "file"])
    ap.add_argument("--file", default=None, help="单个文件或目录；配 --format")
    ap.add_argument("--format", default=None, choices=["pi", "claude", "chatgpt", "text", None])
    ap.add_argument("--project", default=None, help="按 cwd / 目录名子串过滤")
    ap.add_argument("--since", default=None, help="只取此日期之后的会话（YYYY-MM-DD）")
    ap.add_argument("--limit", type=int, default=200, help="最多扫描多少个会话文件")
    ap.add_argument("--out", default=None, help="写 JSON 摘要")
    ap.add_argument("--md", default=None, help="写 Markdown 案牍（不含--out 时也可）")
    ap.add_argument("--merge", action="store_true", help="把多个会话合并成一个「朝代」统计")
    args = ap.parse_args()

    files = []
    if args.file:
        if os.path.isdir(args.file):
            files = sorted(glob.glob(os.path.join(args.file, "**", "*.*"), recursive=True))
            files = [f for f in files if f.endswith((".jsonl", ".json", ".txt", ".md"))]
        else:
            files = [args.file]
        fmt = args.format
    else:
        srcs = []
        if args.source in ("auto", "pi", "all"):
            srcs += find_pi()
        if args.source in ("auto", "claude", "all"):
            srcs += find_claude()
        srcs.sort(key=lambda p: os.path.getmtime(p), reverse=True)
        if args.since:
            cut = parse_ts(args.since + "T00:00:00Z")
            srcs = [p for p in srcs if os.path.getmtime(p) >= cut]
        if args.project:
            srcs = [p for p in srcs if args.project in p]
        files = srcs[: args.limit]
        fmt = None

    if not files:
        print("没有找到会话文件。", file=sys.stderr)
        sys.exit(2)

    results = []
    merged_msgs = []
    merged_meta = {"cwd": "merged", "id": "merged"}
    for p in files:
        if args.format == "chatgpt" or p.endswith("conversations.json"):
            try:
                for m, mt in collect_file(p, "chatgpt"):
                    if not any(x[0] == "user" for x in m):
                        continue
                    results.append({"file": p, "meta": mt, "features": analyze(m, mt)})
                    merged_msgs += m
            except Exception as e:
                print("skip", p, e, file=sys.stderr)
            continue
        try:
            msgs, meta = collect_file(p, fmt)
        except Exception as e:
            continue
        if not any(x[0] == "user" for x in msgs):
            continue
        meta["format"] = meta.get("format", fmt or "auto")
        if args.project and args.project not in (meta.get("cwd") or "") and args.project not in p:
            continue
        results.append({"file": p, "meta": meta, "features": analyze(msgs, meta)})
        if args.merge:
            merged_msgs += msgs

    if not results:
        print("扫到了文件，但没有可用的用户消息。", file=sys.stderr)
        sys.exit(2)

    summary = {"generated_at": datetime.now(timezone.utc).isoformat(),
               "n_sessions": len(results),
               "sessions": results}
    if args.merge:
        mm = analyze(merged_msgs, merged_meta)
        mm["sessions"] = len(results)
        summary["merged"] = mm
        if args.md:
            open(args.md, "w", encoding="utf-8").write(to_markdown(mm, merged_meta, f"合并 {len(results)} 场"))
    else:
        # 取最大一场作为主样本，另附汇总
        main_s = max(results, key=lambda r: r["features"]["n_messages"])
        summary["main"] = {"file": main_s["file"], **main_s["meta"]}
        if args.md:
            open(args.md, "w", encoding="utf-8").write(
                to_markdown(main_s["features"], main_s["meta"], os.path.basename(main_s["file"])))

    if args.out:
        json.dump(summary, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # 控制台摘要
    print(f"扫到 {len(results)} 场会话")
    for r in results[:8]:
        f = r["features"]
        print(f"  {f['n_messages']:6d} msg | {f['n_user']:4d} ask | 异议 {f['user_corrections']:3d} | "
              f"采纳 {f['user_adopts']:3d} / 坚持 {f['user_insists']:3d} | {os.path.basename(r['file'])[:44]}")
    if args.merge and summary.get("merged"):
        print("\n== 合并 ==")
        print(to_markdown(summary["merged"], merged_meta, f"合并 {len(results)} 场")[:2400])


if __name__ == "__main__":
    main()
