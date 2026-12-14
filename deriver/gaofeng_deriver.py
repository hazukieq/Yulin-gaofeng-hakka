#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
玉林市兴业县高峰镇客家话 中古汉语音韵推导引擎 (Middle Chinese -> Gaofeng Hakka)

严格依据《玉林市高峰镇客家方言研究》(论文主体/论文.tex) 第三章重写：
  - 3.1 声韵调系统：19 声母（含零声母）、54 韵母（含声化鼻音 ŋ̇）、6 声调
  - 3.2 语音特点与文白层次
  - 3.3 声韵调配合关系（表一～表八 合法声韵组合矩阵）
  - 3.4 高峰镇客家方言声韵调与中古音的比较（今→古）
  - 3.5 高峰镇客家方言的历史音韵（古→今）
  - 3.6 同音字汇（量化基准验证真源）

设计参考：nk2028/tshet-uinh-deriver & nk2028/tshet-uinh-examples (taibu.js)
配套网页推导器脚本：同目录 `gaofeng_hakka.js`（可直接贴入 https://nk2028.shn.hk/tshet-uinh-deriver/）
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from typing import Dict, FrozenSet, List, Optional, Set, Tuple

# ═══════════════════════════════════════════════════════════════════════
# 1. 高峰镇客家话共时音系清单（论文 3.1 & 3.3）
# ═══════════════════════════════════════════════════════════════════════

# 19 声母（含零声母 ''）；遇细音 i- 时 ts/tsʰ/s 腭化为变体 tɕ/tɕʰ/ɕ
INITIALS: Tuple[str, ...] = (
    'p', 'pʰ', 'm', 'f', 'v',
    't', 'tʰ', 'n', 'θ', 'l',
    'ts', 'tsʰ', 'ȵ', 's',
    'k', 'kʰ', 'ŋ', 'h', '',
)

# 54 韵母（按韵尾分类）
RHYMES_OPEN: Tuple[str, ...] = (
    'ɿ', 'i', 'u', 'a', 'ia', 'ɛ', 'iɛ', 'ɔ', 'iɔ',
    'ai', 'ɔi', 'iɔi', 'ui', 'iui', 'au', 'iau', 'ɛu', 'iu',
)  # 18 阴声韵（表二另有 iai 仅见口语词）
RHYMES_M: Tuple[str, ...] = ('im', 'am', 'iam', 'ɛm')
RHYMES_N: Tuple[str, ...] = ('in', 'an', 'ɛn', 'iɛn', 'ɔn', 'un', 'iun')
RHYMES_NG: Tuple[str, ...] = ('aŋ', 'iaŋ', 'ɔŋ', 'iɔŋ', 'uŋ', 'iuŋ')
RHYMES_P: Tuple[str, ...] = ('ip', 'ap', 'iap', 'ɛp')
RHYMES_T: Tuple[str, ...] = ('it', 'ut', 'at', 'iat', 'ɛt', 'iɛt', 'ɔt')
RHYMES_K: Tuple[str, ...] = ('ak', 'iak', 'ɔk', 'iɔk', 'ɛk', 'uk', 'iuk')
RHYMES_SYLLABIC: Tuple[str, ...] = ('ŋ̇',)

RHYMES_ALL: Tuple[str, ...] = (
    RHYMES_OPEN + RHYMES_M + RHYMES_N + RHYMES_NG
    + RHYMES_P + RHYMES_T + RHYMES_K + RHYMES_SYLLABIC
)  # 54 韵母

# 6 声调
TONES: Dict[str, Tuple[str, str, str]] = {
    '335': ('阴平', '1', '˧˧˥'),
    '13':  ('阳平', '2', '˩˧'),
    '21':  ('上声', '3', '˨˩'),
    '53':  ('去声', '4', '˥˧'),
    '22':  ('阴入', '1', '˨'),
    '55':  ('阳入', '2', '˥'),
}

