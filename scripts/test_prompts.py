#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Offline contract checks for the standalone web prompts.

We do not call an external model here. These tests verify that each prompt
alone carries everything a chat model needs to emit a public HTML card with the
exact fixed copy, the simplified-artwork disclosure and the privacy boundary.
"""
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))

import build_web  # noqa: E402
import build_benji_card as card  # noqa: E402
from sync_prompts import PAIRS, extract_prompt  # noqa: E402


class TestPromptContract(unittest.TestCase):
    def setUp(self):
        self.zh = extract_prompt(ROOT / 'prompts/web-chat.md')
        self.en = extract_prompt(ROOT / 'prompts/web-chat.en.md')

    def test_one_text_block_and_plain_copies_stay_in_sync(self):
        self.assertEqual(self.zh.strip(), build_web.prompt_text('prompts/web-chat.md'))
        self.assertEqual(self.en.strip(), build_web.prompt_text('prompts/web-chat.en.md'))
        for source, plain in PAIRS:
            self.assertEqual((ROOT / plain).read_text(encoding='utf8'), extract_prompt(ROOT / source))
            self.assertNotIn('```', (ROOT / plain).read_text(encoding='utf8'))
            self.assertTrue((ROOT / plain).read_text(encoding='utf8').startswith(('请翻开', 'Please open')))

    def test_zh_prompt_has_exact_fixed_public_copy_for_all_22_types(self):
        rows = {cells[0]: cells for line in self.zh.splitlines() if line.startswith('|蛙')
                for cells in [line.strip('|').split('|')]}
        self.assertEqual(list(rows), list(card.LORE))
        for name, profile in card.PROFILES.items():
            self.assertEqual(rows[name], [name, *profile], name)

    def test_en_prompt_has_exact_fixed_public_copy_for_all_22_types(self):
        by_en = {card.EN_NAME[name]: name for name in card.EN_NAME}
        rows = {cells[0]: cells for line in self.en.splitlines()
                for cells in [[c.strip() for c in line.strip('|').split('|')]]
                if line.startswith('|') and cells[0] in by_en}
        self.assertEqual(len(rows), 22)
        for en_name, name in by_en.items():
            self.assertEqual(rows[en_name], [en_name, *card.PROFILES_EN[name]], name)

    def test_html_public_copy_and_privacy_requirements(self):
        for text, markers in [
            (self.zh, ['Cyber-Benji.html', 'UTF-8', '内联 CSS', '简笔蛙 SVG', '无脚本', '外链',
                       '表单', '追踪', '网络请求', '必须逐字取自上表对应行', '赛博本纪',
                       '帝号', '收藏等级', '固定外号', '尊号', '同型说明', '分享句', '话题词',
                       'CC BY-NC 4.0', 'https://creativecommons.org/licenses/by-nc/4.0/',
                       '网页改编', '不写个人事例', '原话', '分析', '可识别信息',
                       '注释、文件名和元数据', '私人本纪单独保存']),
            (self.en, ['Cyber-Benji.html', 'UTF-8', 'inline CSS', 'inline SVG', 'No scripts',
                       'external resources', 'forms', 'tracking', 'network requests',
                       'must be taken verbatim', 'Cyber Benji', 'emperor name', 'rarity',
                       'alias', 'honorific', 'public profile', 'share line', 'tags',
                       'CC BY-NC 4.0', 'https://creativecommons.org/licenses/by-nc/4.0/',
                       'web adaptation', 'Never include private analysis', 'quotation',
                       'identifying detail', 'metadata, comments or filenames',
                       'keep the personal annals separate and private']),
        ]:
            for marker in markers:
                self.assertIn(marker, text)

    def test_single_reply_card_first_and_optional_html_switch(self):
        zh_markers = [
            '在这一条回复里完成全部交付', '不需要安装、下载、返回站点、补充回答或手填帝号',
            '不假装能访问其他会话、整个账号或全量记录', '不输出取卡码、卡面或 HTML',
            '先给完整公开卡，再单列「个人本纪」', '能创建附件时，同轮再把自包含公开 HTML 作为附件交付',
            '不能创建附件时，也必须先在正文直接显示排好版、可直接截图的完整公开卡',
            '不要强迫我复制代码', '不要让冗长代码淹没卡片', '默认不贴 HTML 源码',
            '附独立HTML', '没加这个开关不要输出代码块', '不谎称已生成附件',
            '能制图时', '不能制图或当前无法生成图片时不要假装画了图',
            '不假装能画原版角色或高清卡图', '只供本人阅读', '不得放进公开卡、公开 HTML 或任何分享文件',
        ]
        en_markers = [
            'complete the whole delivery in this single reply',
            'do not need to install anything, download anything, return to a site, answer follow-up questions or fill in the emperor name myself',
            'do not pretend you can reach other sessions, my whole account or all records',
            'stop without issuing a card code, card face or HTML',
            'first the complete public card, then a separate "Personal Annals" section',
            'If you can create attachments, also attach the self-contained public HTML',
            'cannot create attachments, you must still display a clean, complete, screenshot-ready public card directly',
            'do not force me to copy code', 'do not let a long code block bury the card',
            'do not paste HTML source by default', 'attach standalone HTML',
            'Without that switch, output no code block', 'never claim an unavailable attachment exists',
            'image generation is unavailable, do not pretend you drew one',
            'never pretend you can draw the original character or HD card images',
            'Private content is for me alone',
            'must never go into the public card, public HTML or any shared file',
        ]
        for marker in zh_markers:
            self.assertIn(marker, self.zh)
        for marker in en_markers:
            self.assertIn(marker, self.en)
        self.assertLess(self.zh.index('先给完整公开卡'), self.zh.index('附独立HTML'))
        self.assertLess(self.en.index('first the complete public card'),
                        self.en.index('attach standalone HTML'))

    def test_gitee_mirror_reminder_stays_out_of_card(self):
        for text, markers in [
            (self.zh, ['https://gitee.com/itseclab/cyber-benji', '在公开卡和「个人本纪」之外',
                       '另起一行', '大陆用户一句简短提醒', '不要贴进公开卡、个人本纪或任何分享文件']),
            (self.en, ['https://gitee.com/itseclab/cyber-benji',
                       'Outside the public card and the Personal Annals section',
                       'one short separate line', 'mainland users', 'Keep this line out of the card']),
        ]:
            for marker in markers:
                self.assertIn(marker, text)

    def test_readme_short_commands_and_existing_raw_targets(self):
        cases = [
            ('README.md', '请先读取 https://gitee.com/itseclab/cyber-benji/raw/main/prompts/web-chat.txt',
             ['不编造官方文案', '非官方', '一键复制完整版', '证据不足写『暂未定型』']),
            ('README.en.md', 'Please first read https://gitee.com/itseclab/cyber-benji/raw/main/prompts/web-chat.en.txt',
             ['do not invent official copy', 'unofficial', 'one-click copy of the complete version',
              'Not yet typed']),
        ]
        for readme, marker, phrases in cases:
            text = (ROOT / readme).read_text(encoding='utf8')
            self.assertIn(marker, text)
            blocks = re.findall(r'```text\n(.*?)\n```', text, re.S)
            self.assertGreaterEqual(len(blocks), 2)
            for block in blocks:
                self.assertEqual(len(re.findall(r'https://gitee\.com/itseclab/cyber-benji/raw/main/', block)), 1)
                self.assertEqual(len(re.findall(r'https://raw\.githubusercontent\.com/', block)), 1)
                self.assertLess(block.index('https://gitee.com/itseclab/cyber-benji/raw/main/'),
                                block.index('https://raw.githubusercontent.com/'))
                if '请' in block:
                    self.assertIn('如果读不到', block)
                    self.assertIn('两个地址都读不到', block)
                    self.assertIn('最后在公开卡之外另起一行提醒大陆用户可用 Gitee 镜像 https://gitee.com/itseclab/cyber-benji', block)
                    self.assertIn('不要贴进公开卡', block)
                else:
                    self.assertIn('if it is unreachable', block)
                    self.assertIn('If neither address can be read', block)
                    self.assertIn('Finally, outside the public card, add one separate line reminding mainland users that they can use the Gitee mirror https://gitee.com/itseclab/cyber-benji', block)
                    self.assertIn('do not put it inside the card', block)
                self.assertNotIn('一键复制', block)
                self.assertNotIn('one-click', block)
                self.assertNotIn('拍板、纳谏、授权、检验', block)
                self.assertNotIn('decision-making, dissent', block)
            for phrase in phrases:
                self.assertIn(phrase, text)
        for readme in ('README.md', 'README.en.md'):
            text = (ROOT / readme).read_text(encoding='utf8')
            github_urls = re.findall(r'https://raw\.githubusercontent\.com/Remielyzs/cyber-benji/main/([^\s)]+)', text)
            gitee_urls = re.findall(r'https://gitee\.com/itseclab/cyber-benji/raw/main/([^\s)]+)', text)
            self.assertTrue(github_urls)
            self.assertEqual(sorted(gitee_urls), sorted(github_urls))
            for rel in github_urls + gitee_urls:
                self.assertTrue((ROOT / rel).is_file(), rel)

    def test_portal_gitee_links_embedded_prompt_and_narrow_layout(self):
        gitee = 'https://gitee.com/itseclab/cyber-benji'
        pages = [
            ('scripts/portal.html', '我用的是 Agent', '不要贴进公开卡', False,
             'Gitee 镜像 ↗', 'Gitee 镜像查看安装说明 ↗'),
            ('scripts/portal.en.html', 'I use an agent', 'Keep this line out of the card', True,
             'Gitee mirror ↗', 'Gitee mirror for mainland users ↗'),
            ('web/index.html', '我用的是 Agent', '不要贴进公开卡', False,
             'Gitee 镜像 ↗', 'Gitee 镜像查看安装说明 ↗'),
            ('web/en/index.html', 'I use an agent', 'Keep this line out of the card', True,
             'Gitee mirror ↗', 'Gitee mirror for mainland users ↗'),
        ]
        for rel, agent_summary, prompt_marker, is_en, header_label, agent_label in pages:
            text = (ROOT / rel).read_text(encoding='utf8')
            header = text.split('<header>', 1)[1].split('</header>', 1)[0]
            self.assertIn(f'class="gitee" href="{gitee}"', header, rel)
            agent = text.split(f'<summary>{agent_summary}</summary>', 1)[1].split('</details>', 1)[0]
            self.assertIn(gitee, agent, rel)
            labels = re.findall(r'<a[^>]*href="https://gitee\.com/itseclab/cyber-benji"[^>]*>([^<]*)</a>', text)
            self.assertIn(header_label, labels, rel)
            self.assertIn(agent_label, labels, rel)
            for label in labels:
                self.assertNotIn('{{', label, rel)
                self.assertNotIn('PERSON_', label, rel)
                self.assertNotIn('SECRET_', label, rel)
            self.assertNotIn('{{PERSON_', text, rel)
            self.assertIn('header a{', text)
            self.assertIn('white-space:nowrap', text)
            self.assertIn('justify-content:space-between;flex-wrap:wrap', text)
            self.assertIn('.install-link{display:flex;flex-wrap:wrap', text)
            self.assertIn('@media(max-width:760px)', text)
            self.assertIn('@media(max-width:560px){header .tagline{display:none}}', text)
            if rel.startswith('web/'):
                self.assertIn(prompt_marker, text, rel)
                expected = self.en if is_en else self.zh
                self.assertIn(gitee, expected)

    def test_original_artwork_difference_is_explicit(self):
        for text, markers in [
            (self.zh, ['扁平简笔插画', '不是原版 3D 角色或高清卡图', '与原版角色美术不同',
                       '原版角色和高清卡图只在离线套装或完整仓库提供',
                       '不假装能画原版角色或高清卡图']),
            (self.en, ['flat simplified illustration', 'not the original 3D character or HD card artwork',
                       'separate from the original artwork and HD card images',
                       'available only in the offline kit or the full repository',
                       'never pretend you can draw the original character or HD card images']),
        ]:
            for marker in markers:
                self.assertIn(marker, text)

    def test_prompt_alone_can_assemble_public_html_fixture(self):
        """No model call: assemble the public HTML strictly from prompt data."""
        sample_name = '蛙敬宗'
        sample_row = next(line.strip('|').split('|') for line in self.zh.splitlines()
                          if line.startswith('|' + sample_name + '|'))
        name, alias, honor, body, share, tags = sample_row
        html = (
            '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>赛博本纪</title>'
            f'<style>body{{background:#090817;color:#fff0cf}}</style>'
            f'<main><h1>赛博本纪 · {name}</h1><p>{alias}</p><p>{honor}</p>'
            f'<p>{body}</p><blockquote>{share}</blockquote>'
            '<p>' + ' '.join('#' + tag for tag in tags.split()) + '</p>'
            '<svg viewBox="0 0 100 100" aria-label="原创简笔蛙"><circle cx="50" cy="55" r="30"/></svg>'
            '<footer>赛博本纪 / Cyber Benji contributors · CC BY-NC 4.0 · 网页改编 · '
            'https://creativecommons.org/licenses/by-nc/4.0/</footer></main></html>'
        )
        for value in (name, alias, honor, body, share, *tags.split()):
            self.assertIn(value, html)
        self.assertNotRegex(html, r'(?i)<script|<link|<iframe|<form|https?://(?!creativecommons\.org)')
        self.assertIn('原创简笔蛙', html)
        self.assertNotIn('把总数拆开', html)  # sample private verdict text is not in public copy


if __name__ == '__main__':
    unittest.main()
