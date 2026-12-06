"""그림 데이터(dict) 목록 -> JPEG data URL 목록. 표(table), 인구 변천 곡선(transition), 인구 피라미드(pyramid).
SVG를 HTML 하나에 모아 Playwright(chromium)로 한 번에 찍고 Pillow로 JPEG로 바꾼다. 폰 가독성: viewBox 폭 400, 글자 15 이상."""
import base64, io, os, subprocess, sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_ROOT = os.path.join(HERE, 'out', 'fig')  # 생성기마다 FIG_ROOT/<스크립트 이름>/ 폴더를 따로 쓴다
W = 400
FONT = "'Noto Sans CJK KR','Noto Sans KR','WenQuanYi Zen Hei',sans-serif"

def tw(s, size=15, bold=False):  # 글자 폭 어림
    w = 0
    for c in s:
        o = ord(c)
        w += size if o >= 0x1100 else (size * .3 if c in ' ,.' else size * .62)
    return w * (1.06 if bold else 1)

def wrap(s, width, size=15, bold=False):
    out = []
    for part in s.split('\n'):
        cur = ''
        for word in part.split(' '):
            t = (cur + ' ' + word) if cur else word
            if cur and tw(t, size, bold) > width:
                out.append(cur)
                cur = word
            else:
                cur = t
        out.append(cur)
    return out

def text(x, y, s, size=15, bold=False, anchor='middle', extra=''):
    wt = ' font-weight="700"' if bold else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}"{wt} {extra}>{escape(s)}</text>'

def svg_table(f):
    header, rows, unit = f['header'], f['rows'], f.get('unit')
    PAD, AV, LH = 14, W - 8, 19
    cells = [header] + rows
    nat = [max(max(tw(l, 15, r == 0) for l in str(c[i]).split('\n')) for r, c in enumerate(cells)) + PAD for i in range(len(header))]
    mn = [max(max(tw(w, 15, r == 0) for w in str(c[i]).replace('\n', ' ').split(' ')) for r, c in enumerate(cells)) + PAD for i in range(len(header))]
    if sum(nat) <= AV:
        ws = [x + (AV - sum(nat)) / len(nat) for x in nat]
    else:
        assert sum(mn) <= AV, ('표가 너무 넓다', header)
        room = AV - sum(mn)
        span = [a - b for a, b in zip(nat, mn)]
        ws = [m + room * s / (sum(span) or 1) for m, s in zip(mn, span)]
    y = 4 + (24 if unit else 0)
    body, top = '', y
    for r, row in enumerate(cells):
        lines = [wrap(str(c), ws[i] - PAD, 15, r == 0) for i, c in enumerate(row)]
        h = max(len(l) for l in lines) * LH + 12
        x = 4
        for i, ls in enumerate(lines):
            body += f'<rect x="{x:.1f}" y="{y}" width="{ws[i]:.1f}" height="{h}" fill="{"#e9ecef" if r == 0 else "#fff"}" stroke="#222" stroke-width="1.5"/>'
            for k, l in enumerate(ls):
                body += text(x + ws[i] / 2, y + 6 + LH * (k + 1) - 4, l, 15, r == 0)
            x += ws[i]
        y += h
    cap = text(W - 4, 20, unit, 15, anchor='end') if unit else ''
    return W, y + 6, f'{cap}{body}'