# 论文 3.3 声韵调配合表（表一～表八）合法声韵组合矩阵（+ 3.4/3.6 实录 θɿ）
LEGAL_RHYMES_BY_INITIAL: Dict[str, FrozenSet[str]] = {
    '':    frozenset('a ai ak am an ap at au aŋ i ia iak iam iap iat iau iaŋ im in it iu iui iuk iun iuŋ iɔk iɔŋ iɛ iɛn iɛt uk uŋ ŋ̇ ɔ ɔi ɔk ɔn ɔŋ ɛm ɛn ɛp ɛt ɛu'.split()),
    'p':   frozenset('a ai ak an at au aŋ i iak iau iaŋ in it u ui un ut uŋ ɔ ɔi ɔk ɔt ɔŋ ɛ ɛn ɛt'.split()),
    'pʰ':  frozenset('a ai ak an at au aŋ i iak iau iaŋ in it u ui uk un ut uŋ ɔ ɔi ɔk ɔŋ ɛ ɛn ɛt'.split()),
    'm':   frozenset('a ai ak an at au aŋ i ia iau iaŋ in it u ui uk un ut uŋ ɔ ɔi ɔk ɔŋ ɛ ɛn ɛt ɛu'.split()),
    'f':   frozenset('a ai an at it u ui uk un ut uŋ ɔ ɔi ɔk ɔn ɔŋ ɛn ɛt ɛu'.split()),
    'v':   frozenset('a ai ak an at aŋ it u ui un ut ɔ ɔi ɔk ɔn ɔŋ ɛ'.split()),
    't':   frozenset('a ai am an ap au aŋ i ia iak iam iau in it iu iɔk u ui uk un uŋ ɔ ɔi ɔk ɔn ɔŋ ɛk ɛm ɛn ɛp ɛt ɛu'.split()),
    'tʰ':  frozenset('a ai ak am an ap at au aŋ i iam iap iau in it u ui uk un ut uŋ ɔ ɔi ɔk ɔn ɔt ɔŋ ɛ ɛn ɛt ɛu'.split()),
    'n':   frozenset('a ai ak am an ap at au aŋ i iam in iu u ui un ut uŋ ɔ ɔk ɔn ɔŋ ɛ ɛn ɛt ɛu'.split()),
    'θ':   frozenset('a ai ak am an at au aŋ i ia iak iap iau iaŋ im in ip it iu iɔ iɔk iɔŋ u ui uk un ut uŋ ɔ ɔi ɔk ɔn ɔt ɔŋ ɛ ɛm ɛn ɛt ɛu ɿ'.split()),
    'l':   frozenset('a ai ak am an ap at au aŋ i iam iap iau iaŋ im in ip it iu iɔk iɔŋ u ui uk un ut uŋ ɔ ɔi ɔk ɔn ɔt ɔŋ ɛ ɛm ɛn ɛt ɛu'.split()),
    'ts':  frozenset('a ai ak am an ap at au aŋ i ia iak iam iap iau iaŋ im in ip it iu iɔk iɔŋ u ui uk un ut uŋ ɔ ɔi ɔk ɔn ɔt ɔŋ ɛ ɛn ɛt ɛu ɿ'.split()),
    'tsʰ': frozenset('a ai ak am an ap at au aŋ i ia iak iam iap iau iaŋ im in it iu iɔk iɔŋ u ui uk un ut uŋ ɔ ɔi ɔk ɔn ɔŋ ɛ ɛn ɛt ɛu ɿ'.split()),
    'ȵ':   frozenset('a ai am ap au aŋ i im in ip it iu ui uk un ɔk ɔn ɔŋ ɛn ɛt'.split()),
    's':   frozenset('a ak am an ap au aŋ i iak im in ip it iu u ui uk un ut uŋ ɔ ɔi ɔk ɔn ɔt ɔŋ ɛ ɛn ɛt'.split()),
    'k':   frozenset('a ai ak am an ap at au aŋ i ia iam iap iau iaŋ im in ip it iu iun iuŋ iɔk iɔŋ u ui uk un ut uŋ ɔ ɔi ɔk ɔn ɔt ɔŋ ɛ ɛn ɛp ɛt ɛu'.split()),
    'kʰ':  frozenset('a ai ak am an at au aŋ i ia iam iap iau iaŋ im in ip it iu iuk iun iuŋ iɔ iɔi iɔk iɔŋ u ui uk un ut uŋ ɔ ɔi ɔk ɔn ɔŋ ɛ ɛm ɛn ɛp ɛt ɛu'.split()),
    'ŋ':   frozenset('a ai ak am an at au aŋ ui ɔ ɔi ɔk ɔŋ ɛn ɛt ɛu'.split()),
    'h':   frozenset('a ai ak am an ap at au aŋ uŋ ŋ̇ ɔ ɔi ɔk ɔn ɔt ɔŋ ɛ ɛm ɛn ɛt ɛu'.split()),
}


def is_legal_syllable(ini: str, rhy: str) -> bool:
    """判定 (声母, 韵母) 是否在论文 3.3 声韵调配合表（含 3.6 θɿ）合法组合内。"""
    return rhy in LEGAL_RHYMES_BY_INITIAL.get(ini, frozenset())


# ═══════════════════════════════════════════════════════════════════════
# 2. 中古音韵地位解析（兼容 nk2028/tshet-uinh-data 《廣韻》音韻描述）
# ═══════════════════════════════════════════════════════════════════════

MU_SET = '幫滂並明端透定泥來知徹澄孃精清從心邪莊初崇生俟章昌常書船日見溪羣疑影曉匣云以'

QING_MU: FrozenSet[str] = frozenset('幫滂端透知徹精清心莊初生章昌書見溪影曉')
QUANQING: FrozenSet[str] = frozenset('幫端知精莊章見影')
CIQING: FrozenSet[str] = frozenset('滂透徹清心初生昌書溪曉')
QUANZHUO: FrozenSet[str] = frozenset('並定澄從邪崇俟常船羣匣')
CIZHUO: FrozenSet[str] = frozenset('明泥來孃日疑云以')

BANG_ZU: FrozenSet[str] = frozenset('幫滂並明')
DUAN_ZU: FrozenSet[str] = frozenset('端透定泥來')
ZHI_ZU: FrozenSet[str] = frozenset('知徹澄孃')
JING_ZU: FrozenSet[str] = frozenset('精清從心邪')
ZHUANG_ZU: FrozenSet[str] = frozenset('莊初崇生俟')
ZHANG_ZU: FrozenSet[str] = frozenset('章昌常書船日')
JIAN_ZU: FrozenSet[str] = frozenset('見溪羣疑')
YING_ZU: FrozenSet[str] = frozenset('影曉匣云以')

