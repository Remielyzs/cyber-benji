"""二十二帝格象形纹章。

sigil(emblem) 返回 viewBox 0 0 100 100 的 SVG 内部图形片段：
无 svg 外壳、无文字、无 id、无外部引用。
配色为暗底上的浅金线描 + 局部实色金，四周保留约 5 单位安全边距。
"""

LINE = '#f0d9a2'
FILL = '#d9ae58'


def _g(body: str) -> str:
    return (
        f'<g fill="none" stroke="{LINE}" stroke-width="5" '
        f'stroke-linecap="round" stroke-linejoin="round">{body}</g>'
    )


SIGILS = {
    # 冕：冕板 + 冠身 + 垂旒
    '冕': (
        f'<path d="M22 14 H78 L88 26 H12 Z" fill="{FILL}" stroke="none"/>'
        '<path d="M34 26 V54 Q50 64 66 54 V26 Z"/>'
        '<path d="M23 28 V80 M31 28 V78 M69 28 V78 M77 28 V80" stroke-width="4"/>'
        f'<circle cx="23" cy="45" r="2.8" fill="{FILL}" stroke="none"/>'
        f'<circle cx="23" cy="61" r="2.8" fill="{FILL}" stroke="none"/>'
        f'<circle cx="23" cy="77" r="2.8" fill="{FILL}" stroke="none"/>'
        f'<circle cx="31" cy="45" r="2.8" fill="{FILL}" stroke="none"/>'
        f'<circle cx="31" cy="61" r="2.8" fill="{FILL}" stroke="none"/>'
        f'<circle cx="31" cy="75" r="2.8" fill="{FILL}" stroke="none"/>'
        f'<circle cx="69" cy="45" r="2.8" fill="{FILL}" stroke="none"/>'
        f'<circle cx="69" cy="61" r="2.8" fill="{FILL}" stroke="none"/>'
        f'<circle cx="69" cy="75" r="2.8" fill="{FILL}" stroke="none"/>'
        f'<circle cx="77" cy="45" r="2.8" fill="{FILL}" stroke="none"/>'
        f'<circle cx="77" cy="61" r="2.8" fill="{FILL}" stroke="none"/>'
        f'<circle cx="77" cy="77" r="2.8" fill="{FILL}" stroke="none"/>'
    ),
    # 镜：铜镜镜面 + 镜钮 + 镜柄
    '镜': (
        '<circle cx="50" cy="41" r="27"/>'
        '<circle cx="50" cy="41" r="16" stroke-width="4"/>'
        f'<circle cx="50" cy="41" r="6.5" fill="{FILL}" stroke="none"/>'
        f'<circle cx="35.2" cy="26.2" r="2.6" fill="{FILL}" stroke="none"/>'
        f'<circle cx="64.8" cy="26.2" r="2.6" fill="{FILL}" stroke="none"/>'
        f'<circle cx="35.2" cy="55.8" r="2.6" fill="{FILL}" stroke="none"/>'
        f'<circle cx="64.8" cy="55.8" r="2.6" fill="{FILL}" stroke="none"/>'
        '<path d="M44 68 V84 Q44 89 50 89 Q56 89 56 84 V68"/>'
    ),
    # 玺：印钮 + 印身 + 印文回纹
    '玺': (
        f'<path d="M36 42 V32 Q36 14 50 14 Q64 14 64 32 V42 Z" fill="{FILL}" stroke="none"/>'
        '<rect x="22" y="40" width="56" height="46" rx="5"/>'
        '<path d="M35 55 H49 V72 H65 V61 H57" stroke-width="4.5"/>'
    ),
    # 竹：双竿竹节 + 竹叶
    '竹': (
        '<path d="M34 90 V16 M62 88 V38"/>'
        '<path d="M27 72 H41 M27 50 H41 M27 30 H41 M55 68 H69 M55 50 H69" stroke-width="4"/>'
        f'<path d="M34 18 Q56 6 78 10 Q58 24 34 18 Z" fill="{FILL}" stroke="none"/>'
        f'<path d="M34 22 Q56 23 74 38 Q52 36 34 22 Z" fill="{FILL}" stroke="none"/>'
        f'<path d="M62 40 Q76 44 86 56 Q70 52 62 40 Z" fill="{FILL}" stroke="none"/>'
    ),
    # 衡：天平立柱 + 横梁 + 双盘
    '衡': (
        '<path d="M50 88 V18"/>'
        '<path d="M31 88 H69"/>'
        f'<circle cx="50" cy="14" r="4" fill="{FILL}" stroke="none"/>'
        '<path d="M14 26 H86"/>'
        f'<circle cx="50" cy="26" r="4" fill="{FILL}" stroke="none"/>'
        '<path d="M22 26 V42 M78 26 V42"/>'
        f'<path d="M10 43 H34 Q32 56 22 56 Q12 56 10 43 Z" fill="{FILL}" stroke="none"/>'
        f'<path d="M66 43 H90 Q88 56 78 56 Q68 56 66 43 Z" fill="{FILL}" stroke="none"/>'
    ),
    # 戈：长柄 + 横刃 + 内 + 胡钩
    '戈': (
        '<path d="M38 90 L56 14"/>'
        f'<path d="M58 8 Q36 12 10 22 Q34 30 58 28 Z" fill="{FILL}" stroke="none"/>'
        f'<path d="M58 15 H77 V24 H58 Z" fill="{FILL}" stroke="none"/>'
        f'<path d="M52 29 Q41 38 41 56 Q52 46 56 31 Z" fill="{FILL}" stroke="none"/>'
    ),
    # 笔：笔杆 + 笔斗 + 笔锋
    '笔': (
        '<g transform="rotate(-32 50 50)">'
        '<circle cx="52" cy="15" r="4.5"/>'
        '<path d="M52 20 V45"/>'
        f'<rect x="45" y="45" width="14" height="10" rx="2" fill="{FILL}" stroke="none"/>'
        '<path d="M45 55 H59 Q58 72 52 87 Q46 72 45 55 Z"/>'
        '<path d="M50 64 V78" stroke-width="4"/>'
        '</g>'
    ),
    # 莲：莲瓣 + 水波
    '莲': (
        f'<path d="M50 22 Q62 46 50 68 Q38 46 50 22 Z" fill="{FILL}" stroke="none"/>'
        '<path d="M50 68 Q26 60 22 34 Q46 42 50 68 Z"/>'
        '<path d="M50 68 Q74 60 78 34 Q54 42 50 68 Z"/>'
        '<path d="M48 68 Q26 74 10 58 Q30 50 48 68 Z"/>'
        '<path d="M52 68 Q74 74 90 58 Q70 50 52 68 Z"/>'
        '<path d="M24 86 Q50 94 76 86" stroke-width="4.5"/>'
    ),
    # 枢：六齿轮 + 内环 + 轴心
    '枢': (
        '<path d="M44.2 24.7 L45.1 15.3 L54.9 15.3 L55.8 24.7 L69.0 32.3 '
        'L77.6 28.4 L82.5 36.9 L74.9 42.4 L74.9 57.6 L82.5 63.1 L77.6 71.6 '
        'L69.0 67.7 L55.8 75.3 L54.9 84.7 L45.1 84.7 L44.2 75.3 L31.0 67.7 '
        'L22.4 71.6 L17.5 63.1 L25.1 57.6 L25.1 42.4 L17.5 36.9 L22.4 28.4 '
        'L31.0 32.3 Z" stroke-width="4.5"/>'
        '<circle cx="50" cy="50" r="14" stroke-width="4.5"/>'
        f'<circle cx="50" cy="50" r="6.5" fill="{FILL}" stroke="none"/>'
    ),
    # 火：外焰 + 内焰
    '火': (
        '<path d="M54 10 Q60 26 72 40 Q82 54 74 72 Q66 86 50 88 Q34 86 26 74 '
        'Q16 58 28 42 Q34 34 38 22 Q42 34 46 30 Q50 22 54 10 Z"/>'
        f'<path d="M50 44 Q60 54 62 66 Q61 78 50 80 Q39 78 38 66 Q40 54 50 44 Z" fill="{FILL}" stroke="none"/>'
    ),
    # 花：五瓣花 + 花心
    '花': (
        '<ellipse cx="50" cy="28" rx="12" ry="15"/>'
        '<ellipse cx="50" cy="28" rx="12" ry="15" transform="rotate(72 50 50)"/>'
        '<ellipse cx="50" cy="28" rx="12" ry="15" transform="rotate(144 50 50)"/>'
        '<ellipse cx="50" cy="28" rx="12" ry="15" transform="rotate(216 50 50)"/>'
        '<ellipse cx="50" cy="28" rx="12" ry="15" transform="rotate(288 50 50)"/>'
        f'<circle cx="50" cy="50" r="8.5" fill="{FILL}" stroke="none"/>'
    ),
    # 月：弯月 + 星
    '月': (
        '<path d="M64.8 15 A38 38 0 1 0 74 79.4 A33 33 0 1 1 64.8 15 Z"/>'
        f'<path d="M82 22 L85.2 28.8 L92 32 L85.2 35.2 L82 42 L78.8 35.2 L72 32 L78.8 28.8 Z" '
        f'fill="{FILL}" stroke="none"/>'
    ),
    # 山：双峰山形 + 雪顶
    '山': (
        '<path d="M8 84 L32 34 L48 56 L66 24 L92 84 Z"/>'
        f'<path d="M66 24 L73.8 42 L69 38 L65.5 43.5 L61.5 38 L55.9 42 Z" fill="{FILL}" stroke="none"/>'
    ),
    # 舟：船身 + 桅杆 + 帆 + 旗 + 水波
    '舟': (
        f'<path d="M10 60 H90 Q84 82 50 82 Q16 82 10 60 Z" fill="{FILL}" stroke="none"/>'
        '<path d="M50 60 V14"/>'
        '<path d="M55 20 Q74 34 80 54 H55 Z"/>'
        f'<path d="M48 12 L34 17 L48 22 Z" fill="{FILL}" stroke="none"/>'
        '<path d="M18 90 Q34 86 50 90 Q66 94 82 90" stroke-width="4.5"/>'
    ),
    # 云：祥云轮廓 + 云卷
    '云': (
        '<path d="M22 72 C10 72 8 56 20 51 C18 38 32 30 43 36 C48 22 70 22 74 38 '
        'C88 36 94 54 82 64 C80 70 74 72 66 72 Z"/>'
        '<path d="M34 60 Q46 62 52 53 Q55 45 47 43 Q41 43 42 49" stroke-width="4.5"/>'
        f'<circle cx="63" cy="59" r="3.5" fill="{FILL}" stroke="none"/>'
    ),
    # 棋：围棋盘 + 一白一黑二子
    '棋': (
        '<path d="M18 18 H82 M18 50 H82 M27 82 H82 M18 18 V72 M50 18 V82 M82 18 V82" '
        'stroke-width="4.2"/>'
        '<circle cx="18" cy="82" r="8.5" stroke-width="4.5"/>'
        f'<circle cx="50" cy="50" r="8.5" fill="{FILL}" stroke="none"/>'
        f'<circle cx="82" cy="18" r="8.5" fill="{FILL}" stroke="none"/>'
    ),
    # 灯：提灯提梁 + 灯帽 + 灯身 + 灯焰 + 底座 + 流苏
    '灯': (
        '<path d="M36 32 Q50 12 64 32"/>'
        f'<path d="M32 30 H68 L63 39 H37 Z" fill="{FILL}" stroke="none"/>'
        '<path d="M37 39 H63 Q74 48 74 57 Q74 66 63 75 H37 Q26 66 26 57 Q26 48 37 39 Z"/>'
        f'<path d="M50 47 Q57 55 55 63 Q53 69 50 69 Q47 69 45 63 Q43 55 50 47 Z" fill="{FILL}" stroke="none"/>'
        f'<path d="M36 75 H64 L60 84 H40 Z" fill="{FILL}" stroke="none"/>'
        '<path d="M50 84 V90" stroke-width="4.5"/>'
    ),
    # 鉴：双对勾
    '鉴': (
        '<path d="M11 52 L28 69 L52 32"/>'
        f'<path d="M50 52 L67 69 L90 32" stroke="{FILL}" stroke-width="6"/>'
    ),
    # 苗：幼苗双叶 + 茎 + 土丘
    '苗': (
        f'<path d="M50 58 Q26 56 18 28 Q44 32 50 58 Z" fill="{FILL}" stroke="none"/>'
        '<path d="M50 58 Q74 56 82 28 Q56 32 50 58 Z"/>'
        '<path d="M50 84 V38"/>'
        f'<path d="M18 86 Q50 72 82 86 Z" fill="{FILL}" stroke="none"/>'
    ),
    # 盾：盾牌外廓 + 内廓 + 金盾心
    '盾': (
        '<path d="M50 10 L84 19 V48 Q84 74 50 90 Q16 74 16 48 V19 Z"/>'
        '<path d="M50 22 L75 29 V48 Q75 67 50 79 Q25 67 25 48 V29 Z" stroke-width="4"/>'
        f'<path d="M50 34 L62 50 L50 66 L38 50 Z" fill="{FILL}" stroke="none"/>'
    ),
    # 结：同心结双环 + 结心 + 垂绦流苏
    '结': (
        '<path d="M50 40 C40 20 14 22 14 40 C14 58 40 60 50 40 '
        'C60 20 86 22 86 40 C86 58 60 60 50 40 Z"/>'
        f'<circle cx="50" cy="40" r="6.5" fill="{FILL}" stroke="none"/>'
        '<path d="M50 46 V60" stroke-width="4.5"/>'
        f'<path d="M43 60 H57 L61 88 H39 Z" fill="{FILL}" stroke="none"/>'
    ),
    # 书：翻开的书页 + 书脊 + 页上字行
    '书': (
        '<path d="M50 28 C40 20 26 18 14 22 V76 C26 72 40 74 50 82 Z"/>'
        '<path d="M50 28 C60 20 74 18 86 22 V76 C74 72 60 74 50 82 Z"/>'
        '<path d="M24 41 Q33 39 41 42 M24 54 Q33 52 41 55 M24 67 Q33 65 41 68" stroke-width="4"/>'
        '<path d="M59 42 Q67 39 76 41 M59 55 Q67 52 76 54 M59 68 Q67 65 76 67" stroke-width="4"/>'
    ),
}


def sigil(emblem: str) -> str:
    """返回二十二象形纹章之一的 SVG 内部图形片段。"""
    try:
        return _g(SIGILS[emblem])
    except KeyError:
        raise KeyError(f'未知纹章：{emblem!r}') from None
