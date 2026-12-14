#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成高峰客家话 Rime 词典文件:
  1. gaofeng_hakka_chars.dict.yaml  (汉字单字读音表: 论文3.6实录 + 第四章实录 + 《廣韻》中古音韵推导)
  2. gaofeng_hakka_vocab.dict.yaml  (客语词汇表: 第四章视觉校对版 5,106 条词汇提取)

拼音方案严格遵循《高峰客语音韵系统及拼音方案等绍介》(高峰客家话杂项.tex) 及 hakka_pinjim 规范:
  - 声母: p->b, pʰ->p, m->m, f->f, v->v, t->d, tʰ->t, n->n, θ->th, l->l,
          ts->z, tsʰ->c, ȵ->nz, s->s, k->g, kʰ->k, ŋ->ng, h->h, ∅->q/j
  - 韵母: ɿ->w, ɛ->e, ɔ->o, ŋ->ng, ŋ̇->ngh
  - 儿化尾 (ṃ⁰/ṇ⁰/ŋ̇⁰) -> r
  - 声调: 阴平335->1, 阳平13->2, 上声21->3, 去声53->4; 阴入22->1, 阳入55->2
"""

import csv
import os
import re
import sys
from collections import OrderedDict

BASE_DIR = '/home/hazukie/Documents/texs/高峰客家话研究论文'
SCRATCH_DERIVER = '/home/hazukie/.gemini/antigravity-cli/brain/b471d86f-2c1d-4ccf-899a-6546b308b564/scratch/deriver'
SCRATCH_CH4 = '/home/hazukie/.gemini/antigravity-cli/brain/b471d86f-2c1d-4ccf-899a-6546b308b564/scratch/ch4'

sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.join(BASE_DIR, 'deriver'))
sys.path.insert(0, SCRATCH_CH4)

import gaofeng_deriver as gd
import build_ch46 as b
import lackhz_fill as lf

MACRO_TO_IPA = [
    (r'\ipth', 'θ'), (r'\ipp', 'pʰ'), (r'\ipt', 'tʰ'), (r'\ipk', 'kʰ'),
    (r'\ipz', 'ts'), (r'\ipc', 'tsʰ'), (r'\nzi', 'ȵ'), (r'\ipnj', 'ȵ'),
    (r'\ipdN', 'ŋ̇'), (r'\ipN', 'ŋ'), (r'\ipE', 'ɛ'), (r'\ipO', 'ɔ'),
    (r'\ipw', 'ɿ'), (r'\ipdm', 'ṃ'), (r'\ipdn', 'ṇ'),
]

VALID_INITS = sorted(gd.IPA_INIT_TO_PY.keys(), key=len, reverse=True)


def parse_pipa_to_ini_rhy_tone(ipa_tex: str, tone: str):
    s = ipa_tex
    for k, v in MACRO_TO_IPA:
        s = s.replace(k, v)
    s = s.replace(' ', '')
    if tone == '0' and s in ('ṃ', 'ṇ', 'ŋ̇', 'n', 'm', 'ŋ'):
        return ('', s, '0')
    if s == 'ŋ̇':
        return ('', 'ŋ̇', tone)
    for ini in VALID_INITS:
        if ini and s.startswith(ini):
            return (ini, s[len(ini):], tone)
    return ('', s, tone)


def clean_hanzi_text(s: str) -> str:
    # Unwrap {\zhsongb X} -> X
    s = re.sub(r'\{\\zhsongb\s*([^}]*)\}', r'\1', s)
    # Remove parenthetical explanations
    s = re.sub(r'[（(][^）)]*[）)]', '', s)
    return s.strip()


def extract_ch4_entries(ch4_path: str):
    """Extract (hakka_word, [pinyin_syllables]) from verified Chapter 4.6."""
    txt = open(ch4_path, encoding='utf-8').read()
    block = txt[txt.index('%===CH46_START==='):]

    vocab_entries = OrderedDict()   # (word, py_str) -> weight
    vocab_meta = OrderedDict()      # (word, py_str) -> (ipa_str, mand, note)
    ch4_char_readings = {}          # ch -> set of (py, ipa)
    filled_log = []                 # (mand, orig_word, filled_word, py_str, note)
    skipped_unfilled = 0
    skipped_mismatch = 0

    sup_map = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')

    for line in block.splitlines():
        line = line.strip()
        if not line.startswith(r'\par\noindent'):
            continue
        body = re.sub(r'^\\par\\noindent\s*', '', line)
        # Split around \ken{①}...\ken{⑤}
        parts = re.split(r'(?=\\ken\{[①②③④⑤]\})', body)
        if len(parts) == 1:
            mand_fallback = ''
            segs = [body]
        else:
            mand_fallback = clean_hanzi_text(parts[0])
            segs = parts[1:]

        for seg in segs:
            seg = re.sub(r'^\\ken\{[①②③④⑤]\}\s*', '', seg).strip()
            pipas = list(re.finditer(r'\\pipa\{([^}]*)\}\{([^}]*)\}', seg))
            if not pipas:
                continue

            head_raw = seg[:pipas[0].start()].strip()
            tail_raw = seg[pipas[-1].end():].strip()

            # Preserve □ temporarily so we can fill it via lackhz_fill
            has_lack = r'\lackhz' in tail_raw
            tail_norm = re.sub(r'\\lackhz\s*', '□', tail_raw)
            m_note = re.search(r'[（(]([^）)]*)[）)]', tail_norm)
            note = m_note.group(1) if m_note else ''

            tail_clean = clean_hanzi_text(tail_norm)
            head_clean = clean_hanzi_text(head_raw) or mand_fallback

            # Handle slash variants like "讲分你/你们听" -> skip ambiguous slash lines for vocab
            if '/' in tail_clean or r'\slash' in seg:
                skipped_mismatch += 1
                continue

            # Extract pure Hanzi characters (plus □)
            def only_hanzi(x):
                return ''.join(
                    c for c in x
                    if ('\u3400' <= c <= '\u9fff' or '\U00020000' <= c <= '\U0002ffff' or c == '□')
                )

            word = only_hanzi(tail_clean) if tail_clean else only_hanzi(head_clean)
            if not word:
                continue

            pys = []
            ipas = []
            for m in pipas:
                ini, rhy, tone = parse_pipa_to_ini_rhy_tone(m.group(1), m.group(2))
                pys.append(gd.ipa_to_gaofeng_pinyin(ini, rhy, tone, with_tone=True))
                ipas.append(ini + rhy + tone.translate(sup_map))

            if len(word) != len(pys):
                skipped_mismatch += 1
                continue

            py_str = ' '.join(pys)
            ipa_str = ' '.join(ipas)
            mand_disp = (head_raw or mand_fallback).strip()
            if has_lack and '□' in word:
                orig_word = word
                word, tag = lf.fill_lackhz_word(mand_disp, word, py_str, note)
                if '□' in word:
                    skipped_unfilled += 1
                    continue
                filled_log.append((mand_disp, orig_word, word, py_str, note))

            # Record single-char readings (skip diminutive 'r')
            for ch, py, ipa in zip(word, pys, ipas):
                if py != 'r':
                    ch4_char_readings.setdefault(ch, set()).add((py, ipa))

            # Record multi-character Hakka words in vocab dict
            if len(word) >= 2:
                key = (word, py_str)
                vocab_entries[key] = 90 if has_lack else 100
                vocab_meta.setdefault(key, (ipa_str, mand_disp, note))

    return vocab_entries, vocab_meta, ch4_char_readings, filled_log, skipped_unfilled, skipped_mismatch


def main():
    # 1. Load Thesis 3.6 同音字汇 (ground truth layer 1)
    char_map_36, _, _ = b.load_syllabary(f'{BASE_DIR}/论文主体/论文.tex')

    # 2. Extract Chapter 4.6 vocab & single-char readings (ground truth layer 2 + □补字)
    vocab_entries, vocab_meta, ch4_chars, filled_log, sk_unfilled, sk_mis = extract_ch4_entries(f'{BASE_DIR}/论文主体/第四章.tex')

    # Extra user-curated dialect entries (preserved across regenerations)
    EXTRA_VOCAB = [
        ('禾庭', 'vo2 tang2', 'vɔ¹³ tʰaŋ¹³', '晒谷场', 95),   # 庭 白读 tang2 (定青开四平)
    ]
    for w_txt, py_s, ipa_s, mand_s, wt in EXTRA_VOCAB:
        vocab_entries[(w_txt, py_s)] = wt
        vocab_meta[(w_txt, py_s)] = (ipa_s, mand_s, '白读补录')
        for ch, py, ipa in zip(w_txt, py_s.split(' '), ipa_s.split(' ')):
            if py != 'r':
                ch4_chars.setdefault(ch, set()).add((py, ipa))

    # 3. Load TSCharacters.txt + Guangyun.csv (Middle Chinese derivation layer 3)
    t2s = {}
    for line in open(f'{SCRATCH_DERIVER}/TSCharacters.txt', encoding='utf-8'):
        parts = line.strip().split('\t')
        if len(parts) == 2:
            t2s[parts[0]] = parts[1].split(' ')[0]

    # Build unified single-char dictionary: (ch, py) -> (weight, source_tag)
    char_dict = OrderedDict()
    thesis_char_rows = OrderedDict()  # (ch, py) -> (ipa, source_tag)
    sup_map = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')

    def add_char(ch, py, weight, src):
        if not py or py == 'r':
            return
        k = (ch, py)
        if k not in char_dict or weight > char_dict[k][0]:
            char_dict[k] = (weight, src)

    # Layer 1: 3.6 同音字汇 (weight 100)
    c36_cnt = 0
    for ch, readings in char_map_36.items():
        for (ini, rhy, tone) in sorted(readings):
            py = gd.ipa_to_gaofeng_pinyin(ini, rhy, tone, with_tone=True)
            ipa = ini + rhy + tone.translate(sup_map)
            add_char(ch, py, 100, '3.6同音字汇')
            thesis_char_rows.setdefault((ch, py), (ipa, '3.6同音字汇'))
            c36_cnt += 1

    # Layer 2: Chapter 4.6 single-char readings (weight 80)
    c4_new = 0
    for ch, py_ipas in ch4_chars.items():
        for py, ipa in sorted(py_ipas):
            if (ch, py) not in char_dict:
                add_char(ch, py, 80, '第4章词汇表')
                c4_new += 1
            thesis_char_rows.setdefault((ch, py), (ipa, '第4章词汇表'))

    # Layer 3: Guangyun Middle Chinese derivation (weight 30)
    gy_new_pairs = 0
    gy_new_chars = set()
    existing_chars = set(ch for ch, _ in char_dict.keys())
    for row in csv.DictReader(open(f'{SCRATCH_DERIVER}/廣韻.csv', encoding='utf-8')):
        tc = row['字頭']
        pos = row['音韻地位']
        res = gd.derive_gaofeng_ipa(pos)
        if not res:
            continue
        py = gd.ipa_to_gaofeng_pinyin(*res, with_tone=True)
        sc = t2s.get(tc, tc)
        for ch in (sc, tc):
            if not ch or len(ch) != 1:
                continue
            if (ch, py) not in char_dict:
                add_char(ch, py, 30, f'推导:{pos}')
                gy_new_pairs += 1
                if ch not in existing_chars:
                    gy_new_chars.add(ch)

    # Write gaofeng_hakka_chars.dict.yaml
    chars_yaml = f'{BASE_DIR}/gaofeng_hakka_chars.dict.yaml'
    with open(chars_yaml, 'w', encoding='utf-8') as f:
        f.write(
            '# Rime dictionary\n'
            '# encoding: utf-8\n'
            '#\n'
            '# 玉林市高峰镇客家话汉字单字读音表 (实录 + 中古音韵推导)\n'
            '# 数据来源:\n'
            '#   - 权重 100: 《玉林市高峰镇客家方言研究》3.6 同音字汇实录\n'
            '#   - 权重  80: 《玉林市高峰镇客家方言研究》第四章视觉校对词汇表实录单字\n'
            '#   - 权重  30: 基于 nk2028/tshet-uinh-data《廣韻》音韻地位的高峰客语中古音韵推导\n'
            '# 拼音方案: 《高峰客语音韵系统及拼音方案等绍介》(高峰客家话杂项.tex)\n'
            '# 声调数字: 阴平335=1, 阳平13=2, 上声21=3, 去声53=4; 阴入22=1, 阳入55=2\n'
            '---\n'
            'name: gaofeng_hakka_chars\n'
            'version: "2026.12.03"\n'
            'sort: by_weight\n'
            'use_preset_vocabulary: false\n'
            '...\n'
        )
        for (ch, py), (w, src) in char_dict.items():
            f.write(f'{ch}\t{py}\t{w}\n')

    # Write gaofeng_hakka_vocab.dict.yaml
    vocab_yaml = f'{BASE_DIR}/gaofeng_hakka_vocab.dict.yaml'
    with open(vocab_yaml, 'w', encoding='utf-8') as f:
        f.write(
            '# Rime dictionary\n'
            '# encoding: utf-8\n'
            '#\n'
            '# 玉林市高峰镇客家话词汇表 (《玉林市高峰镇客家方言研究》第四章逐页视觉校对版)\n'
            '# 拼音方案: 《高峰客语音韵系统及拼音方案等绍介》(高峰客家话杂项.tex)\n'
            '# 儿化鼻音尾 (ṃ⁰/ṇ⁰/ŋ̇⁰) 统一标作 r\n'
            '# 声调数字: 阴平335=1, 阳平13=2, 上声21=3, 去声53=4; 阴入22=1, 阳入55=2\n'
            '---\n'
            'name: gaofeng_hakka_vocab\n'
            'version: "2026.12.03"\n'
            'sort: by_weight\n'
            'use_preset_vocabulary: false\n'
            '...\n'
        )
        for (word, py_str), w in vocab_entries.items():
            f.write(f'{word}\t{py_str}\t{w}\n')

    # Write □补字对照表.md so user can easily review/tweak any filled characters
    fill_md = f'{BASE_DIR}/第四章方框补字对照表.md'
    with open(fill_md, 'w', encoding='utf-8') as f:
        f.write('# 第四章无字方框（□）补字对照表\n\n')
        f.write('> 补字优先级：① `hakka_zon.dict.yaml` 既有本字/词条 → ② 闽客古语与历史文献本字考。\n\n')
        f.write('| 序号 | 普通话/释义 | 原记词形 | 补字后词形 | 高峰拼音 | 备注 |\n')
        f.write('|---:|---|---|---|---|---|\n')
        for idx, (mand, orig_w, fill_w, py_s, note) in enumerate(filled_log, 1):
            f.write(f'| {idx} | {mand} | {orig_w} | **{fill_w}** | `{py_s}` | {note} |\n')

    # Write pure thesis-extracted 论文内的字典.txt & 论文内的词典.txt
    thesis_char_txt = f'{BASE_DIR}/论文内的字典.txt'
    with open(thesis_char_txt, 'w', encoding='utf-8') as f:
        f.write('# 《玉林市高峰镇客家方言研究》论文内提取单字表（仅含论文3.6同音字汇与第4章词汇表实录，不含中古推导）\n')
        f.write('# 格式: 汉字\t高峰拼音\t国际音标\t来源\n')
        for (ch, py), (ipa, src) in thesis_char_rows.items():
            f.write(f'{ch}\t{py}\t{ipa}\t{src}\n')

    thesis_vocab_txt = f'{BASE_DIR}/论文内的词典.txt'
    with open(thesis_vocab_txt, 'w', encoding='utf-8') as f:
        f.write('# 《玉林市高峰镇客家方言研究》论文内提取词汇表（第4章逐页视觉校对版，含□补字）\n')
        f.write('# 格式: 客方言词汇\t高峰拼音\t国际音标\t普通话释义\t备注\n')
        for (word, py_str), w in vocab_entries.items():
            ipa_str, mand_disp, note = vocab_meta.get((word, py_str), ('', '', ''))
            f.write(f'{word}\t{py_str}\t{ipa_str}\t{mand_disp}\t{note}\n')

    uniq_chars_total = len(set(ch for ch, _ in char_dict.keys()))
    uniq_thesis_chars = len(set(ch for ch, _ in thesis_char_rows.keys()))
    print(f'=== Generated Complete Rime Dictionaries & Thesis Extracts ===')
    print(f'1. {chars_yaml}')
    print(f'   Total entries : {len(char_dict)} (Unique Hanzi: {uniq_chars_total})')
    print(f'   - Layer 1 (3.6 实录)        : {c36_cnt} pairs ({len(char_map_36)} unique chars)')
    print(f'   - Layer 2 (第4章实录+补字)  : +{c4_new} pairs')
    print(f'   - Layer 3 (中古推导)        : +{gy_new_pairs} pairs (+{len(gy_new_chars)} new chars)')
    print(f'2. {vocab_yaml}')
    print(f'   Total phrases : {len(vocab_entries)} (□补字成功: {len(filled_log)}, 未补: {sk_unfilled}, length/slash mismatch: {sk_mis})')
    print(f'3. {thesis_char_txt} ({len(thesis_char_rows)} pairs, {uniq_thesis_chars} unique chars)')
    print(f'4. {thesis_vocab_txt} ({len(vocab_entries)} phrases)')
    print(f'5. {fill_md} ({len(filled_log)} rows)')


if __name__ == '__main__':
    main()