# 廣韻韻目 -> 十六攝
YUN_TO_SHE: Dict[str, str] = {
    '東': '通', '冬': '通', '鍾': '通',
    '江': '江',
    '支': '止', '脂': '止', '之': '止', '微': '止',
    '魚': '遇', '虞': '遇', '模': '遇',
    '齊': '蟹', '祭': '蟹', '泰': '蟹', '佳': '蟹', '皆': '蟹',
    '夬': '蟹', '灰': '蟹', '咍': '蟹', '廢': '蟹',
    '眞': '臻', '真': '臻', '臻': '臻', '文': '臻', '欣': '臻',
    '殷': '臻', '魂': '臻', '痕': '臻',
    '元': '山', '寒': '山', '桓': '山', '刪': '山', '山': '山',
    '先': '山', '仙': '山',
    '蕭': '效', '宵': '效', '肴': '效', '豪': '效',
    '歌': '果', '戈': '果',
    '麻': '假',
    '陽': '宕', '唐': '宕',
    '庚': '梗', '耕': '梗', '清': '梗', '青': '梗',
    '蒸': '曾', '登': '曾',
    '尤': '流', '侯': '流', '幽': '流',
    '侵': '深',
    '覃': '咸', '談': '咸', '鹽': '咸', '添': '咸', '咸': '咸',
    '銜': '咸', '嚴': '咸', '凡': '咸',
}

# 脣音 C 類（輕脣化韻：東鍾微虞廢文元陽尤凡）
QINGCHUN_YUN: FrozenSet[str] = frozenset({'東', '鍾', '微', '虞', '廢', '文', '元', '陽', '尤', '凡'})

# 無開合標記時默認屬合口的韻目
DEFAULT_HE_YUN: FrozenSet[str] = frozenset({'東', '冬', '鍾', '虞', '模', '灰', '魂', '文', '桓', '戈', '凡'})

POS_RE = re.compile(rf'^([{MU_SET}])([開合]?)([一二三四])([ABC]?)(.+)([平上去入])$')


@dataclass(frozen=True)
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
        return self.yun in DEFAULT_HE_YUN

    @property
    def is_kai(self) -> bool:
        return not self.is_he

    @property
    def is_qingchun(self) -> bool:
        """幫組三等脣音 C 類（非敷奉微）。"""
        return self.mu in BANG_ZU and self.deng == '三' and (self.chongniu == 'C' or self.yun in QINGCHUN_YUN)

    @property
    def is_ru(self) -> bool:
        return self.sheng == '入'

    @property
    def is_qing(self) -> bool:
        return self.mu in QING_MU

    @property
    def is_quanzhuo(self) -> bool:
        return self.mu in QUANZHUO

    @property
    def is_cizhuo(self) -> bool:
        return self.mu in CIZHUO


def parse_mc_position(pos_str: str) -> Optional[MCPosition]:
    m = POS_RE.match(pos_str.strip())
    if not m:
        return None
    mu, hu, deng, cn, yun, sheng = m.groups()
    she = YUN_TO_SHE.get(yun, '')
    if not she:
        return None
    return MCPosition(pos_str, mu, hu, deng, cn, yun, sheng, she)


# ═══════════════════════════════════════════════════════════════════════
# 3. 声母推导（依据论文 3.2.1 / 3.4.1 / 3.5.1）
# ═══════════════════════════════════════════════════════════════════════

