#!/usr/bin/env python3
"""合同練習 会場利用ガイド（/pool-guide/）を組み立てる。

  python3 _tools/pool-guide-build.py

元の文は _tools/pool-guide.src.html。ここから pool-guide/index.html を作る（index.html は直接直さない）。
  ・文の中の「|」は、改行してよい位置。<wbr> にする（ページは word-break: keep-all なので、
    句の途中では折り返さない。気持ちのいい位置でだけ改行させるため。2026-12-08 相澤）
  ・<!-- fig:A --> … <!-- /fig:A -->（B・C も同じ）の間に、ここで作った図（SVG）を入れる
色は pool-guide/guide.css の --fg-* で決める（暗い画面・印刷でも読めるように、SVG には色を書かない）。
_tools/ は Jekyll が公開しないフォルダ。

図はイメージ（実寸ではない）。形は、相澤が写真と協生館のフロアマップで確かめたもの（2026-12-08）
  ・観客席はプール（50m）の長い辺に向き合う。1F 館内の床＝観客席のいちばん上の段（観客席扉から入る）
  ・両端に、観客席の上段からまっすぐ下りる階段 → 中二階の高さの踊り場（プール側へ張り出す）
    → 短い辺の通路 → プールサイドへ下りる階段（足もとはプールの端から5mほど手前）。左右対称
  ・階段はどれも段の下が抜けた薄い階段。中二階へは、踊り場で折り返して階段の下をくぐる
  ・更衣室（B1）は、観客席に向かって左の端の外。シャワー室の先からプールサイドへ出る
  ・扉の番号（解錠申請書のもの）は図に入れない（どのマップにも無いため。2026-12-08 相澤）
"""
import math, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / '_tools' / 'pool-guide.src.html'
HTML = ROOT / 'pool-guide' / 'index.html'

# ---------------------------------------------------------------- 共通
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')

def text_w(s, fs):
    return sum(fs * (0.58 if ord(ch) < 0x2E80 else 1.0) for ch in s)

def pill(x, y, s, cls='', fs=15, sub=None):
    """背景つきの名札。cls：g（観客）c（撮影）p（選手）など"""
    w = max(text_w(s, fs), text_w(sub, fs * 0.8) if sub else 0) + 16
    h = fs + 12 + (fs * 0.8 + 2 if sub else 0)
    out = f'<g class="pill {cls}"><rect x="{x - w/2:.1f}" y="{y - h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{min(h/2, 10):.1f}"/>'
    if sub:
        out += f'<text x="{x:.1f}" y="{y - fs*0.45:.1f}" style="font-size:{fs}px">{esc(s)}</text>'
        out += f'<text class="sub" x="{x:.1f}" y="{y + fs*0.62:.1f}" style="font-size:{fs*0.8:.1f}px">{esc(sub)}</text>'
    else:
        out += f'<text x="{x:.1f}" y="{y + 0.5:.1f}" style="font-size:{fs}px">{esc(s)}</text>'
    return out + '</g>'

def num(x, y, n, r=12):
    return (f'<g class="num"><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}"/>'
            f'<text x="{x:.1f}" y="{y + 0.5:.1f}" style="font-size:{r * 1.05:.1f}px">{n}</text></g>')

def defs():
    m = ''.join(
        f'<marker id="ah-{k}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="4" markerHeight="4" orient="auto">'
        f'<path d="M0 0L10 5L0 10z" class="ah {k}"/></marker>' for k in 'pgc')
    return ('<defs>' + m +
            '<linearGradient id="g-water" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" class="w1"/><stop offset="1" class="w2"/></linearGradient>'
            '<pattern id="p-hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<line x1="0" y1="0" x2="0" y2="8" class="hatch"/></pattern></defs>')

# ---------------------------------------------------------------- A. 鳥観図
C, S, K = math.cos(math.radians(30)), 0.5, 7.6
BB = []
def P(x, y, z=0):
    q = ((x + y) * C * K, (y - x) * S * K - z * K)
    BB.append(q); return q
def pts(*ps): return ' '.join('%.1f,%.1f' % P(*p) for p in ps)
def poly(cls, *ps): return f'<polygon class="{cls}" points="{pts(*ps)}"/>'
def pline(cls, *ps, arrow=None):
    m = f' marker-end="url(#ah-{arrow})"' if arrow else ''
    return f'<polyline class="{cls}" points="{pts(*ps)}"{m}/>'