def svg_transition(f):
    b, d = f['birth'], f['death']
    n = len(b) - 1
    c, p = 0, []
    for i in range(n + 1):
        c += b[i] - d[i]
        p.append(c)
    pop = [.08 + .84 * v / p[-1] for v in p]
    X0, X1, Y0, Y1, H = 42, 388, 44, 226, 165
    px = lambda i: X0 + (X1 - X0) * i / n
    py = lambda v: Y1 - 2 - v * H
    line = lambda a, st: f'<polyline points="{" ".join(f"{px(i):.1f},{py(v):.1f}" for i, v in enumerate(a))}" fill="none" stroke="#000" stroke-width="3" {st}/>'
    s = f'<rect x="{X0}" y="{Y0}" width="{X1 - X0}" height="{Y1 - Y0}" fill="#fff" stroke="#222" stroke-width="1.5"/>'
    for k in range(1, 4):
        s += f'<line x1="{px(n * k // 4):.1f}" y1="{Y0}" x2="{px(n * k // 4):.1f}" y2="{Y1}" stroke="#555" stroke-dasharray="5 4"/>'
    for k, nm in enumerate('가나다라'):
        s += text(px(n * (2 * k + 1) // 8), Y0 - 8, f'({nm})', 17, True)
    s += line(b, '') + line(d, 'stroke-dasharray="9 5"') + line(pop, 'stroke-dasharray="2 5" stroke-linecap="round"')
    s += text(px(1), py(b[1]) - 9, '출생률', 15, True, 'start')
    i = n * 4 // 5
    s += text(px(i), py(min(d[i], b[i])) + 22, '사망률', 15, True)
    s += text(X1 - 4, py(pop[-1]) - 9, '총인구', 15, True, 'end')
    s += text(X0 - 4, Y0 + 14, '높음', 15, anchor='end') + text(X0 - 4, Y1 - 2, '낮음', 15, anchor='end')
    s += text(X1, Y1 + 22, '시간 →', 15, anchor='end')
    return W, 262, s

AGES = [f'{5 * i}~{5 * i + 4}' for i in range(16)] + ['80+']

def svg_pyramid(f):
    pops, labs = f['pops'], f['labels']
    ROW, TOP, HALF = 13, 50, 70
    mx = max(max(p) for p in pops)
    s = ''
    for cx, p, lab in zip((84, 316), pops, labs):
        s += text(cx, 26, lab, 17, True)
        for i, v in enumerate(p):  # v: 해당 연령층 인구 비율(%) -> 남녀 반반
            y = TOP + (16 - i) * ROW
            w = HALF * v / mx
            s += f'<rect x="{cx - w:.1f}" y="{y}" width="{w:.1f}" height="{ROW}" fill="#fff" stroke="#222" stroke-width="1.2"/>'
            s += f'<rect x="{cx:.1f}" y="{y}" width="{w:.1f}" height="{ROW}" fill="#bbb" stroke="#222" stroke-width="1.2"/>'
        s += f'<line x1="{cx}" y1="{TOP - 2}" x2="{cx}" y2="{TOP + 17 * ROW + 2}" stroke="#222" stroke-width="2"/>'
        s += text(cx - 36, TOP + 17 * ROW + 20, '남', 15) + text(cx + 36, TOP + 17 * ROW + 20, '여', 15)
    for age, lab in ((0, '0세'), (3, '15세'), (13, '65세')):  # 0~14 / 15~64 / 65+ 경계
        y = TOP + (17 - age) * ROW
        s += f'<line x1="14" y1="{y}" x2="386" y2="{y}" stroke="#555" stroke-dasharray="5 4"/>' if age else ''
        s += text(200, y + (-3 if age else 14), lab if age else '0세', 15, True)
    s += text(200, TOP + 17 * ROW + 46, '가로 길이: 연령층별 인구 비율', 15)
    return W, TOP + 17 * ROW + 56, s

# ── 세계 지도: Natural Earth 110m 국가 경계(world-atlas, 퍼블릭 도메인) ──
MAP_BOX = (-130, 160, -52, 75)  # 경도 최소·최대, 위도 최소·최대

_COUNTRIES = None

def _countries():  # TopoJSON -> {영문 국가명: [고리(점 목록)]}. 처음 한 번만 읽는다.
    global _COUNTRIES
    if _COUNTRIES is None:
        import json
        topo = json.load(open(os.path.join(HERE, 'data', 'countries-110m.json'), encoding='utf-8'))
        sx, sy = topo['transform']['scale']
        tx, ty = topo['transform']['translate']
        arcs = []
        for arc in topo['arcs']:
            x = y = 0
            pts = []
            for dx, dy in arc:
                x += dx
                y += dy
                pts.append((x * sx + tx, y * sy + ty))
            arcs.append(pts)
        def ring(idx):
            pts = []
            for i in idx:
                a = arcs[i] if i >= 0 else arcs[~i][::-1]
                pts += a if not pts else a[1:]
            return pts
        out = {}
        for g in topo['objects']['countries']['geometries']:
            polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]
            out.setdefault(g['properties']['name'], []).extend(ring(r) for poly in polys for r in poly)
        _COUNTRIES = out
    return _COUNTRIES

def map_xy(lon, lat):
    x0, x1, y0, y1 = MAP_BOX
    k = (W - 8) / (x1 - x0)
    return 4 + (lon - x0) * k, 4 + (y1 - lat) * k

def svg_map(f):  # f: {'highlight': [영문 국가명], 'marks': [{'label','lon','lat','kind':'pin'|'tag'}]}
    x0, x1, y0, y1 = MAP_BOX
    w, h = W, round((y1 - y0) * (W - 8) / (x1 - x0)) + 8
    land = ''
    hi = set(f.get('highlight', []))
    for name, rings in _countries().items():
        if name == 'Antarctica':
            continue
        d = ''
        for r in rings:
            u, off = [], 0.0  # 날짜변경선을 넘는 고리는 경도를 이어 붙인 뒤 ±360도 옮긴 것도 함께 그린다
            for i, (lo, la) in enumerate(r):
                if i and abs(lo + off - u[-1][0]) > 180:
                    off += 360 if lo + off < u[-1][0] else -360
                u.append((lo + off, la))
            for sh in (0, 360, -360):
                d += 'M' + 'L'.join(f'{px:.1f},{py:.1f}' for px, py in (map_xy(lo + sh, la) for lo, la in u)) + 'Z'
        fill, stroke = ('#495057', '#fff') if name in hi else ('#e3e6ea', '#9aa0a6')
        land += f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width=".6"/>'
    marks = ''
    for m in f.get('marks', []):
        x, y = map_xy(m['lon'], m['lat'])
        pin = m.get('kind', 'pin') == 'pin'
        marks += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{"#c92a2a" if pin else "#fff"}" stroke="{"#fff" if pin else "#212529"}" stroke-width="1.5"/>'
                  + text(x, y + 5, m['label'], 15, True, extra=f'fill="{"#fff" if pin else "#000"}"'))
    return w, h, f'<defs><clipPath id="c"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath></defs><g clip-path="url(#c)">{land}</g>{marks}'