def derive_initial(p: MCPosition, colloquial: bool = False) -> str:
    mu, deng, she, yun = p.mu, p.deng, p.she, p.yun

    # 1. 幫組（全濁並母送氣 pʰ；三等輕脣化 f / v，白讀部分保留重脣 p/pʰ/m）
    if mu in BANG_ZU:
        if p.is_qingchun:
            if mu == '明':
                # 微母：論文 3.4.1 / 3.5.1 顯示 m(18字) 與 v(15字) 並存；
                # 東鍾尤多留 m，白讀微母歸 m，文讀歸 v
                if colloquial or yun in ('東', '鍾', '尤', '陽'):
                    return 'm'
                return 'v'
            # 非敷奉：東韻平上及少數白讀保留重脣，主流輕脣 f
            if not colloquial:
                return 'f'
            if yun in ('微', '廢') and mu in ('滂', '並'):
                return 'pʰ'
            return 'f'
        if mu == '幫':
            return 'p'
        if mu in ('滂', '並'):
            return 'pʰ'
        return 'm'

    # 2. 端組 & 來母（全濁定母送氣 tʰ；泥母三四等細音腭化 ȵ）
    if mu == '端':
        return 't'
    if mu in ('透', '定'):
        return 'tʰ'
    if mu == '泥':
        if deng in ('三', '四') and she in ('效', '咸', '山', '宕', '深'):
            return 'ȵ'
        return 'n'
    if mu == '來':
        return 'l'

    # 3. 知組 & 孃母（知精莊章合流為 ts / tsʰ；孃母細音 ȵ，梗曾江假效多 n）
    if mu == '知':
        return 'ts'
    if mu in ('徹', '澄'):
        return 'tsʰ'
    if mu == '孃':
        if she in ('梗', '曾', '假', '效', '江'):
            return 'n'
        return 'ȵ'

    # 4. 精組（心母 → 齒間清擦音 θ；邪母主流 θ，止通臻山部分平/去讀 tsʰ）
    if mu == '精':
        return 'ts'
    if mu in ('清', '從'):
        return 'tsʰ'
    if mu == '心':
        return 'θ'
    if mu == '邪':
        if (p.sheng == '平' and she in ('通', '臻', '流', '深', '止')) or (she == '止' and p.is_he) or (she == '假'):
            return 'tsʰ'
        return 'θ'

    # 5. 莊組（生俟 → 齒間清擦音 θ）
    if mu == '莊':
        return 'ts'
    if mu in ('初', '崇'):
        return 'tsʰ'
    if mu in ('生', '俟'):
        return 'θ'

    # 6. 章組 & 日母（書常船 → s；日母遇合三/通合三/山開三仙/臻合三/止開三平讀零聲母，餘 ȵ）
    if mu == '章':
        return 'ts'
    if mu == '昌':
        return 'tsʰ'
    if mu in ('常', '書', '船'):
        return 's'
    if mu == '日':
        if (
            (she == '遇' and p.is_he)
            or (she == '通' and p.is_he and not p.is_ru)
            or (she == '止' and p.is_kai and p.sheng == '平')
            or (she == '山' and p.is_kai and not p.is_ru)
            or (she == '臻' and p.is_he and not p.is_ru)
        ):
            return ''
        return 'ȵ'

    # 7. 見組（全濁羣母送氣 kʰ；疑母模韻/魚韻平上自成音節 ŋ̇，三四等 ȵ，一二等 ŋ）
    if mu == '見':
        return 'k'
    if mu in ('溪', '羣'):
        return 'kʰ'
    if mu == '疑':
        if yun == '模' or (yun == '魚' and p.sheng in ('平', '上')):
            return ''
        if deng in ('三', '四'):
            return 'ȵ'
        return 'ŋ'

    # 8. 影曉匣云以（論文 3.2.1 / 3.4.1 / 3.5.1 核心演變）
    if mu == '曉':
        # 曉母合口（除山合四先/梗合三等外）多讀 f；開口三四等及梗合三/山合四歸 s；開口一二等歸 h
        if p.is_he:
            if deng == '四' or (she == '梗' and deng == '三') or (she == '果' and deng == '三'):
                return 's'
            if deng in ('一', '二') or she in ('止', '遇', '臻', '山', '宕'):
                return 'f'
            return 's'
        if deng in ('三', '四'):
            return 's'
        return 'h'

    if mu == '匣':
        if p.is_he:
            # 匣合四（玄懸眩穴 → s；慧惠縣螢 → 零聲母，取主流 s）
            if deng == '四':
                return 's'
            # 匣合二假(划話)/山(還環幻滑)/宕(黃皇)/梗(橫獲) → v；其餘合口(和禍胡回會活紅洪) → f
            if she in ('宕', '梗') or (she == '山' and deng == '二') or (she == '假' and deng == '二'):
                return 'v'
            return 'f'
        # 匣開四（賢弦現嫌協刑形兮）→ s；開一二等 → h
        if deng == '四':
            return 's'
        return 'h'

    if mu == '影':
        # 影母合口一二等及止/宕/遇合一 → v；三四等山/臻/梗/通/開口 → 零聲母
        if p.is_he and (deng in ('一', '二') or she in ('止', '宕', '遇', '蟹')):
            return 'v'
        return ''

    if mu == '云':
        # 論文 3.5.1：云合三止/蟹/宕 → v（衛為位王往旺）；山/臻/遇/通/梗/流 → 零聲母（圓遠運于熊榮右）
        if p.is_he and she in ('止', '蟹', '宕'):
            return 'v'
        return ''

    if mu == '以':
        # 以母僅止合三少數(維惟唯)讀 v，餘全為零聲母
        if p.is_he and she == '止' and yun == '脂' and p.sheng == '平':
            return 'v'
        return ''

    return ''


# ═══════════════════════════════════════════════════════════════════════
# 4. 韵母推导（依据论文 3.2.2 / 3.4.2 / 3.5.2）
# ═══════════════════════════════════════════════════════════════════════

def _to_entering(rhy: str) -> str:
    if rhy == 'iun':
        return 'it'  # 論文 54 韻母無 iut（橘 kit / 屈 kʰut 由聲母合法化細分）
    if rhy.endswith('m'):
        return rhy[:-1] + 'p'
    if rhy.endswith('n'):
        return rhy[:-1] + 't'
    if rhy.endswith('ŋ'):
        return rhy[:-1] + 'k'
    return rhy