def box(cls, x0, x1, y0, y1, z0, z1):
    # 見えるのは上・-x の面・+y の面
    return (poly(cls + ' s1', (x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)) +
            poly(cls + ' s2', (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)) +
            poly(cls + ' tp', (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)))
def rail(a, b, z, h=1.0, step=2.0):
    (xa, ya), (xb, yb) = a, b
    n = max(1, int(math.hypot(xb - xa, yb - ya) / step))
    out = [pline('rail', (xa, ya, z + h), (xb, yb, z + h))]
    for i in range(n + 1):
        t = i / n; x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
        out.append(pline('post', (x, y, z), (x, y, z + h)))
    return out
def open_stair(x0, x1, ys, ye, zs, ze, n, hand_x=None):
    out = []
    dy = (ye - ys) / n
    for i in range(n):
        z = zs + (ze - zs) * i / (n - 1)
        out.append(box('tread', x0, x1, ys + i * dy, ys + (i + 1) * dy, z - 0.2, z))
    for xx in (x0, x1):
        out.append(pline('stringer', (xx, ys, zs - 0.35), (xx, ye, ze - 0.35)))
    if hand_x is not None:
        out.append(pline('rail', (hand_x, ys, zs + 1.1), (hand_x, ye, ze + 1.1)))
    return out
def door(x0, x1, y0, y1, z0=0, h=1.9):
    return poly('door', (x0, y0, z0), (x1, y1, z0), (x1, y1, z0 + h), (x0, y0, z0 + h))

def end_parts(mir):
    """両端の階段・踊り場・通路（左右対称）。mir=True は右の端"""
    X = (lambda a: 60 - a) if mir else (lambda a: a)
    def xs(a, b): return (min(X(a), X(b)), max(X(a), X(b)))
    out = []
    a, b = xs(3, 6)    # 観客席の上段から、まっすぐ踊り場まで
    out += open_stair(a, b, -7, 3, 9.8, 4.4, 10, hand_x=X(3))
    a, b = xs(0, 3)    # 踊り場の横の足場（ここで折り返して、階段の下をくぐる）
    out.append(box('land', a, b, 0.4, 3, 3.6, 4.0))
    a, b = xs(0, 6)    # 踊り場（プール側へ張り出す）
    out.append(box('land', a, b, 3, 7, 3.6, 4.0))
    a, b = xs(0, 3)    # 短い辺の通路
    out.append(box('mezz', a, b, 7, 14, 3.6, 4.0))
    out += rail((X(6), 3), (X(6), 7), 4.0) + rail((X(6), 7), (X(3), 7), 4.0) + rail((X(3), 7), (X(3), 14), 4.0)
    out += open_stair(a, b, 14, 22, 3.7, 0.3, 7, hand_x=X(3))   # プールサイドへ
    return out

