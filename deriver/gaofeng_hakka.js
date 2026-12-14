/* 推導廣西玉林市興業縣高峰鎮客家話（Gaofeng Hakka）
 *
 * 嚴格依據《玉林市高峰鎮客家方言研究》(論文.tex) 第三章（3.1–3.5）編寫：
 *   - 聲母 19 個（含零聲母 ∅）：p pʰ m f v t tʰ n θ l ts tsʰ ȵ s k kʰ ŋ h ∅
 *     （遇細音 i- 時 ts/tsʰ/s 顎化為 tɕ/tɕʰ/ɕ）
 *   - 韻母 54 個（含聲化鼻音 ŋ̇）：完整保留 -m -n -ŋ 與 -p -t -k 韻尾，無撮口呼
 *   - 聲調 6 個：陰平 335、陽平 13、上聲 21、去聲 53、陰入 22(2)、陽入 55(5)
 *   - 配合制約：嚴格執行論文 3.3 聲韻調配合表（表一～表八）之音系合法化規則
 *
 * 本腳本遵循 nk2028/tshet-uinh-deriver 規範，可直接貼入在線推導器使用：
 *   https://nk2028.shn.hk/tshet-uinh-deriver/
 * 與同目錄 `gaofeng_deriver.py` 保持 100% 規則同步。
 */

/** @type { 音韻地位['屬於'] } */
const is = (...x) => 音韻地位.屬於(...x);
/** @type { 音韻地位['判斷'] } */
const when = (...x) => 音韻地位.判斷(...x);

// 推導選項（nk2028/tshet-uinh-deriver 介面配置）
if (!音韻地位) return [
  ['文白讀', [1, '僅文讀', '僅白讀', '文上白下']],
  ['記音方式', [1, '國際音標 (IPA)', '高峰客語拼音（論文原版 w）', '高峰客語拼音（Hkrime 歸併 u）']],
  ['顎化標記', [1, '音位記法 (ts tsʰ s)', '語音記法 (tɕ tɕʰ ɕ)'], { hidden: 選項.記音方式 !== '國際音標 (IPA)' }],
  ['標調方式', [1, '調值上標 (³³⁵)', '調值數字 (335)', '數字調號 (1-4)', '折線調值 (˧˧˥)']],
  ['次濁上聲歸類\n高峰話次濁上歸陰平比例高於上聲（46.5% vs 39.5%）', [1, '歸陰平 (335)', '歸上聲 (21)']],
];

// ─── 1. 聲母規則（論文 3.2.1 / 3.4.1 / 3.5.1）────────────────────────