def derive_rhyme(p: MCPosition, ini: str, colloquial: bool = False) -> str:
    she, yun, deng, mu = p.she, p.yun, p.deng, p.mu
    is_ent = p.is_ru

    # 1. 通攝（合一東冬 → uŋ/uk；合三東鍾見影以日零聲母/k/kʰ → iuŋ/iuk，餘 uŋ/uk）
    if she == '通':
        if deng == '三' and mu in (JIAN_ZU | YING_ZU | {'日'}) and ini in ('k', 'kʰ', ''):
            rhy = 'iuŋ'
        else:
            rhy = 'uŋ'
        return _to_entering(rhy) if is_ent else rhy

    # 2. 江攝（莊組及並泥多 uŋ/uk，餘 ɔŋ/ɔk）
    if she == '江':
        if mu in ZHUANG_ZU or (is_ent and mu == '澄'):
            rhy = 'uŋ'
        else:
            rhy = 'ɔŋ'
        return _to_entering(rhy) if is_ent else rhy

    # 3. 止攝
    if she == '止':
        if mu in BANG_ZU and yun == '微':
            return 'ui'
        if p.is_kai:
            # 精組支脂之 & 莊組脂之（齒間/舌尖前音）→ ɿ
            if mu in (JING_ZU | ZHUANG_ZU) and ini in ('ts', 'tsʰ', 'θ'):
                return 'ɿ'
            return 'i'
        else:
            # 合口三等 → ui（零聲母合三部分 iui：蕊穗）
            if ini == '' and mu in ('日', '邪'):
                return 'iui'
            return 'ui'

    # 4. 遇攝
    if she == '遇':
        if mu == '疑' and (yun == '模' or (yun == '魚' and p.sheng in ('平', '上'))):
            return 'ŋ̇'
        if yun == '模':
            if mu in JING_ZU:
                return 'ɿ'  # 論文 3.4.2：精組遇合一模 → ɿ（祖租蘇醋素組訴）
            return 'u'
        if yun == '虞':
            # 非組、知組、生母、章組 → u；精組、日母、見系 → i
            if mu in (BANG_ZU | ZHI_ZU | ZHANG_ZU - {'日'} | ZHUANG_ZU) or ini in ('f', 'v'):
                return 'u'
            return 'i'
        # 魚韻：莊組 → ɔ（阻楚所梳初鋤）；知章組 → u（豬除煮暑書）；來精日見系 → i
        if mu in ZHUANG_ZU:
            return 'ɔ'
        if mu in (ZHI_ZU | (ZHANG_ZU - {'日'})):
            return 'u'
        return 'i'

    # 5. 蟹攝
    if she == '蟹':
        if deng == '一':
            if yun == '咍':
                # 論文 3.2.2 & 3.4.2：端系/匣/影多 ai，見組/來母/白讀多 ɔi
                if not colloquial and mu in (DUAN_ZU - {'來'} | JING_ZU):
                    return 'ai'
                return 'ɔi'
            if yun == '灰':
                if mu in ('見', '溪', '匣', '影', '端') and ini in ('k', 'kʰ', 'f', 'v', 't'):
                    return 'ɔi' if colloquial else 'ui'
                return 'ui'
            # 泰韻：開一幫組 ui（貝沛）、端系 ai（帶太泰奈蔡）、見系 ɔi（蓋艾害藹）；合一 ui（疑母外 ɔi）
            if p.is_kai:
                if mu in BANG_ZU:
                    return 'ui'
                if mu in (JIAN_ZU | YING_ZU):
                    return 'ɔi'
                return 'ai'
            return 'ɔi' if mu == '疑' else 'ui'
        if deng == '二':
            # 皆佳夬開合皆主流 ai（佳合二見匣部分 a）
            if colloquial and yun == '佳' and p.is_he and mu in ('見', '匣', '影'):
                return 'a'
            return 'ai'
        if deng == '三':
            if p.is_he or yun == '廢':
                if ini == '' and mu == '以':
                    return 'iui'
                if colloquial and mu in ('心', '書', '奉'):
                    return 'ɔi'
                return 'ui'
            if colloquial and mu in ('來', '章'):
                return 'ɛ'
            return 'i'
        # 四等齊韻
        if p.is_he:
            return 'iui' if ini == '' else 'ui'
        if colloquial and mu in ('端', '透', '定', '泥', '來', '見', '溪', '匣'):
            return 'ai'
        return 'i'

    # 6. 臻攝
    if she == '臻':
        if deng == '一':
            rhy = 'ɛn' if yun == '痕' else 'un'
        else:
            if yun == '文' and mu in BANG_ZU:
                rhy = 'un'
            elif p.is_kai:
                rhy = 'in'
            else:
                if mu in (JIAN_ZU | YING_ZU) and ini in ('k', 'kʰ', ''):
                    rhy = 'iun'
                else:
                    rhy = 'un'
        return _to_entering(rhy) if is_ent else rhy

    # 7. 山攝（注意 tshet-uinh 將桓韻記為「寒合一」）
    if she == '山':
        if deng == '一':
            if p.is_kai and yun == '寒':
                # 論文 3.4.2：端系寒韻 an/at（丹難懶散贊/達辣擦撒），見系 ɔn/ɔt（干看漢安/割渴葛）
                rhy = 'ɔn' if mu in (JIAN_ZU | YING_ZU) else 'an'
            else:
                # 桓韻（寒合一）：幫組 an/at（搬半滿盤/潑抹），見曉入聲 at（括闊活），其餘 ɔn/ɔt
                if mu in BANG_ZU or (is_ent and mu in (JIAN_ZU | YING_ZU)):
                    rhy = 'an'
                else:
                    rhy = 'ɔn'
        elif deng == '二':
            if p.is_he and mu in ZHUANG_ZU:
                rhy = 'ɔn'  # 閂纂刷
            else:
                rhy = 'an'
        else:
            # 三四等仙元先
            if yun == '元' and mu in BANG_ZU:
                rhy = 'an'  # 反翻煩晚萬飯 / 發伐罰襪
            elif p.is_he and mu in (ZHI_ZU | ZHUANG_ZU | ZHANG_ZU | {'從'}):
                rhy = 'ɔn'  # 專川船傳轉全軟串 / 拙說
            elif ini == '' and mu in (YING_ZU | {'日', '疑'}):
                rhy = 'iɛn'  # 煙燕延焉圓院遠袁 / 悅閱越粵
            else:
                rhy = 'ɛn'
        return _to_entering(rhy) if is_ent else rhy

    # 8. 效攝（一二等 & 知章日曉三等 → au；幫來精見影三等 & 四等蕭 → iau）
    if she == '效':
        if deng in ('一', '二'):
            return 'au'
        if yun == '宵' and mu in (ZHI_ZU | ZHUANG_ZU | ZHANG_ZU | {'曉'}):
            return 'au'
        return 'iau'

    # 9. 果攝（開三戈茄 → iɔ，其餘 → ɔ）
    if she == '果':
        if deng == '三' and p.is_kai and ini in ('k', 'kʰ'):
            return 'iɔ'
        return 'ɔ'

    # 10. 假攝（開三麻精組/以母 → ia，知章日及二等 → a）
    if she == '假':
        if deng == '三' and mu in (JING_ZU | YING_ZU):
            return 'ia'
        return 'a'

    # 11. 宕攝（一等、合三及開三泥知章日曉 → ɔŋ/ɔk；開三來精見影 → iɔŋ/iɔk）
    if she == '宕':
        if deng == '三' and p.is_kai and mu in (JING_ZU | JIAN_ZU | YING_ZU | {'來'}) and ini not in ('s', 'ȵ', 'f', 'v'):
            rhy = 'iɔŋ'
        else:
            rhy = 'ɔŋ'
        return _to_entering(rhy) if is_ent else rhy

    # 12. 梗攝（文白分化核心！論文 3.2.2 / 3.4.2 / 3.5.2）
    if she == '梗':
        if deng == '二':
            if not colloquial and yun == '耕' and not is_ent and mu in (BANG_ZU | {'影'}):
                return 'in'  # 論文 3.4.2：幫組/影組梗開二耕文讀 in（萌浜鶯櫻鸚）
            return 'ak' if is_ent else 'aŋ'
        # 三四等
        if p.is_he:
            if not is_ent and mu in (JIAN_ZU | YING_ZU) and ini in ('k', 'kʰ', ''):
                return 'iun'
            if not is_ent and ini == 's':
                return 'uŋ'  # 兄
            return 'it' if is_ent else 'in'
        if colloquial:
            # 白讀：端組四等 & 知章三等 → aŋ/ak（頂釘聽零正聲城石赤尺）；
            # 幫來精見影三四等 → iaŋ/iak（丙柄病名淨晴井嶺請輕姓瓶青醒壁劈踢錫）
            if mu in (ZHI_ZU | ZHANG_ZU | ZHUANG_ZU | {'端', '透', '定'}):
                return 'ak' if is_ent else 'aŋ'
            return 'iak' if is_ent else 'iaŋ'
        # 文讀：三四等主流前化為 in/it
        return 'it' if is_ent else 'in'

    # 13. 曾攝（開一登 → ɛn/ɛt；合一登 → uŋ/ɛt；開三蒸 → in/it，莊組入聲 ɛt）
    if she == '曾':
        if deng == '一':
            if p.is_he:
                return 'ɛt' if is_ent else 'uŋ'
            rhy = 'ɛn'
        else:
            if is_ent and mu in ZHUANG_ZU:
                return 'ɛt'  # 測側色
            rhy = 'in'
        return _to_entering(rhy) if is_ent else rhy

    # 14. 流攝（開一侯 → ɛu；開三尤幫組/莊組 → ɛu（非敷奉部分 u），餘 iu；幽 → iu）
    if she == '流':
        if yun == '侯':
            return 'ɛu'
        if yun == '尤' and (mu in BANG_ZU or mu in ZHUANG_ZU):
            if mu in ('非', '敷', '奉') or (mu in BANG_ZU and ini == 'f' and p.sheng == '去'):
                return 'u'
            return 'ɛu'
        return 'iu'

    # 15. 深攝（開三侵 → im/ip；生母少數 ɛm）
    if she == '深':
        rhy = 'im'
        return _to_entering(rhy) if is_ent else rhy

    # 16. 咸攝（一二等 → am/ap；合三凡輕脣異化 → an/at；三四等端泥精見影 → iam/iap，知章日曉匣疑 → am/ap）
    if she == '咸':
        if yun == '凡' and mu in BANG_ZU:
            return 'at' if is_ent else 'an'
        if deng in ('一', '二'):
            rhy = 'am'
        elif mu in (ZHI_ZU | ZHUANG_ZU | ZHANG_ZU | {'曉', '匣', '疑', '泥'}):
            rhy = 'am'
        else:
            rhy = 'iam'
        return _to_entering(rhy) if is_ent else rhy

    return 'a'


