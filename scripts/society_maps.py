"""세계 지도 문제: 국제 분쟁이 일어난 곳 맞히기, 석유·석탄·천연가스 주요 국가의 위치 맞히기.
society_mocks2.py가 불러 쓴다(회차마다 지도 문제 1개: 짝수 회차는 분쟁, 홀수 회차는 에너지).
국가 경계: scripts/data/countries-110m.json (Natural Earth, world-atlas 2.0.2, 퍼블릭 도메인)."""
import math, itertools
import society_mocks as M

place, jo, LAB = M.place, M.jo, M.LAB
SRC = '(BP, 2022 자료 기준)'

EN = {'미국': 'United States of America', '사우디아라비아': 'Saudi Arabia', '러시아': 'Russia', '캐나다': 'Canada', '이라크': 'Iraq', '중국': 'China',
      '인도': 'India', '인도네시아': 'Indonesia', '오스트레일리아': 'Australia', '콜롬비아': 'Colombia', '일본': 'Japan', '대한민국': 'South Korea',
      '이란': 'Iran', '카타르': 'Qatar', '노르웨이': 'Norway', '멕시코': 'Mexico', '아랍에미리트': 'United Arab Emirates'}
LP = {'미국': (-98, 39), '사우디아라비아': (44, 24), '러시아': (90, 62), '캐나다': (-105, 58), '이라크': (43.5, 33), '중국': (103, 35), '인도': (79, 22),
      '인도네시아': (116, -2), '오스트레일리아': (134, -25), '콜롬비아': (-73, 4), '일본': (138, 37), '대한민국': (127.8, 36.3), '이란': (54, 32),
      '카타르': (51.2, 25.3), '노르웨이': (9, 61.5), '멕시코': (-102, 23), '아랍에미리트': (54, 23.8)}

# (이름, 원인, 핀 위치(경도, 위도), 지도에서 색칠할 나라)
CONF = [('북아일랜드 분쟁', '개신교와 가톨릭 간의 종교 갈등이다', (-6.5, 54.6), 'United Kingdom'),
        ('카슈미르 분쟁', '인도와 파키스탄 국경 지대에서 일어난 영토 및 종교 분쟁이다', (74.8, 34.0), None),
        ('나이지리아 분쟁', '남부의 크리스트교와 북부의 이슬람교 간의 갈등이다', (8.0, 9.5), 'Nigeria'),
        ('시리아 내전', '정부군과 반군의 대립에 수니파와 시아파 간 종파 갈등이 겹쳤다', (38.5, 35.0), 'Syria'),
        ('이스라엘-팔레스타인 분쟁', '이스라엘과 팔레스타인 사람들 간의 종교·민족·영토 갈등이다', (35.0, 31.8), None),
        ('댜오위다오(센카쿠 열도) 분쟁', '동중국해 남부의 8개 섬을 둘러싼 일본·중국·타이완 사이의 영유권 분쟁이다', (123.5, 25.7), None),
        ('남중국해(난사 군도) 분쟁', '자원을 둘러싼 주변 국가 간의 영유권 분쟁이다', (114.0, 10.0), None),
        ('미얀마 내전', '군부와 민주화 세력의 대립에 소수 민족인 로힝야족에 대한 군부의 박해가 더해졌다', (96.0, 21.0), 'Myanmar'),
        ('멕시코 분쟁', '마약 카르텔과 이를 제압하려는 정부군·시민 자경단 사이에 발생한 분쟁이다', (-102.0, 23.0), 'Mexico'),
        ('우크라이나-러시아 전쟁', '두 나라의 국경 지대에서 전투가 시작되면서 발생한 전쟁이다', (31.0, 49.0), 'Ukraine')]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def spaced(points, gap):
    return all(dist(a, b) >= gap for a, b in itertools.combinations(points, 2))


def facts():  # {나라: [(자원, 부문, 순위)]} 순위는 1~3위만
    out = {}
    for res, cats in M.ENERGY.items():
        for cat, lst in cats.items():
            for r, (c, p) in enumerate(lst[:3], 1):
                out.setdefault(c, []).append((res, cat, r))
    return out


def rank_of(res, cat, c):
    names = [x for x, _ in M.ENERGY[res][cat]]
    return names.index(c) + 1 if c in names else None


# ── 에너지: 지도에서 순위 국가 찾기 ──
def map_rank(rng, t, used):
    cands = [(res, cat, r) for res in M.ENERGY for cat in M.ENERGY[res] for r in (1, 2, 3) if M.ENERGY[res][cat][r - 1][0] in EN]
    res, cat, r = sorted(cands, key=lambda x: used[x] + rng.random())[0]
    used[(res, cat, r)] += 1
    c = M.ENERGY[res][cat][r - 1][0]
    pool = [x for x in EN if x != c]
    others = rng.sample(pool, 4)
    order = others[:t] + [c] + others[t:]
    marks = [dict(label=LAB[i][1], lon=LP[x][0], lat=LP[x][1], kind='tag') for i, x in enumerate(order)]
    if not spaced([LP[x] for x in order], 20):
        raise M.Retry
    fig = dict(type='map', highlight=[EN[x] for x in order], marks=marks)
    q = f'지도에 표시된 (가)~(마) 국가 중 {res} {cat}량 {r}위 국가는? {SRC}'
    ch = LAB[:5]
    ex = ', '.join(f'{LAB[i]} {x}' for i, x in enumerate(order)) + f'. {res} {cat}: ' + ' > '.join(f'{x}' for x, _ in M.ENERGY[res][cat]) + f'. {r}위는 {c}이다.'
    return q, ch, ex, 8, fig