function 聲母規則(白讀) {
  return when([
    // 1. 幫組（全濁並母送氣 pʰ；脣音 C 類輕脣化 f / v，微母白讀及東鍾尤陽歸 m）
    ['明母 脣音C類', 白讀 || is('東鍾尤陽韻') ? 'm' : 'v'],
    ['幫滂並母 脣音C類', 白讀 && is('滂並母 微廢韻') ? 'pʰ' : 'f'],
    ['幫母', 'p'],
    ['滂並母', 'pʰ'],
    ['明母', 'm'],

    // 2. 端組與來母（泥母三四等細音腭化 ȵ）
    ['端母', 't'],
    ['透定母', 'tʰ'],
    ['泥母 三四等 (效咸山宕深攝)', 'ȵ'],
    ['泥母', 'n'],
    ['來母', 'l'],

    // 3. 知組與孃母（知精莊章合流為 ts / tsʰ）
    ['知母', 'ts'],
    ['徹澄母', 'tsʰ'],
    ['孃母 (梗曾假效江攝)', 'n'],
    ['孃母', 'ȵ'],

    // 4. 精組（心母 → 齒間清擦音 θ；邪母主流 θ，平聲通臻流深及假攝讀 tsʰ）
    ['精母', 'ts'],
    ['清從母', 'tsʰ'],
    ['心母', 'θ'],
    ['邪母 (平聲 (通臻流深止攝) 或 止攝 合口 或 假攝)', 'tsʰ'],
    ['邪母', 'θ'],

    // 5. 莊組（生俟 → 齒間清擦音 θ）
    ['莊母', 'ts'],
    ['初崇母', 'tsʰ'],
    ['生俟母', 'θ'],

    // 6. 章組與日母（書常船 → s；日母遇合三/通合三舒/止開三平/山開三舒/臻合三舒 → 零聲母，餘 ȵ）
    ['章母', 'ts'],
    ['昌母', 'tsʰ'],
    ['常書船母', 's'],
    ['日母 (遇攝 合口 或 通攝 合口 舒聲 或 止攝 開口 平聲 或 山攝 開口 舒聲 或 臻攝 合口 舒聲)', ''],
    ['日母', 'ȵ'],

    // 7. 見組（疑母模韻及魚韻平上自成音節 ŋ̇；三四等 ȵ；一二等 ŋ）
    ['見母', 'k'],
    ['溪羣母', 'kʰ'],
    ['疑母 (模韻 或 魚韻 平上聲)', ''],
    ['疑母 三四等', 'ȵ'],
    ['疑母', 'ŋ'],

    // 8. 影曉匣云以（高峰核心音變：曉開三四/匣開合四 → s；曉匣合口 → f/v；影云合口 → v/∅）
    ['曉母 合口 (四等 或 梗果攝 三等)', 's'],
    ['曉母 合口 (一二等 或 止遇臻山宕攝)', 'f'],
    ['曉母 三四等', 's'],
    ['曉母', 'h'],

    ['匣母 四等', 's'],
    ['匣母 合口 (宕梗攝 或 山假攝 二等)', 'v'],
    ['匣母 合口', 'f'],
    ['匣母', 'h'],

    ['影母 合口 (一二等 或 止宕遇蟹攝)', 'v'],
    ['影母', ''],

    ['云母 合口 (止蟹宕攝)', 'v'],
    ['云母', ''],

    ['以母 止攝 合口 脂韻 平聲', 'v'],
    ['以母', ''],
  ], '無聲母規則');
}

// ─── 2. 韻母規則（論文 3.2.2 / 3.4.2 / 3.5.2）────────────────────────

function 轉入聲(rhy) {
  if (rhy === 'iun') return 'it'; // 論文 54 韻母無 iut
  if (rhy.endsWith('m')) return rhy.slice(0, -1) + 'p';
  if (rhy.endsWith('n')) return rhy.slice(0, -1) + 't';
  if (rhy.endsWith('ŋ')) return rhy.slice(0, -1) + 'k';
  return rhy;
}