# ═══════════════════════════════════════════════════════════════════════
# 5. 声调推导（依据论文 3.2.3 / 3.4.3 / 3.5.3）
# ═══════════════════════════════════════════════════════════════════════

def derive_tone(p: MCPosition, cizhuo_shang_to_yinping: bool = True) -> str:
    sheng, mu = p.sheng, p.mu
    if sheng == '平':
        return '335' if mu in QING_MU else '13'
    if sheng == '上':
        if mu in QUANZHUO:
            return '53'  # 全濁上歸去
        if mu in CIZHUO and cizhuo_shang_to_yinping:
            return '335'  # 高峰特色：相當一批次濁上歸陰平（語魯武馬晚敏軟暖買野冷尾）
        return '21'      # 清上、次濁上主流歸上聲
    if sheng == '去':
        return '53'      # 陰陽去合併
    if sheng == '入':
        return '22' if mu in QING_MU else '55'  # 清入陰入 22，全濁/次濁入陽入 55
    return '335'


# ═══════════════════════════════════════════════════════════════════════
# 6. 音系配合合法化（严格依据论文 3.3 声韵调配合表 1–8 的 9 条音系制约）
# ═══════════════════════════════════════════════════════════════════════

def postprocess_syllable(ini: str, rhy: str, tone: str) -> Tuple[str, str, str]:
    # 1. 聲化鼻音 ŋ̇ 僅零聲母（或 h）自成音節
    if rhy == 'ŋ̇':
        return ('', 'ŋ̇', tone)

    # 2. 脣音異化：p/pʰ/m/f/v 不拼 -m / -p 韻尾（全部前化為 -n / -t）
    if ini in ('p', 'pʰ', 'm', 'f', 'v'):
        if rhy.endswith('m'):
            rhy = rhy[:-1] + 'n'
        elif rhy.endswith('p'):
            rhy = rhy[:-1] + 't'

    # 3. 舌面鼻音 ȵ 自帶腭化，不保留 -i- 介音（僅保留 i/im/in/ip/it/iu）
    if ini == 'ȵ' and rhy.startswith('i') and rhy not in ('i', 'im', 'in', 'ip', 'it', 'iu'):
        rhy = rhy[1:]

    # 4. s 不帶 -i- 介音拼 a/ɛ/ɔ/au/am/ap/an/at/aŋ/ɔŋ/ɔk/un/uŋ/uk（唯 i/im/in/ip/it/iu/iak 合法）
    if ini == 's' and rhy.startswith('i') and rhy not in ('i', 'im', 'in', 'ip', 'it', 'iu', 'iak'):
        rhy = rhy[1:]

    # 5. iɛn / iɛt / iui / iɛ / iat 僅零聲母出現，其餘聲母去 i 介音
    if ini != '' and rhy in ('iɛn', 'iɛt', 'iui', 'iɛ', 'iat'):
        rhy = rhy[1:]

    # 6. iun / iuŋ / iuk 僅見組 (k/kʰ) 與零聲母出現，其餘聲母去 i 介音
    if ini not in ('', 'k', 'kʰ') and rhy in ('iun', 'iuŋ', 'iuk'):
        rhy = rhy[1:]

    # 7. 洪音專聲母 f / v / h / ŋ 不拼細音 i-（v/f + i → ui；其餘去 i 介音）
    if ini in ('f', 'v', 'h', 'ŋ'):
        if rhy == 'i':
            rhy = 'ui' if ini in ('f', 'v') else 'ɛ'
        elif rhy == 'in':
            rhy = 'un' if ini in ('f', 'v') else 'ɛn'
        elif rhy == 'it' and ini in ('h', 'ŋ'):
            rhy = 'ɛt'
        elif rhy.startswith('i'):
            rhy = rhy[1:]

    # 8. 舌尖元音 ɿ 僅限 ts / tsʰ / θ
    if rhy == 'ɿ' and ini not in ('ts', 'tsʰ', 'θ'):
        rhy = 'i'

    # 9. p / pʰ / m / tʰ / n 不拼 iɔŋ / iɔk；p/pʰ 不拼 ɛu（剖 → pʰau）；ȵ 不拼 u；零聲母 ui → iui
    if ini in ('p', 'pʰ', 'm') and rhy in ('iɔŋ', 'iɔk', 'ia'):
        if rhy != 'ia' or ini != 'm':
            rhy = rhy[1:]
    if ini in ('p', 'pʰ') and rhy == 'ɛu':
        rhy = 'au'
    if ini == 'ȵ' and rhy == 'u':
        rhy = 'i'
    if ini == '' and rhy == 'ui':
        rhy = 'iui'
    if ini == 'v' and rhy in ('uŋ', 'uk'):
        ini = ''
        rhy = 'i' + rhy

    return (ini, rhy, tone)


