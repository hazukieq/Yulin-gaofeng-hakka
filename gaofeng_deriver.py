#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
玉林市高峰镇客家话 中古汉语音韵推导引擎 (Middle Chinese -> Gaofeng Hakka)
参考:
  1. nk2028/tshet-uinh-data (《廣韻》音韻地位) & tshet-uinh-examples (taibu.js / hionggong.js)
  2. 《玉林市高峰镇客家方言研究》第三章 (3.3–3.6 音系、古今演变与同音字汇)
  3. 《高峰客语音韵系统及拼音方案等绍介》 (高峰客家话杂项.tex)
"""

import re
import csv
from dataclasses import dataclass
from typing import Optional, Tuple, List

# ─── 中古音韵分类常量 ───────────────────────────────────────────────

MU_SET = '幫滂並明端透定泥來知徹澄孃精清從心邪莊初崇生俟章昌常書船日見溪羣疑影曉匣云以'

QING_MU = set('幫滂端透知徹精清心莊初生章昌書見溪影曉')
QUANQING = set('幫端知精莊章見影')
CIQING = set('滂透徹清心初生昌書溪曉')
QUANZHUO = set('並定澄從邪崇俟常船羣匣')
CIZHUO = set('明泥來孃日疑云以')

BANG_ZU = set('幫滂並明')
DUAN_ZU = set('端透定泥來')
ZHI_ZU = set('知徹澄孃')
JING_ZU = set('精清從心邪')
ZHUANG_ZU = set('莊初崇生俟')
ZHANG_ZU = set('章昌常書船日')
JIAN_ZU = set('見溪羣疑')
YING_ZU = set('影曉匣云以')

# 廣韻韻目 -> 十六攝
YUN_TO_SHE = {
    '東': '通', '冬': '通', '鍾': '通',
    '江': '江',
    '支': '止', '脂': '止', '之': '止', '微': '止',
    '魚': '遇', '虞': '遇', '模': '遇',
    '齊': '蟹', '祭': '蟹', '泰': '蟹', '佳': '蟹', '皆': '蟹', '夬': '蟹', '灰': '蟹', '咍': '蟹', '廢': '蟹',
    '眞': '臻', '真': '臻', '臻': '臻', '文': '臻', '欣': '臻', '殷': '臻', '魂': '臻', '痕': '臻',
    '元': '山', '寒': '山', '桓': '山', '刪': '山', '山': '山', '先': '山', '仙': '山',
    '蕭': '效', '宵': '效', '肴': '效', '豪': '效',
    '歌': '果', '戈': '果',
    '麻': '假',
    '陽': '宕', '唐': '宕',
    '庚': '梗', '耕': '梗', '清': '梗', '青': '梗',
    '蒸': '曾', '登': '曾',
    '尤': '流', '侯': '流', '幽': '流',
    '侵': '深',
    '覃': '咸', '談': '咸', '鹽': '咸', '添': '咸', '咸': '咸', '銜': '咸', '嚴': '咸', '凡': '咸',
}

# 輕脣化韻 (幫組三等合口/東鍾微虞廢文元陽尤凡)
QINGCHUN_YUN = {'東', '鍾', '微', '虞', '廢', '文', '元', '陽', '尤', '凡'}

POS_RE = re.compile(
    rf'^([{MU_SET}])([開合]?)([一二三四])([AB]?)(.+)([平上去入])$'
)

@dataclass
class MCPosition:
    raw: str
    mu: str
    hu: str        # '開', '合', or ''
    deng: str      # '一', '二', '三', '四'
    chongniu: str  # 'A', 'B', or ''
    yun: str       # e.g. '東', '支', '仙'
    sheng: str     # '平', '上', '去', '入'
    she: str       # 十六攝

    @property
    def is_he(self) -> bool:
        if self.hu == '合':
            return True
        if self.hu == '開':
            return False
        # 无标开合韵的默认属性
        return self.yun in ('東', '冬', '鍾', '虞', '模', '灰', '魂', '文', '桓', '戈', '凡')

    @property
    def is_qingchun(self) -> bool:
        return self.mu in BANG_ZU and self.deng == '三' and self.yun in QINGCHUN_YUN


def parse_mc_position(pos_str: str) -> Optional[MCPosition]:
    m = POS_RE.match(pos_str.strip())
    if not m:
        return None
    mu, hu, deng, cn, yun, sheng = m.groups()
    she = YUN_TO_SHE.get(yun, '')
    if not she:
        return None
    return MCPosition(pos_str, mu, hu, deng, cn, yun, sheng, she)


# ─── 高峰客家话 声母推导 ────────────────────────────────────────────

def derive_initial(p: MCPosition) -> str:
    mu, deng, she, yun = p.mu, p.deng, p.she, p.yun

    # 1. 幫組 (輕脣化 -> f / v)
    if mu in BANG_ZU:
        if p.is_qingchun:
            # 並/幫/滂 輕脣 -> f; 明(微) -> v (東鍾尤少數仍讀 m)
            if mu == '明':
                if yun in ('東', '鍾', '尤'):
                    return 'm'
                return 'v'
            # 幫組東鍾三等合口多仍讀重脣/f分化，微虞廢文元陽凡讀 f
            if yun in ('東', '鍾') and p.sheng == '入':
                return 'f'
            return 'f'
        if mu == '幫':
            return 'p'
        if mu in ('滂', '並'):
            return 'pʰ'
        return 'm'

    # 2. 端組
    if mu == '端':
        return 't'
    if mu in ('透', '定'):
        return 'tʰ'
    if mu == '泥':
        if deng in ('三', '四') and she in ('止', '遇', '臻', '山', '深', '咸', '流'):
            return 'ȵ'
        return 'n'
    if mu == '來':
        return 'l'

    # 3. 知組 & 孃母
    if mu == '知':
        return 'ts'
    if mu in ('徹', '澄'):
        return 'tsʰ'
    if mu == '孃':
        if she in ('梗', '曾', '假', '效', '江'):
            return 'n'
        return 'ȵ'

    # 4. 精組 (心邪 -> θ!)
    if mu == '精':
        return 'ts'
    if mu in ('清', '從'):
        return 'tsʰ'
    if mu == '心':
        return 'θ'
    if mu == '邪':
        # 邪母平聲多 tsʰ，仄聲多 θ (高峰兼有，以 θ 為主，平聲/部分 tsʰ)
        if p.sheng == '平' and she in ('山', '宕', '臻', '通'):
            return 'tsʰ'
        return 'θ'

    # 5. 莊組 (生 -> θ!)
    if mu == '莊':
        return 'ts'
    if mu in ('初', '崇'):
        return 'tsʰ'
    if mu in ('生', '俟'):
        return 'θ'

    # 6. 章組 & 日母 (書常船 -> s! 日 -> ȵ)
    if mu == '章':
        return 'ts'
    if mu == '昌':
        return 'tsʰ'
    if mu in ('常', '書', '船'):
        return 's'
    if mu == '日':
        if she == '止' and not p.is_he:
            return ''  # 兒耳二 -> i
        return 'ȵ'

    # 7. 見組
    if mu == '見':
        return 'k'
    if mu in ('溪', '羣'):
        return 'kʰ'
    if mu == '疑':
        if yun == '模' or (yun == '魚' and p.sheng in ('平', '上')):
            return ''  # 模韻/魚韻成音節 ŋ̇
        if deng in ('三', '四'):
            return 'ȵ'
        return 'ŋ'

    # 8. 影曉匣云以 (高峰核心特色: 曉三四開口 -> s, 曉匣合口 -> f, 影云合口 -> v)
    if mu == '曉':
        if p.is_he and (deng in ('一', '二') or she in ('止', '遇', '通')):
            return 'f'
        if deng in ('三', '四'):
            return 's'
        return 'h'

    if mu == '匣':
        if p.is_he:
            if deng == '四':
                return 's'  # 玄悬县 -> sɛn
            if she in ('宕', '梗') or (she == '山' and deng == '二'):
                return 'v'  # 黄横还滑 -> v
            if deng == '一' or she in ('止', '遇', '通', '山', '臻', '蟹'):
                return 'f'
        return 'h'

    if mu == '影':
        if p.is_he and (deng in ('一', '二') or she in ('止', '遇', '通', '山', '臻', '宕')):
            return 'v'
        return ''

    if mu == '云':
        if p.is_he and she in ('止', '遇', '山', '臻', '宕', '蟹'):
            return 'v'
        return ''

    if mu == '以':
        if p.is_he and she == '止':
            return 'v'
        return ''

    return ''


# ─── 高峰客家话 韵母推导 ────────────────────────────────────────────

def _to_entering(rhy: str) -> str:
    if rhy.endswith('m'):
        return rhy[:-1] + 'p'
    if rhy.endswith('n'):
        return rhy[:-1] + 't'
    if rhy.endswith('ŋ'):
        return rhy[:-1] + 'k'
    return rhy


def derive_rhyme(p: MCPosition, ini: str) -> str:
    she, yun, deng, mu = p.she, p.yun, p.deng, p.mu
    is_ent = (p.sheng == '入')

    # 1. 通攝
    if she == '通':
        if deng == '三' and mu in (JIAN_ZU | YING_ZU) and ini in ('k', 'kʰ', '', 's'):
            rhy = 'iuŋ'
        else:
            rhy = 'uŋ'
        return _to_entering(rhy) if is_ent else rhy

    # 2. 江攝
    if she == '江':
        rhy = 'ɔŋ'
        return _to_entering(rhy) if is_ent else rhy

    # 3. 止攝
    if she == '止':
        if mu in BANG_ZU and yun == '微':
            return 'ui'
        if not p.is_he:
            if mu in (JING_ZU | ZHUANG_ZU) and ini in ('ts', 'tsʰ', 'θ'):
                return 'ɿ'
            return 'i'
        else:
            if ini in ('f', 'v'):
                return 'ui' if yun in ('微', '支', '脂') else 'i'
            if ini == '' and mu in ('云', '以', '影'):
                return 'ui'
            return 'ui'

    # 4. 遇攝
    if she == '遇':
        if mu == '疑' and (yun == '模' or (yun == '魚' and p.sheng in ('平', '上'))):
            return 'ŋ̇'
        if yun == '模':
            if mu in JING_ZU:
                return 'ɿ'  # 祖租粗苏素醋 -> ɿ
            return 'u'
        if yun == '虞':
            if mu in (BANG_ZU | ZHI_ZU | ZHANG_ZU | ZHUANG_ZU) or ini in ('f', 'v'):
                return 'u'
            return 'i'
        # 魚韻
        if mu in ZHUANG_ZU:
            return 'ɔ'
        if mu in (ZHI_ZU | ZHANG_ZU):
            return 'u'
        return 'i'

    # 5. 蟹攝
    if she == '蟹':
        if deng == '一':
            if yun == '咍':
                return 'ɔi'
            if yun == '灰':
                if mu in ('見', '溪', '匣') and ini not in ('f', 'v'):
                    return 'ɔi'
                return 'ui'
            # 泰韻
            return 'ai' if not p.is_he else 'ɔi'
        if deng == '二':
            return 'ai'
        if deng == '三':
            if p.is_he or yun == '廢':
                return 'ui'
            return 'i'
        # 四等齊韻
        if p.is_he:
            return 'ui'
        return 'i'

    # 6. 臻攝
    if she == '臻':
        if deng == '一':
            rhy = 'ɛn' if yun == '痕' else 'un'
        else:
            if yun == '文' and mu in BANG_ZU:
                rhy = 'un'
            elif not p.is_he:
                rhy = 'in'
            else:
                if mu in (JIAN_ZU | YING_ZU) and ini not in ('f', 'v'):
                    rhy = 'iun'
                else:
                    rhy = 'un'
        return _to_entering(rhy) if is_ent else rhy

    # 7. 山攝
    if she == '山':
        if deng == '一':
            if yun == '桓' or p.is_he or mu in (JIAN_ZU | YING_ZU):
                rhy = 'ɔn'
            else:
                rhy = 'an'
        elif deng == '二':
            rhy = 'an'
        else:
            # 三四等
            if yun == '元' and mu in BANG_ZU:
                rhy = 'an'
            elif p.is_he and mu in (ZHI_ZU | ZHUANG_ZU | ZHANG_ZU):
                rhy = 'ɔn'
            elif ini == '' and mu in YING_ZU:
                rhy = 'iɛn'
            elif ini in ('k', 'kʰ', 'ȵ', 's') and not is_ent:
                rhy = 'ɛn'
            else:
                rhy = 'ɛn'
        return _to_entering(rhy) if is_ent else rhy

    # 8. 效攝
    if she == '效':
        if deng in ('一', '二') or mu in (ZHI_ZU | ZHUANG_ZU | ZHANG_ZU):
            return 'au'
        return 'iau'

    # 9. 果攝
    if she == '果':
        if deng == '三' and ini in ('k', 'kʰ', ''):
            return 'iɔ'
        return 'ɔ'

    # 10. 假攝
    if she == '假':
        if deng == '三' and mu not in (ZHI_ZU | ZHUANG_ZU | ZHANG_ZU):
            return 'ia'
        return 'a'

    # 11. 宕攝
    if she == '宕':
        if deng == '三':
            if mu in (BANG_ZU | ZHI_ZU | ZHUANG_ZU | ZHANG_ZU) or p.is_he:
                rhy = 'ɔŋ'
            else:
                rhy = 'iɔŋ'
        else:
            rhy = 'ɔŋ'
        return _to_entering(rhy) if is_ent else rhy

    # 12. 梗攝
    if she == '梗':
        if deng == '二':
            rhy = 'aŋ' if not is_ent else 'ak'
            return rhy
        else:
            # 三四等文白分化，高峰主流文读 in/it，白读 iaŋ/iak
            if is_ent:
                rhy = 'it'
            elif p.is_he and mu in (JIAN_ZU | YING_ZU) and ini in ('k', 'kʰ', ''):
                rhy = 'iun'
            else:
                rhy = 'in'
            return rhy

    # 13. 曾攝
    if she == '曾':
        if deng == '一':
            if p.is_he and is_ent:
                return 'ɛt'  # 國或
            rhy = 'ɛn'
        else:
            rhy = 'in'
        return _to_entering(rhy) if is_ent else rhy

    # 14. 流攝
    if she == '流':
        if yun == '侯':
            return 'ɛu'
        if mu in BANG_ZU and p.is_qingchun:
            return 'ɛu' if ini == 'f' else 'u'
        return 'iu'

    # 15. 深攝
    if she == '深':
        rhy = 'im'
        return _to_entering(rhy) if is_ent else rhy

    # 16. 咸攝
    if she == '咸':
        if deng in ('一', '二'):
            rhy = 'am'
        elif yun == '凡' and mu in BANG_ZU:
            rhy = 'am'
        else:
            rhy = 'iam' if mu not in (ZHI_ZU | ZHUANG_ZU | ZHANG_ZU) else 'am'
        return _to_entering(rhy) if is_ent else rhy

    return 'a'


# ─── 高峰客家话 声调推导 ────────────────────────────────────────────

def derive_tone(p: MCPosition) -> str:
    sheng, mu = p.sheng, p.mu
    if sheng == '平':
        return '335' if mu in QING_MU else '13'
    if sheng == '上':
        if mu in QUANZHUO:
            return '53'  # 全浊上归去
        return '21'      # 清上、次浊上归上声
    if sheng == '去':
        return '53'      # 阴阳去合并
    if sheng == '入':
        return '22' if mu in QING_MU else '55'  # 清入归阴入22，浊入归阳入55
    return '335'


# ─── 音系合法化微调 + IPA <-> 高峰客语拼音转换 ───────────────────────

def postprocess_syllable(ini: str, rhy: str, tone: str) -> Tuple[str, str, str]:
    # ȵ + i-medial simplification where Gaofeng writes ȵɛn/ȵɛt/ȵa/ȵɔŋ vs ȵi/ȵin/ȵit/ȵiu/ȵiɔŋ
    if ini == 'ȵ' and rhy == 'iɛn':
        rhy = 'ɛn'
    if ini == 'ȵ' and rhy == 'iɛt':
        rhy = 'ɛt'
    if ini == 'v' and rhy == 'i':
        rhy = 'ui'
    if ini == 'ŋ' and rhy == 'ŋ̇':
        ini = ''
    if rhy == 'ŋ̇':
        ini = ''
    return (ini, rhy, tone)


def derive_gaofeng_ipa(pos_str: str) -> Optional[Tuple[str, str, str]]:
    p = parse_mc_position(pos_str)
    if not p:
        return None
    ini = derive_initial(p)
    rhy = derive_rhyme(p, ini)
    tone = derive_tone(p)
    return postprocess_syllable(ini, rhy, tone)


IPA_INIT_TO_PY = {
    'p': 'b', 'pʰ': 'p', 'm': 'm', 'f': 'f', 'v': 'v',
    't': 'd', 'tʰ': 't', 'n': 'n', 'θ': 'th', 'l': 'l',
    'ts': 'z', 'tsʰ': 'c', 'ȵ': 'nz', 's': 's',
    'k': 'g', 'kʰ': 'k', 'ŋ': 'ng', 'h': 'h', '': '',
}

TONE_OPEN_TO_NUM = {'335': '1', '13': '2', '21': '3', '53': '4'}
TONE_ENT_TO_NUM = {'22': '1', '55': '2'}


def ipa_to_gaofeng_pinyin(ini: str, rhy: str, tone: str, with_tone: bool = True) -> str:
    """
    按照《高峰客语音韵系统及拼音方案等绍介》(高峰客家话杂项.tex) 与 hakka_pinjim 规范，
    将高峰客家话 IPA (声母, 韵母, 调值) 转为高峰客语拼音。
    """
    # 儿化鼻音尾 (tone 0: ṃ⁰ / ṇ⁰ / ŋ̇⁰) -> r
    if tone == '0' and rhy in ('ṃ', 'ṇ', 'ŋ̇', 'n', 'm', 'ŋ'):
        return 'r'

    # 声化鼻音 ŋ̇ -> ngh
    if rhy == 'ŋ̇':
        t = TONE_OPEN_TO_NUM.get(tone, '') if with_tone else ''
        return 'ngh' + t

    py_rhy = rhy.replace('ɿ', 'w').replace('ɛ', 'e').replace('ɔ', 'o').replace('ŋ', 'ng')

    if ini == '':
        # 零声母规则: i起头用 j，其余用 q
        if py_rhy.startswith('i'):
            if py_rhy in ('i', 'in', 'im', 'it', 'ip', 'iu', 'ik'):
                py_seg = 'j' + py_rhy          # ji, jin, jim, jit, jip, jiu
            else:
                py_seg = 'j' + py_rhy[1:]      # ja, je, jo, jau, jam, jen, jun, jong, jung, jap, jat, jet, jak, jok, juk
        else:
            py_seg = 'q' + py_rhy              # qa, qu, qe, qo, qon, qat, ...
    else:
        py_ini = IPA_INIT_TO_PY.get(ini, ini)
        if ini == 'ȵ' and not py_rhy.startswith('i') and py_rhy != 'u':
            py_seg = 'nzi' + py_rhy
        else:
            py_seg = py_ini + py_rhy

    if not with_tone:
        return py_seg

    is_ent = py_rhy.endswith(('p', 't', 'k'))
    if is_ent:
        t = TONE_ENT_TO_NUM.get(tone) or ('1' if tone in ('335', '21') else '2')
    else:
        t = TONE_OPEN_TO_NUM.get(tone) or ('1' if tone == '22' else '2')
    return py_seg + t


def benchmark():
    import sys
    sys.path.insert(0, '/home/hazukie/.gemini/antigravity-cli/brain/b471d86f-2c1d-4ccf-899a-6546b308b564/scratch/ch4')
    import build_ch46 as b

    D = '/home/hazukie/.gemini/antigravity-cli/brain/b471d86f-2c1d-4ccf-899a-6546b308b564/scratch/deriver'
    t2s = {}
    for line in open(f'{D}/TSCharacters.txt', encoding='utf-8'):
        parts = line.strip().split('\t')
        if len(parts) == 2:
            t2s[parts[0]] = parts[1].split(' ')[0]

    char_map, _, _ = b.load_syllabary()
    rows = list(csv.DictReader(open(f'{D}/廣韻.csv', encoding='utf-8')))

    # Group Guangyun readings per simplified char
    gy_by_ch = {}
    for r in rows:
        tc = r['字頭']
        sc = t2s.get(tc, tc)
        ch = sc if sc in char_map else (tc if tc in char_map else None)
        if not ch:
            continue
        res = derive_gaofeng_ipa(r['音韻地位'])
        if res:
            gy_by_ch.setdefault(ch, set()).add(res)

    tot = hit_ini = hit_rhy = hit_tone = hit_all = 0
    for ch, preds in gy_by_ch.items():
        truth = char_map[ch]
        tot += 1
        if any(p[0] == t[0] for p in preds for t in truth): hit_ini += 1
        if any(p[1] == t[1] for p in preds for t in truth): hit_rhy += 1
        if any(p[2] == t[2] for p in preds for t in truth): hit_tone += 1
        if preds & truth: hit_all += 1

    print(f'Benchmark on {tot} unique chars in Thesis 3.6 同音字汇:')
    print(f'  Initial accuracy : {hit_ini}/{tot} ({hit_ini/tot*100:.1f}%)')
    print(f'  Rhyme accuracy   : {hit_rhy}/{tot} ({hit_rhy/tot*100:.1f}%)')
    print(f'  Tone accuracy    : {hit_tone}/{tot} ({hit_tone/tot*100:.1f}%)')
    print(f'  Exact full match : {hit_all}/{tot} ({hit_all/tot*100:.1f}%)')


if __name__ == '__main__':
    benchmark()