function 韻母規則(ini, 白讀) {
  const 入聲 = is('入聲');

  // 1. 通攝
  if (is('通攝')) {
    const rhy = (is('三等 (見影組 或 日母)') && ['k', 'kʰ', ''].includes(ini)) ? 'iuŋ' : 'uŋ';
    return 入聲 ? 轉入聲(rhy) : rhy;
  }

  // 2. 江攝
  if (is('江攝')) {
    const rhy = (is('莊組') || (入聲 && is('澄母'))) ? 'uŋ' : 'ɔŋ';
    return 入聲 ? 轉入聲(rhy) : rhy;
  }

  // 3. 止攝
  if (is('止攝')) {
    if (is('幫組 微韻')) return 'ui';
    if (is('開口')) {
      if (is('精莊組') && ['ts', 'tsʰ', 'θ'].includes(ini)) return 'ɿ';
      return 'i';
    }
    if (ini === '' && is('日邪母')) return 'iui';
    return 'ui';
  }

  // 4. 遇攝
  if (is('遇攝')) {
    if (is('疑母 (模韻 或 魚韻 平上聲)')) return 'ŋ̇';
    if (is('模韻')) return is('精組') ? 'ɿ' : 'u';
    if (is('虞韻')) {
      if (is('幫組 或 知組 或 莊組 或 章昌常書船母') || ['f', 'v'].includes(ini)) return 'u';
      return 'i';
    }
    // 魚韻
    if (is('莊組')) return 'ɔ';
    if (is('知組 或 章昌常書船母')) return 'u';
    return 'i';
  }

  // 5. 蟹攝
  if (is('蟹攝')) {
    if (is('一等')) {
      if (is('咍韻')) {
        if (!白讀 && is('端透定泥母 或 精組')) return 'ai';
        return 'ɔi';
      }
      if (is('灰韻')) {
        if (is('見溪匣影端母') && ['k', 'kʰ', 'f', 'v', 't'].includes(ini)) {
          return 白讀 ? 'ɔi' : 'ui';
        }
        return 'ui';
      }
      // 泰韻
      if (is('開口')) {
        if (is('幫組')) return 'ui';
        if (is('見影組')) return 'ɔi';
        return 'ai';
      }
      return is('疑母') ? 'ɔi' : 'ui';
    }
    if (is('二等')) {
      if (白讀 && is('佳韻 合口 見匣影母')) return 'a';
      return 'ai';
    }
    if (is('三等')) {
      if (is('合口 或 廢韻')) {
        if (ini === '' && is('以母')) return 'iui';
        if (白讀 && is('心書奉母')) return 'ɔi';
        return 'ui';
      }
      if (白讀 && is('來章母')) return 'ɛ';
      return 'i';
    }
    // 四等齊韻
    if (is('合口')) return ini === '' ? 'iui' : 'ui';
    if (白讀 && is('端透定泥來見溪匣母')) return 'ai';
    return 'i';
  }

  // 6. 臻攝
  if (is('臻攝')) {
    let rhy;
    if (is('一等')) {
      rhy = is('痕韻') ? 'ɛn' : 'un';
    } else if (is('文韻 幫組')) {
      rhy = 'un';
    } else if (is('開口')) {
      rhy = 'in';
    } else {
      rhy = (is('見影組') && ['k', 'kʰ', ''].includes(ini)) ? 'iun' : 'un';
    }
    return 入聲 ? 轉入聲(rhy) : rhy;
  }

  // 7. 山攝
  if (is('山攝')) {
    let rhy;
    if (is('一等')) {
      if (is('開口 寒韻')) {
        rhy = is('見影組') ? 'ɔn' : 'an';
      } else {
        // 桓韻（tshet-uinh 記為 寒合一）
        rhy = (is('幫組') || (入聲 && is('見影組'))) ? 'an' : 'ɔn';
      }
    } else if (is('二等')) {
      rhy = (is('合口 莊組')) ? 'ɔn' : 'an';
    } else {
      if (is('元韻 幫組')) {
        rhy = 'an';
      } else if (is('合口 (知莊章組 或 從母)')) {
        rhy = 'ɔn';
      } else if (ini === '' && is('影組 或 日疑母')) {
        rhy = 'iɛn';
      } else {
        rhy = 'ɛn';
      }
    }
    return 入聲 ? 轉入聲(rhy) : rhy;
  }

  // 8. 效攝
  if (is('效攝')) {
    if (is('一二等')) return 'au';
    if (is('宵韻 (知莊章組 或 曉母)')) return 'au';
    return 'iau';
  }

  // 9. 果攝
  if (is('果攝')) {
    if (is('三等 開口') && ['k', 'kʰ'].includes(ini)) return 'iɔ';
    return 'ɔ';
  }

  // 10. 假攝
  if (is('假攝')) {
    if (is('三等 (精組 或 影組)')) return 'ia';
    return 'a';
  }

  // 11. 宕攝
  if (is('宕攝')) {
    const rhy = (is('三等 開口 (精見影組 或 來母)') && !['s', 'ȵ', 'f', 'v'].includes(ini))
      ? 'iɔŋ'
      : 'ɔŋ';
    return 入聲 ? 轉入聲(rhy) : rhy;
  }

  // 12. 梗攝（文白分化核心）
  if (is('梗攝')) {
    if (is('二等')) {
      if (!白讀 && !入聲 && is('耕韻 (幫組 或 影母)')) return 'in';
      return 入聲 ? 'ak' : 'aŋ';
    }
    if (is('合口')) {
      if (!入聲 && is('見影組') && ['k', 'kʰ', ''].includes(ini)) return 'iun';
      if (!入聲 && ini === 's') return 'uŋ';
      return 入聲 ? 'it' : 'in';
    }
    if (白讀) {
      if (is('知莊章組 或 端透定母')) return 入聲 ? 'ak' : 'aŋ';
      return 入聲 ? 'iak' : 'iaŋ';
    }
    return 入聲 ? 'it' : 'in';
  }

  // 13. 曾攝
  if (is('曾攝')) {
    if (is('一等')) {
      if (is('合口')) return 入聲 ? 'ɛt' : 'uŋ';
      return 入聲 ? 'ɛt' : 'ɛn';
    }
    if (入聲 && is('莊組')) return 'ɛt';
    return 入聲 ? 'it' : 'in';
  }

  // 14. 流攝
  if (is('流攝')) {
    if (is('侯韻')) return 'ɛu';
    if (is('尤韻 (幫組 或 莊組)')) {
      if (is('幫組 去聲') && ini === 'f') return 'u';
      return 'ɛu';
    }
    return 'iu';
  }

  // 15. 深攝
  if (is('深攝')) {
    return 入聲 ? 'ip' : 'im';
  }

  // 16. 咸攝
  if (is('咸攝')) {
    if (is('凡韻 幫組')) return 入聲 ? 'at' : 'an';
    if (is('一二等')) return 入聲 ? 'ap' : 'am';
    if (is('知莊章組 或 曉匣疑泥母')) return 入聲 ? 'ap' : 'am';
    return 入聲 ? 'iap' : 'iam';
  }

  return 'a';
}