# ── 에너지: 표시된 상위 3개국이 어떤 자원인지 ──
def map_res(rng, t, used):
    cat = rng.choice(['생산', '수출', '수입'])
    res = sorted(M.ENERGY, key=lambda x: used[('res', cat, x)] + rng.random())[0]
    used[('res', cat, res)] += 1
    top = [x for x, _ in M.ENERGY[res][cat][:3]]
    if not all(x in EN for x in top) or not spaced([LP[x] for x in top], 20):
        raise M.Retry
    assert len({tuple(sorted(x for x, _ in M.ENERGY[r2][cat][:3])) for r2 in M.ENERGY}) == 3  # 부문마다 상위 3개국 조합이 자원별로 달라야 한다
    fig = dict(type='map', highlight=[EN[x] for x in top],
               marks=[dict(label=LAB[i][1], lon=LP[x][0], lat=LP[x][1], kind='tag') for i, x in enumerate(top)])
    q = f'지도에 표시된 (가)~(다) 국가는 어떤 에너지 자원의 {cat}량 상위 3개국이다. 이 자원으로 옳은 것은? {SRC}'
    ch = place(rng, res, [x for x in M.ENERGY if x != res] + ['원자력', '재생 에너지'], t)
    ex = f'{res} {cat}: ' + ' > '.join(f'{x} {p}%' if p is not None else x for x, p in M.ENERGY[res][cat]) + f'. 상위 3개국은 {", ".join(top)}이다.'
    return q, ch, ex, 8, fig


# ── 에너지: 지도의 한 나라에 대한 설명 ──
def map_stmt(rng, t, used):
    F = facts()
    c = sorted([x for x in F if x in EN], key=lambda x: used[('c', x)] + rng.random())[0]
    used[('c', c)] += 1
    res, cat, r = rng.choice(F[c])
    right = f'{res} {cat}량 {r}위 국가이다.'
    wrongs = []
    for a in M.ENERGY:
        for b in M.ENERGY[a]:
            for k in (1, 2, 3):
                if rank_of(a, b, c) != k:
                    wrongs.append(f'{a} {b}량 {k}위 국가이다.')
    ch = place(rng, right, rng.sample(wrongs, 4), t)
    fig = dict(type='map', highlight=[EN[c]], marks=[dict(label='가', lon=LP[c][0], lat=LP[c][1], kind='tag')])
    q = f'지도에 표시된 (가) 국가에 대한 설명으로 옳은 것은? {SRC}'
    ex = f'(가)는 {c}이다. ' + ', '.join(f'{a} {b} {k}위' for a, b, k in F[c]) + '.'
    return q, ch, ex, 8, fig


# ── 분쟁: 표시된 곳에서 일어나는 분쟁 이름 ──
def map_conf_name(rng, t, used):
    i = sorted(range(len(CONF)), key=lambda k: used[('cn', k)] + rng.random())[0]
    used[('cn', i)] += 1
    name, desc, pos, country = CONF[i]
    far = [c[0] for k, c in enumerate(CONF) if k != i and dist(c[2], pos) >= 25]
    if len(far) < 4:
        raise M.Retry
    fig = dict(type='map', highlight=[country] if country else [], marks=[dict(label='가', lon=pos[0], lat=pos[1], kind='pin')])
    q = '지도의 (가) 지역에서 일어난 국제 분쟁으로 옳은 것은?'
    ch = place(rng, name, rng.sample(far, 4), t)
    return q, ch, f'{name}: {desc}.', 6, fig


# ── 분쟁: 설명에 해당하는 분쟁이 일어난 곳을 지도에서 찾기 ──
def map_conf_desc(rng, t, used):
    i = sorted(range(len(CONF)), key=lambda k: used[('cd', k)] + rng.random())[0]
    used[('cd', i)] += 1
    others = rng.sample([k for k in range(len(CONF)) if k != i], 4)
    order = others[:t] + [i] + others[t:]
    pts = [CONF[k][2] for k in order]
    if not spaced(pts, 22):
        raise M.Retry
    fig = dict(type='map', highlight=[CONF[k][3] for k in order if CONF[k][3]],
               marks=[dict(label=LAB[j][1], lon=CONF[k][2][0], lat=CONF[k][2][1], kind='pin') for j, k in enumerate(order)])
    q = f'다음 설명에 해당하는 국제 분쟁이 일어난 곳을 지도의 (가)~(마)에서 고른 것은?\n\n"{CONF[i][1]}."'
    ex = f'{CONF[i][0]}: {CONF[i][1]}. 지도의 ' + ', '.join(f'{LAB[j]} {CONF[k][0]}' for j, k in enumerate(order)) + '.'
    return q, LAB[:5], ex, 6, fig


ENERGY_MAPS = [map_rank, map_res, map_stmt]
CONF_MAPS = [map_conf_desc, map_conf_name]