DRAW = {'table': svg_table, 'transition': svg_transition, 'pyramid': svg_pyramid, 'map': svg_map}

def has_korean_font():
    try:
        return bool(subprocess.run(['fc-list', ':lang=ko'], capture_output=True, text=True).stdout.strip())
    except OSError:  # fc-list가 없는 환경
        return False

def render(specs, workdir):  # workdir: 이 생성기 전용 폴더 이름(예: 'society_mocks')
    fig_dir = os.path.join(FIG_ROOT, workdir)
    svgs = []
    for sp in specs:
        w, h, body = DRAW[sp['type']](sp)
        svgs.append(f'<svg id="f{len(svgs)}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}" fill="#000">'
                    f'<rect x="0" y="0" width="{w}" height="{h}" fill="#fff"/>{body}</svg>')
    os.makedirs(fig_dir, exist_ok=True)
    with open(os.path.join(fig_dir, 'figs.html'), 'w', encoding='utf-8') as fh:
        fh.write('<!doctype html><meta charset="utf-8"><body style="margin:0;background:#fff">'
                 + ''.join(f'<div style="margin:0 0 8px">{x}</div>' for x in svgs).replace('<svg', '<svg style="display:block"') + '</body>')
    subprocess.run(['node', os.path.join(HERE, 'shot.cjs'), fig_dir, str(len(svgs))], check=True, cwd=fig_dir)
    if not has_korean_font():
        print('경고: 한글 글꼴이 없어 그림의 글자가 □로 찍혔을 수 있습니다(fc-list :lang=ko 결과 없음). Noto Sans CJK KR 등을 설치하세요.', file=sys.stderr)
    from PIL import Image
    out = []
    for i in range(len(svgs)):
        im = Image.open(os.path.join(fig_dir, f'f{i}.png')).convert('RGBA')
        bg = Image.new('RGB', im.size, 'white')
        bg.paste(im, mask=im.split()[3])
        buf = io.BytesIO()
        bg.save(buf, 'JPEG', quality=80, optimize=True)
        out.append('data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode())
        assert len(out[-1]) <= 300_000, ('그림이 너무 크다', i, len(out[-1]))
    return out