// ─── 3. 聲調規則（論文 3.2.3 / 3.4.3 / 3.5.3）────────────────────────

function 聲調規則() {
  const 次濁上歸陰平 = 選項.次濁上聲歸類 === '歸陰平 (335)';
  return when([
    ['平聲 清音', '335'],
    ['平聲 濁音', '13'],
    ['上聲 全濁', '53'],
    ['上聲 次濁', 次濁上歸陰平 ? '335' : '21'],
    ['上聲 清音', '21'],
    ['去聲', '53'],
    ['入聲 清音', '22'],
    ['入聲 濁音', '55'],
  ], '335');
}

// ─── 4. 音系合法化（論文 3.3 聲韻調配合表 1–8 之 9 條制約）──────────

function 音系合法化(ini, rhy, tone) {
  if (rhy === 'ŋ̇') return ['', 'ŋ̇', tone];

  // 脣音異化：p/pʰ/m/f/v 不拼 -m / -p
  if (['p', 'pʰ', 'm', 'f', 'v'].includes(ini)) {
    if (rhy.endsWith('m')) rhy = rhy.slice(0, -1) + 'n';
    else if (rhy.endsWith('p')) rhy = rhy.slice(0, -1) + 't';
  }

  // ȵ 自帶腭化，不保留 -i- 介音
  if (ini === 'ȵ' && rhy.startsWith('i') && !['i', 'im', 'in', 'ip', 'it', 'iu'].includes(rhy)) {
    rhy = rhy.slice(1);
  }

  // s 不帶 -i- 介音（唯 i/im/in/ip/it/iu/iak 合法）
  if (ini === 's' && rhy.startsWith('i') && !['i', 'im', 'in', 'ip', 'it', 'iu', 'iak'].includes(rhy)) {
    rhy = rhy.slice(1);
  }

  // iɛn / iɛt / iui / iɛ / iat 僅零聲母出現
  if (ini !== '' && ['iɛn', 'iɛt', 'iui', 'iɛ', 'iat'].includes(rhy)) {
    rhy = rhy.slice(1);
  }

  // iun / iuŋ / iuk 僅見組與零聲母出現
  if (!['', 'k', 'kʰ'].includes(ini) && ['iun', 'iuŋ', 'iuk'].includes(rhy)) {
    rhy = rhy.slice(1);
  }

  // 洪音專聲母 f / v / h / ŋ 不拼細音 i-
  if (['f', 'v', 'h', 'ŋ'].includes(ini)) {
    if (rhy === 'i') rhy = ['f', 'v'].includes(ini) ? 'ui' : 'ɛ';
    else if (rhy === 'in') rhy = ['f', 'v'].includes(ini) ? 'un' : 'ɛn';
    else if (rhy === 'it' && ['h', 'ŋ'].includes(ini)) rhy = 'ɛt';
    else if (rhy.startsWith('i')) rhy = rhy.slice(1);
  }

  // 舌尖元音 ɿ 僅限 ts / tsʰ / θ
  if (rhy === 'ɿ' && !['ts', 'tsʰ', 'θ'].includes(ini)) {
    rhy = 'i';
  }

  // 其餘配合約束
  if (['p', 'pʰ', 'm'].includes(ini) && ['iɔŋ', 'iɔk', 'ia'].includes(rhy)) {
    if (rhy !== 'ia' || ini !== 'm') rhy = rhy.slice(1);
  }
  if (['p', 'pʰ'].includes(ini) && rhy === 'ɛu') rhy = 'au';
  if (ini === 'ȵ' && rhy === 'u') rhy = 'i';
  if (ini === '' && rhy === 'ui') rhy = 'iui';
  if (ini === 'v' && ['uŋ', 'uk'].includes(rhy)) {
    ini = '';
    rhy = 'i' + rhy;
  }

  return [ini, rhy, tone];
}