def fig_a():
    BB.clear()
    g = []
    # 影と床
    g.append(f'<g class="shadow" transform="translate(8,10)">{poly("sh", (0,0,-0.8),(60,0,-0.8),(60,32,-0.8),(0,32,-0.8))}</g>')
    g.append(poly('hall', (6, -14, 10), (54, -14, 10), (54, -7, 10), (6, -7, 10)))
    g.append(box('slab', 0, 60, 0, 32, -0.8, 0))
    g.append(poly('rim', (5.3, 7.3, 0), (54.7, 7.3, 0), (54.7, 28.7, 0), (5.3, 28.7, 0)))
    g.append(poly('water', (6, 8, 0), (54, 8, 0), (54, 28, 0), (6, 28, 0)))
    for i in range(1, 10):     # コースロープ
        y = 8 + i * 2
        g.append(pline('rope1', (6.3, y, 0), (53.7, y, 0)))
        g.append(pline('rope2', (6.3, y, 0), (53.7, y, 0)))
    for gx, back in ((7.6, -0.9), (52.4, 0.9)):   # 水球のゴール
        y0, y1, h = 16.5, 19.5, 0.9
        g.append(pline('goal', (gx, y0, 0), (gx, y0, h), (gx, y1, h), (gx, y1, 0)))
        g.append(pline('net', (gx, y0, h), (gx + back, y0, 0.2), (gx + back, y1, 0.2), (gx, y1, h)))
    # 更衣室（B1。観客席に向かって左の端の外）
    g.append(box('lock', -13, -1, -3, 17, 0, 0.9))
    g.append(pline('part', (-13, 7, 0.9), (-1, 7, 0.9)))
    g.append(door(-13, -13, 12.3, 13.7))
    g.append(door(-0.6, -0.6, 8.8, 10.2))
    # 右の端（奥）
    g += end_parts(True)
    # 中二階の下の壁・観客席・中二階
    g.append(poly('wall', (3, 1, 0), (57, 1, 0), (57, 1, 3.6), (3, 1, 3.6)))
    g.append(door(29, 31, -7, -7, 10, 1.9))
    for (y0, y1, z) in [(-7, -5, 10), (-5, -3, 9.2), (-3, -1, 8.4), (-1, 1, 7.6)]:
        g.append(box('stand', 6, 54, y0, y1, 6.6, z))
    g += rail((6, 1), (54, 1), 7.6, 0.9, 3)
    g.append(box('mezz', 3, 57, 1, 3, 3.6, 4.0))
    g += rail((6, 3), (54, 3), 4.0, 1.0, 3)
    # 撮影する人：踊り場で折り返し、足場から階段の下をくぐって中二階へ（下をくぐる所は階段より先に描く）
    g.append(pline('rt c', (1.6, 2.2, 4.25), (4.5, 1.9, 4.25), (10, 2, 4.25), (22, 2, 4.25), arrow='c'))
    # 選手：①から更衣室を通り、④からプールサイドへ（通路の下をくぐる）
    g.append(pline('rt p', (-20, 13, 0.3), (-13, 13, 0.3), (-6, 10.5, 0.3), (-0.6, 9.5, 0.3), (6, 10.4, 0.3), (14, 6.2, 0.3), (24, 5.6, 0.3), arrow='p'))
    # 左の端（手前）
    g += end_parts(False)
    g.append(pline('rt c', (18, -4.5, 9.35), (4.8, -4.5, 9.35), (4.8, 3, 4.65), (5.2, 5.6, 4.25), (3.2, 6.4, 4.25), (1.5, 4.6, 4.25), (1.6, 2.2, 4.25)))
    # 観客：1F 館内から観客席扉を通って観客席へ
    g.append(pline('rt g', (30, -12.5, 10), (30, -7, 10), (30, -3.6, 8.9), arrow='g'))

    body = ''.join(g)
    lab = []
    def at(p, dx=0, dy=0): x, y = P(*p); return x + dx, y + dy
    x, y = at((40, -12, 10)); lab.append(pill(x, y, '1F 館内', 'n', 17))
    x, y = at((44, -4, 9)); lab.append(pill(x, y, '観客席（1F）', 'g', 20, '保護者・関係者'))
    x, y = at((40, 2, 4), 10, 30); lab.append(pill(x, y, '中二階', 'c', 20, '撮影する人だけ'))
    x, y = at((30, 18, 0)); lab.append(pill(x, y, 'プール（50m）', 'w', 21))
    x, y = at((46, 31, 0), 0, 6); lab.append(pill(x, y, 'プールサイド（B1）', 'p', 18, '選手・審判・引率者'))
    x, y = at((-7, 3, 0.9)); lab.append(pill(x, y, '更衣室（B1）', 'p', 19))
    x, y = at((0, 6, 4), -44, -10); lab.append(pill(x, y, '踊り場', 'n', 16))
    x, y = at((1.5, 20, 1.5), -34, 22); lab.append(pill(x, y, '階段', 'n', 16))
    x, y = at((58.5, 20, 1.5), 30, 10); lab.append(pill(x, y, '階段', 'n', 16))
    x, y = at((-20, 13, 0), -6, 22); lab.append(pill(x, y, 'EV・階段から', 'n', 16))
    x, y = at((-13, 13, 0), 0, -34); lab.append(pill(x, y, '体育施設入口', 'n', 14))
    x, y = at((-0.6, 9.5, 0), 34, -40); lab.append(pill(x, y, 'プール入口', 'n', 14))
    x, y = at((30, -7, 12), -6, -18); lab.append(pill(x, y, '観客席扉', 'g', 14))
    xs = [a for a, b in BB]; ys = [b for a, b in BB]
    vb = f'{min(xs) - 20:.0f} {min(ys) - 30:.0f} {max(xs) - min(xs) + 40:.0f} {max(ys) - min(ys) + 74:.0f}'
    title = ('会場の鳥観図。プールの長い辺に1Fの観客席が向き合い、その下に中二階がある。'
             '保護者は1F館内から観客席扉8で観客席へ。撮影する人は観客席の端の階段を下り、踊り場で折り返して階段の下をくぐり中二階へ。'
             '選手は体育施設入口1から更衣室を通り、更衣室プール入口4からプールサイドへ。')
    return (f'<svg class="iso" viewBox="{vb}" role="img" aria-labelledby="fa-t"><title id="fa-t">{title}</title>'
            f'{defs()}{body}{"".join(lab)}</svg>')