def derive_gaofeng_ipa(
    pos_str: str,
    colloquial: bool = False,
    cizhuo_shang_to_yinping: bool = True,
) -> Optional[Tuple[str, str, str]]:
    """从《廣韻》音韻地位描述推导高峰客家话 IPA (声母, 韵母, 调值)。"""
    p = parse_mc_position(pos_str)
    if not p:
        return None
    ini = derive_initial(p, colloquial=colloquial)
    rhy = derive_rhyme(p, ini, colloquial=colloquial)
    tone = derive_tone(p, cizhuo_shang_to_yinping=cizhuo_shang_to_yinping)
    return postprocess_syllable(ini, rhy, tone)


def derive_all_layers(pos_str: str) -> List[Tuple[str, str, str]]:
    """返回去重后的文读 + 白读候选 IPA 列表（首位为文读主流）。"""
    lit = derive_gaofeng_ipa(pos_str, colloquial=False)
    if not lit:
        return []
    out = [lit]
    col = derive_gaofeng_ipa(pos_str, colloquial=True)
    if col and col not in out:
        out.append(col)
    return out


# ═══════════════════════════════════════════════════════════════════════
# 7. IPA <-> 高峰客语拼音转换（兼容论文原版 w 与 Hkrime 归并 u）
# ═══════════════════════════════════════════════════════════════════════

