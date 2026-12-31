"""Sync plain-text standalone prompts from the Markdown prompt documents.

The Markdown files are the source of truth: each keeps exactly one ```text
block. The matching .txt files hold that block alone, so the whole file can be
copied in one go. Use --check to fail when a plain-text copy is stale.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAIRS = (
    ('prompts/web-chat.md', 'prompts/web-chat.txt'),
    ('prompts/web-chat.en.md', 'prompts/web-chat.en.txt'),
)


def extract_prompt(path):
    source = Path(path).read_text(encoding='utf8')
    if source.count('```text') != 1 or source.count('```') != 2:
        raise ValueError(f'{path} must contain exactly one ```text fenced block')
    body = source.split('```text', 1)[1].split('```', 1)[0].strip()
    if not body:
        raise ValueError(f'{path} has an empty prompt block')
    return body + '\n'


def sync(check=False):
    stale = []
    for source_name, plain_name in PAIRS:
        source = ROOT / source_name
        plain = ROOT / plain_name
        expected = extract_prompt(source)
        current = plain.read_text(encoding='utf8') if plain.is_file() else None
        if check:
            if current != expected:
                stale.append(plain_name)
            continue
        plain.write_text(expected, encoding='utf8')
        print(f'{plain_name} <- {source_name} ({len(expected.encode("utf8"))} bytes)')
    if stale:
        raise SystemExit('stale plain-text prompt(s): ' + ', '.join(stale) + '; run python -X utf8 scripts/sync_prompts.py')
    return stale


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check', action='store_true', help='verify plain-text copies without writing')
    args = ap.parse_args()
    try:
        sync(args.check)
    except ValueError as exc:
        sys.exit(str(exc))