# ---------------------------------------------------------------- B. 1F（協生館のフロアマップをもとにした略図）
def fig_b():
    o = []
    o.append('<polygon class="bldg" points="60,135 98,135 110,114 170,114 182,135 272,135 272,258 306,258 306,520 250,520 250,626 60,626"/>')
    rooms = [  # x, y, w, h, 名前
        (98, 140, 56, 42, 'ローソン'), (158, 140, 30, 42, ''), (192, 140, 78, 114, 'ウェルネス'),
        (62, 208, 62, 72, 'HUB'), (94, 296, 30, 36, ''), (166, 294, 24, 42, ''),
        (62, 415, 68, 116, ''), (166, 410, 24, 34, ''), (156, 498, 92, 126, '保育園'),
        (100, 566, 54, 58, ''),
    ]
    for x, y, w, h, n in rooms:
        o.append(f'<rect class="room" x="{x}" y="{y}" width="{w}" height="{h}"/>')
        if n: o.append(f'<text class="rn" x="{x + w/2}" y="{y + h/2}">{esc(n)}</text>')
    o.append('<text class="rn" x="96" y="466">クリニック</text><text class="rn sm" x="96" y="482">（S01）</text>')
    o.append('<text class="rn sm" x="127" y="590">防災センター</text>')
    for x, y, w, h in [(62, 158, 30, 30), (166, 258, 24, 34), (62, 386, 30, 28), (166, 470, 24, 26)]:
        o.append(f'<rect class="core" x="{x}" y="{y}" width="{w}" height="{h}"/>')
    o.append('<rect class="void" x="112" y="352" width="78" height="50"/><text class="rn sm" x="151" y="377">吹き抜け</text>')
    # プールの上（観客席）
    o.append('<rect class="poolarea" x="200" y="262" width="104" height="256"/>')
    o.append('<rect class="standarea" x="200" y="262" width="26" height="256"/>')
    o.append('<text class="rn vt" x="213" y="330">観客席</text>')
    o.append('<text class="rn" x="266" y="380">プール</text><text class="rn sm" x="266" y="396">（B1）の上</text>')
    # EV・階段（S01 の横。選手はここから B1 へ）
    o.append('<rect class="ev" x="132" y="440" width="52" height="40" rx="4"/>')
    o.append('<text class="evt" x="158" y="460">EV・階段</text>')
    # 入口
    o.append('<polyline class="ent" points="140,84 140,110" marker-end="url(#ah-p)"/>')
    o.append('<polyline class="ent" points="22,560 54,560" marker-end="url(#ah-p)"/>')
    lab = [pill(140, 72, 'メインエントランス', 'n', 13.5), pill(24, 594, 'サブエントランス', 'n', 13.5)]
    lab.append(pill(258, 474, '観客席扉', 'g', 13.5, '保護者・関係者'))
    o.append('<polyline class="rt g" points="254,458 236,442 214,438" marker-end="url(#ah-g)"/>')
    lab.append(pill(158, 532, '選手・引率者は', 'p', 13.5, 'ここから B1 へ'))
    o.append('<polyline class="rt p" points="158,510 158,488" marker-end="url(#ah-p)"/>')
    o.append('<rect class="door" x="197" y="428" width="6" height="20" rx="1"/>')
    title = ('協生館1Fの略図。上にメインエントランス、左下にサブエントランス。'
             '保護者・関係者はプールの上にある観客席へ、観客席扉8から入る。'
             '選手・引率者は、日吉メディカルクリニック（S01）の横のEV・階段でB1へ下りる。')
    return (f'<svg class="plan" viewBox="-44 56 374 584" role="img" aria-labelledby="fb-t"><title id="fb-t">{title}</title>'
            f'{defs()}{"".join(o)}{"".join(lab)}</svg>')

