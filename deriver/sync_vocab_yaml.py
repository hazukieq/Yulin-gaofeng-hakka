#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
单真源词表生成脚本：
以 `data/论文内的词典.txt` 为唯一真源，生成 Rime 词典 `data/gaofeng_hakka_vocab.dict.yaml`。
"""

from pathlib import Path

BASE = Path('/home/hazukie/Documents/texs/高峰客家话研究论文')
SRC = BASE / 'data' / '论文内的词典.txt'
OUT = BASE / 'data' / 'gaofeng_hakka_vocab.dict.yaml'


def main() -> None:
    header = [
        '# Rime dictionary',
        '# encoding: utf-8',
        '# 由 deriver/sync_vocab_yaml.py 从 data/论文内的词典.txt 单真源自动生成，请勿手改',
        '---',
        'name: gaofeng_hakka_vocab',
        'version: "1.0"',
        'sort: by_weight',
        '...',
        '',
    ]
    seen = set()
    rows = []
    for line in SRC.read_text(encoding='utf-8').splitlines():
        if line.startswith('#') or not line.strip():
            continue
        parts = line.split('\t')
        if len(parts) < 2:
            continue
        word = parts[0].strip()
        py = parts[1].strip()
        if not word or not py or (word, py) in seen:
            continue
        seen.add((word, py))
        rows.append(f'{word}\t{py}\t100')

    OUT.write_text('\n'.join(header + rows) + '\n', encoding='utf-8')
    print(f'Generated {OUT} ({len(rows)} entries) from {SRC}')


if __name__ == '__main__':
    main()