IPA_INIT_TO_PY: Dict[str, str] = {
    'p': 'b', 'pʰ': 'p', 'm': 'm', 'f': 'f', 'v': 'v',
    't': 'd', 'tʰ': 't', 'n': 'n', 'θ': 'th', 'l': 'l',
    'ts': 'z', 'tsʰ': 'c', 'ȵ': 'nz', 's': 's',
    'k': 'g', 'kʰ': 'k', 'ŋ': 'ng', 'h': 'h', '': '',
}

TONE_OPEN_TO_NUM: Dict[str, str] = {'335': '1', '13': '2', '21': '3', '53': '4'}
TONE_ENT_TO_NUM: Dict[str, str] = {'22': '1', '55': '2'}


def ipa_to_gaofeng_pinyin(
    ini: str,
    rhy: str,
    tone: str,
    with_tone: bool = True,
    merge_w_to_u: bool = False,
) -> str:
    """
    按照《高峰客语音韵系统及拼音方案等绍介》与 hkrime 规范，
    将高峰客家话 IPA (声母, 韵母, 调值) 转为高峰客语拼音。
    - merge_w_to_u=False：论文原版，ɿ 记作 w（如 zw/cw/thw）
    - merge_w_to_u=True ：hkrime 输入法标准集，ɿ 并入 u（如 zu/cu/thu）
    """
    if tone == '0' and rhy in ('ṃ', 'ṇ', 'ŋ̇', 'n', 'm', 'ŋ'):
        return 'r'

    if rhy == 'ŋ̇':
        t = TONE_OPEN_TO_NUM.get(tone, '') if with_tone else ''
        return 'ngh' + t

    w_glyph = 'u' if merge_w_to_u else 'w'
    py_rhy = (
        rhy.replace('ɿ', w_glyph)
        .replace('ɛ', 'e')
        .replace('ɔ', 'o')
        .replace('ŋ', 'ng')
    )

    if ini == '':
        if py_rhy.startswith('i'):
            if py_rhy in ('i', 'in', 'im', 'it', 'ip', 'iu', 'ik'):
                py_seg = 'j' + py_rhy
            else:
                py_seg = 'j' + py_rhy[1:]
        else:
            py_seg = 'q' + py_rhy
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


# ═══════════════════════════════════════════════════════════════════════
# 8. 基准验证（对照论文 3.6 同音字汇 & 3.3 合法音节矩阵）
# ═══════════════════════════════════════════════════════════════════════

def benchmark() -> None:
    import sys
    sys.path.insert(0, '/home/hazukie/.gemini/antigravity-cli/brain/b471d86f-2c1d-4ccf-899a-6546b308b564/scratch/ch4')
    import build_ch46 as b

    D = '/home/hazukie/.gemini/antigravity-cli/brain/b471d86f-2c1d-4ccf-899a-6546b308b564/scratch/deriver'
    t2s = {}
    with open(f'{D}/TSCharacters.txt', encoding='utf-8') as f:
        for line in f:
            parts = line.strip().split('\t')
            if len(parts) == 2:
                t2s[parts[0]] = parts[1].split(' ')[0]

    char_map, _, _ = b.load_syllabary()
    with open(f'{D}/廣韻.csv', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))

    gy_lit: Dict[str, Set[Tuple[str, str, str]]] = {}
    gy_both: Dict[str, Set[Tuple[str, str, str]]] = {}
    legal_total = 0
    legal_hits = 0

    for r in rows:
        pos = r['音韻地位']
        lit = derive_gaofeng_ipa(pos, colloquial=False)
        if not lit:
            continue
        legal_total += 1
        if is_legal_syllable(lit[0], lit[1]):
            legal_hits += 1

        tc = r['字頭']
        sc = t2s.get(tc, tc)
        ch = sc if sc in char_map else (tc if tc in char_map else None)
        if not ch:
            continue
        gy_lit.setdefault(ch, set()).add(lit)
        for cand in derive_all_layers(pos):
            gy_both.setdefault(ch, set()).add(cand)

    def _report(label: str, pred_map: Dict[str, Set[Tuple[str, str, str]]]) -> None:
        tot = hit_ini = hit_rhy = hit_tone = hit_all = 0
        for ch, preds in pred_map.items():
            truth = char_map[ch]
            tot += 1
            if any(p[0] == t[0] for p in preds for t in truth):
                hit_ini += 1
            if any(p[1] == t[1] for p in preds for t in truth):
                hit_rhy += 1
            if any(p[2] == t[2] for p in preds for t in truth):
                hit_tone += 1
            if preds & truth:
                hit_all += 1
        print(f'[{label}] Benchmark on {tot} unique chars in Thesis 3.6 同音字汇:')
        print(f'  Initial accuracy : {hit_ini}/{tot} ({hit_ini/tot*100:.1f}%)')
        print(f'  Rhyme accuracy   : {hit_rhy}/{tot} ({hit_rhy/tot*100:.1f}%)')
        print(f'  Tone accuracy    : {hit_tone}/{tot} ({hit_tone/tot*100:.1f}%)')
        print(f'  Exact full match : {hit_all}/{tot} ({hit_all/tot*100:.1f}%)')

    print(f'Phonotactic legality across all {legal_total} Guangyun entries: '
          f'{legal_hits}/{legal_total} ({legal_hits/legal_total*100:.2f}%)')
    _report('Single-layer 文读主流', gy_lit)
    _report('Dual-layer 文白并列', gy_both)


if __name__ == '__main__':
    benchmark()