# ---------------------------------------------------------------- C. B1（解錠申請書の案内図をもとにした略図）
def fig_c():
    o = []
    o.append('<rect class="water" x="150" y="40" width="210" height="160"/>')
    o.append('<rect class="deckp" x="360" y="40" width="18" height="172"/><rect class="deckp" x="150" y="200" width="228" height="12"/>')
    for y in range(56, 200, 16): o.append(f'<line class="lane" x1="150" y1="{y}" x2="360" y2="{y}"/>')
    rooms = [(378, 92, 62, 60, '採暖室'), (378, 186, 66, 44, '監視室'), (378, 232, 66, 58, '教員控室'),
             (452, 316, 108, 100, 'トレーニング室'), (560, 316, 130, 100, 'エクササイズ'),
             (330, 330, 104, 90, 'トイレ'), (468, 92, 70, 60, ''), (560, 92, 130, 60, '')]
    for x, y, w, h, n in rooms:
        o.append(f'<rect class="room" x="{x}" y="{y}" width="{w}" height="{h}"/>')
        if n: o.append(f'<text class="rn" x="{x + w/2}" y="{y + h/2}">{esc(n)}</text>')
    o.append('<rect class="pass" x="378" y="152" width="262" height="24"/><text class="rn" x="612" y="164">通路</text>')
    for x, y, w, h, n in [(452, 176, 94, 30, 'シャワー'), (560, 176, 80, 30, 'シャワー'),
                          (452, 206, 94, 84, '更衣室（男）'), (560, 206, 80, 84, '更衣室（女）')]:
        o.append(f'<rect class="lock" x="{x}" y="{y}" width="{w}" height="{h}"/><text class="rn dk" x="{x + w/2 + 8}" y="{y + h/2 + (10 if h > 40 else 0)}">{esc(n)}</text>')
    o.append('<rect class="pass" x="330" y="290" width="370" height="26"/><text class="rn" x="670" y="303">廊下2</text>')
    o.append('<rect class="ev" x="230" y="300" width="86" height="80" rx="4"/><text class="evt" x="273" y="350">EV・階段</text>')
    o.append('<text class="rn sm" x="273" y="366">（1F から）</text>')
    # 動線（男子は実線、女子は点線）
    o.append('<polyline class="rt p" points="273,318 300,300 504,300 504,166 384,166" marker-end="url(#ah-p)"/>')
    o.append('<polyline class="rt p dot" points="504,306 600,306 600,160 384,160" marker-end="url(#ah-p)"/>')
    # 扉（番号は付けない）
    o.append('<rect class="door" x="315" y="291" width="6" height="22" rx="1"/>')
    o.append('<rect class="door" x="494" y="173" width="20" height="6" rx="1"/><rect class="door" x="590" y="173" width="20" height="6" rx="1"/>')
    o.append('<rect class="door" x="494" y="287" width="20" height="6" rx="1"/><rect class="door" x="590" y="287" width="20" height="6" rx="1"/>')
    o.append(pill(300, 268, '体育施設入口', 'n', 13))
    o.append(pill(552, 128, 'プール入口', 'n', 13))
    o.append(pill(288, 120, 'プール（50m）', 'w', 17))
    o.append('<text class="rn vt" x="369" y="126">プールサイド</text>')
    title = ('B1の略図。EV・階段から体育施設入口1を通って廊下2へ。男子は2から更衣室、シャワー、4を通り、'
             '女子は3から更衣室、シャワー、5を通る。どちらも通路に出て、プールサイドへ。')
    return (f'<svg class="plan wide" viewBox="196 30 510 400" role="img" aria-labelledby="fc-t"><title id="fc-t">{title}</title>'
            f'{defs()}{"".join(o)}</svg>')

# ---------------------------------------------------------------- 書き込み
def main():
    html = SRC.read_text(encoding='utf-8')
    # 「|」→ <wbr>。タグの中（属性）とコメントには使わない約束なので、見つけたら止める
    for part in re.findall(r'<!--.*?-->|<[^>]*>', html, re.S):
        if '|' in part:
            raise SystemExit('タグかコメントの中に「|」があります: ' + part[:60])
    html = html.replace('|', '<wbr>')
    for key, svg in (('A', fig_a()), ('B', fig_b()), ('C', fig_c())):
        pat = re.compile(r'(<!-- fig:%s -->).*?(<!-- /fig:%s -->)' % (key, key), re.S)
        if not pat.search(html):
            raise SystemExit(f'<!-- fig:{key} --> がありません')
        html = pat.sub(lambda m: m.group(1) + svg + m.group(2), html)
    HTML.write_text(html, encoding='utf-8')
    print('作りました:', HTML)

if __name__ == '__main__':
    main()