// ─── 5. 輸出格式化（IPA / 高峰客語拼音 / 4 種標調）──────────────────

const IPA_TO_PY = {
  p: 'b', 'pʰ': 'p', m: 'm', f: 'f', v: 'v',
  t: 'd', 'tʰ': 't', n: 'n', 'θ': 'th', l: 'l',
  ts: 'z', 'tsʰ': 'c', 'ȵ': 'nz', s: 's',
  k: 'g', 'kʰ': 'k', 'ŋ': 'ng', h: 'h', '': '',
};

const TONE_SUPER = { '335': '³³⁵', '13': '¹³', '21': '²¹', '53': '⁵³', '22': '²²', '55': '⁵⁵' };
const TONE_NUM = { '335': '1', '13': '2', '21': '3', '53': '4', '22': '1', '55': '2' };
const TONE_CHAO = { '335': '˧˧˥', '13': '˩˧', '21': '˨˩', '53': '˥˧', '22': '˨', '55': '˥' };

function 格式化標調(tone) {
  switch (選項.標調方式) {
    case '調值數字 (335)': return tone;
    case '數字調號 (1-4)': return TONE_NUM[tone] || '';
    case '折線調值 (˧˧˥)': return TONE_CHAO[tone] || '';
    default: return TONE_SUPER[tone] || '';
  }
}

function 格式化音節(ini, rhy, tone) {
  const 記音 = 選項.記音方式;
  if (記音 === '國際音標 (IPA)') {
    let showIni = ini;
    if (選項.顎化標記 === '語音記法 (tɕ tɕʰ ɕ)' && rhy.startsWith('i')) {
      if (showIni === 'ts') showIni = 'tɕ';
      else if (showIni === 'tsʰ') showIni = 'tɕʰ';
      else if (showIni === 's') showIni = 'ɕ';
    }
    return showIni + rhy + 格式化標調(tone);
  }

  // 高峰客語拼音
  const mergeU = 記音 === '高峰客語拼音（Hkrime 歸併 u）';
  if (rhy === 'ŋ̇') return 'ngh' + 格式化標調(tone);
  const pyRhy = rhy
    .replace(/ɿ/g, mergeU ? 'u' : 'w')
    .replace(/ɛ/g, 'e')
    .replace(/ɔ/g, 'o')
    .replace(/ŋ/g, 'ng');

  let seg;
  if (ini === '') {
    if (pyRhy.startsWith('i')) {
      seg = ['i', 'in', 'im', 'it', 'ip', 'iu', 'ik'].includes(pyRhy)
        ? 'j' + pyRhy
        : 'j' + pyRhy.slice(1);
    } else {
      seg = 'q' + pyRhy;
    }
  } else {
    const pyIni = IPA_TO_PY[ini] ?? ini;
    seg = (ini === 'ȵ' && !pyRhy.startsWith('i') && pyRhy !== 'u')
      ? 'nzi' + pyRhy
      : pyIni + pyRhy;
  }
  return seg + 格式化標調(tone);
}

function 推導單層(白讀) {
  const rawIni = 聲母規則(白讀);
  const rawRhy = 韻母規則(rawIni, 白讀);
  const rawTone = 聲調規則();
  const [ini, rhy, tone] = 音系合法化(rawIni, rawRhy, rawTone);
  return 格式化音節(ini, rhy, tone);
}

// 主入口
if (選項.文白讀 === '僅文讀') return 推導單層(false);
if (選項.文白讀 === '僅白讀') return 推導單層(true);
const 文讀 = 推導單層(false);
const 白讀 = 推導單層(true);
return 文讀 === 白讀 ? 文讀 : `${文讀}/${白讀}`;
