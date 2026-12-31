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

    def test_original_artwork_difference_is_explicit(self):
        for text, markers in [
            (self.zh, ['扁平简笔插画', '不是原版 3D 角色或高清卡图', '与原版角色美术不同',
                       '原版角色和高清卡图需在离线套装或完整仓库领取']),
            (self.en, ['flat simplified illustration', 'not the original 3D character or HD card artwork',
                       'separate from the original artwork and HD card images',
                       'available only in the offline kit or the full repository']),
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
