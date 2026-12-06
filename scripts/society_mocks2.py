"""통합사회2 실전 모의고사 11~20회 생성기: 국제(무역·세계화·평화) 비중을 늘리고, 비교 우위·합리적 선택은 줄이고,
회차마다 문제 유형 구성이 다르게 짠다. 문제 틀(Gen, TF, 에너지 표)은 society_mocks.py를 가져다 쓴다.
Run: python3 -I scripts/society_mocks2.py  ->  scripts/out/society_mock11..20.json
(1~10회가 scripts/out에 있으면 그 문제와 겹치지 않게 만든다.)"""
import json, os, random, sys, itertools, glob
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I는 스크립트 폴더를 경로에 넣지 않는다
import society_mocks as M
import figs

place, bogi_choices, jo, BK, LAB, Retry = M.place, M.bogi_choices, M.jo, M.BK, M.LAB, M.Retry
FIRST, LAST = 11, 20

# ── 새 개념 문장: (단원, 옳은 문장, 살짝 틀린 문장). 프린트 44~52쪽 ──
M.TF.extend([
 (5, '각국의 화폐 제도와 통화 단위가 달라 국제 거래에는 불편함이 따른다', '각국이 같은 화폐를 쓰기 때문에 국제 거래에는 불편함이 없다'),
 (5, '국가마다 보유한 생산 요소의 종류와 양이 달라 국제 분업과 무역이 발생한다', '국가마다 보유한 생산 요소의 종류와 양이 같아 국제 분업과 무역이 발생한다'),
 (5, '지리적으로 인접하거나 경제적 상호 의존도가 높은 국가들은 경제 협력체나 경제 블록을 형성하기도 한다', '지리적으로 인접한 국가들은 서로 경제 협력체를 만들지 않고 무역을 금지한다'),
 (5, '무역으로 기업은 규모의 경제를 실현하고 해외 기업과 경쟁하며 성장할 수 있다', '무역으로 기업은 해외 기업과의 경쟁에서 벗어나 국내 시장만 보호받게 된다'),
 (5, '수입 할당제는 국가 간 교역을 통제하는 보호 무역 정책이다', '수입 할당제는 국가 간 자유 무역을 확대하는 정책이다'),
 (5, '절대 우위론은 애덤 스미스가 주장하였다', '절대 우위론은 리카도가 주장하였다'),
 (5, '국가 간 상대적 생산비의 차이는 국제 분업과 무역이 발생하는 이유이다', '국가 간 상대적 생산비의 차이가 없어야 국제 분업과 무역이 발생한다'),
 (5, '무역을 하면 무역 당사국 모두에게 이익이 발생하여 상호 의존성이 커진다', '무역을 하면 무역 당사국 중 한쪽만 이익을 얻어 상호 의존성이 줄어든다'),
 (6, '다국적 기업의 본사는 자본, 정보, 우수한 전문 인력을 확보하기 유리한 선진국에 주로 입지한다', '다국적 기업의 본사는 저렴한 노동력을 확보하기 위해 개발도상국에 주로 입지한다'),
 (6, '다국적 기업의 연구소는 대학과 연구 시설이 밀집한 선진국에 주로 입지한다', '다국적 기업의 연구소는 저렴한 노동력이 풍부한 개발도상국에 주로 입지한다'),
 (6, '세계화로 선진국의 문화가 보편화되면서 각 사회의 고유한 문화가 사라지기도 한다', '세계화로 각 사회의 고유한 문화가 더욱 다양하게 보존되고 선진국 문화는 줄어든다'),
 (6, '유네스코 문화 다양성 선언은 문화의 획일화에 대응하려는 국제 사회의 노력이다', '유네스코 문화 다양성 선언은 국가 간 빈부 격차를 줄이기 위한 공적 개발 원조 제도이다'),
 (6, '공적 개발 원조(ODA)와 기술 이전은 국가 간 빈부 격차를 줄이려는 노력이다', '공적 개발 원조(ODA)와 기술 이전은 문화의 획일화를 줄이려는 노력이다'),
 (6, '선진국은 금융 서비스업이나 첨단 기술 산업에 집중하여 소득 수준이 높다', '선진국은 값싼 노동력을 이용한 농업과 제조업에 집중하여 소득 수준이 높다'),
 (6, '칸트는 국제 분쟁이 상대방에 대한 무지나 오해, 동맹이나 비밀 외교 등으로 발생한다고 보았다', '칸트는 국제 분쟁이 세력 균형이 무너지지 않아 발생한다고 보았다'),
 (6, '모겐소는 국제 정치를 주권 국가 간의 권력을 둘러싼 투쟁으로 보았다', '모겐소는 국제 정치를 국가 간의 도덕성과 보편적 우호 관계로 해결된다고 보았다'),
 (6, '직접적 폭력이 없어도 차별 제도가 남아 있다면 진정한 평화가 실현되었다고 보기 어렵다', '직접적 폭력만 없다면 구조적·문화적 폭력이 있어도 진정한 평화가 실현된 것이다'),
 (6, '국가는 외교를 통해 자국의 이익을 최우선으로 추구하는 국제 사회의 기본적인 행위 주체이다', '국가는 국제 사회에서 개인이나 민간단체의 주도로 만들어진 자발적인 행위 주체이다'),
 (6, '정부 간 국제 기구는 각 나라의 정부를 회원으로 하여 결성된 국제 협력체이다', '정부 간 국제 기구는 개인이나 민간단체의 주도로 만들어진 자발적인 조직이다'),
 (6, '칸트가 말한 환대는 이방인이 낯선 땅에 도착했을 때 적으로 간주되지 않는 것이다', '칸트가 말한 환대는 이방인이 낯선 땅에 도착하면 먼저 경계하고 막는 것이다'),
 (6, '세계 시민은 국제 활동과 정책 수립에 참여하여 세계 평화 문제를 해결하는 데 기여할 수 있다', '세계 시민은 국가와 국제기구의 활동을 비판하지 않고 무조건 따라야 한다'),
 (6, '세계 도시에는 대형 금융 기관이 밀집하고 전문화된 생산자 서비스업이 발달한다', '세계 도시에는 소비자 서비스업이 줄어들고 대형 금융 기관이 빠져나간다'),
 (6, '공간적 분업은 다국적 기업이 각 기능을 가장 잘 수행할 수 있는 지역에 자리 잡게 하는 것이다', '공간적 분업은 다국적 기업이 본사, 연구소, 생산 공장을 한 지역에 모아 두는 것이다'),
])

# ── 기존 1~10회와 겹치지 않게: 이미 나간 문제는 SEEN에, 이미 쓴 개념 문장은 USE에 반영 ──
def preload():
    for f in sorted(glob.glob(os.path.join(M.OUT, 'society_mock*.json'))):
        n = int(os.path.basename(f)[12:-5])
        if n >= FIRST:
            continue
        for q in json.load(open(f, encoding='utf-8'))['questions']:
            M.SEEN.add(q['question'] + '|' + '|'.join(sorted(q['choices'])))
            for r in M.TF:
                if r[1] in q['question'] or r[2] in q['question']:
                    M.USE[r[1]] += 1


# ───────── 새 문제 유형 ─────────
ACTORS = {
 '정부 간 국제 기구': (['국제 연합(UN)', '세계 보건 기구(WHO)', '세계 무역 기구(WTO)', '경제 협력 개발 기구(OECD)', '국제 통화 기금(IMF)'],
                  ['각 나라의 정부를 회원으로 하여 결성된 국제 협력체이다', '국제 조약이나 규범을 만들고 국가들 사이의 이해관계를 조정한다', '분쟁 지역에 군대를 파견하는 등 국제 평화 유지 활동을 한다']),
 '국제 비정부 기구': (['그린피스', '국제 앰네스티', '국경 없는 의사회'],
                 ['개인이나 민간단체의 주도로 만들어진 자발적인 조직이다', '환경 보호, 인권 보장, 보건 등 국제 사회의 보편적 가치를 위해 활동한다', '국제적 연대 활동으로 지구촌 공동의 문제를 제기한다']),
 '국가 내부적 행위체': (['지방 자치 단체', '소수 인종', '소수 민족'], []),
 '국제적으로 영향력 있는 개인': (['전직 국가 원수', '교황', '지식인', '종교인', '연예인', '운동선수'], []),
}
ACTOR_LABELS = ['국가'] + list(ACTORS)

VIOLENCE = {
 '직접적 폭력': ['전쟁', '테러', '살인과 상해', '범죄'],
 '구조적 폭력': ['빈곤', '정치적 압박', '경제적 착취', '불평등'],
 '문화적 폭력': ['성차별을 강조하는 언어', '폭력을 정당화하는 특정 종교', '폭력을 정당화하는 철학', '폭력을 정당화하는 신념'],
}

MNC = [('본사', ['의사 결정과 관리 기능을 담당한다', '자본, 정보, 우수한 전문 인력을 확보하기 유리한 곳에 주로 입지한다']),
       ('연구소', ['핵심 기술과 디자인을 개발하는 기능을 담당한다', '대학과 연구 시설이 밀집하고 쾌적한 연구 환경을 갖춘 곳에 주로 입지한다']),
       ('생산 공장', ['제품을 생산하는 기능을 담당한다', '저렴한 노동력을 확보할 수 있는 곳에 주로 입지한다'])]

PROB = {  # 세계화로 나타난 문제: (특징 2개, 해결 방안들, 이름)
 '문화의 획일화': (['문화를 상품화하여 수출하는 과정에서 문화의 다양성이 저해된다', '선진국의 문화가 보편화되고 각 사회의 고유한 문화가 사라지기도 한다'],
              ['자국 문화의 정체성을 유지하면서 외래문화를 능동적으로 수용한다', '유네스코 문화 다양성 선언과 같은 국제 사회의 노력에 동참한다', '문화를 단순한 소비 상품으로 대하지 않는다']),
 '국가 간 빈부 격차': (['선진국은 금융 서비스업이나 첨단 기술 산업에 집중하여 소득 수준이 높다', '개발도상국은 값싼 노동력으로 부가 가치가 낮은 제조업이나 농업에 집중하여 소득 수준이 낮다'],
                 ['국제기구와 선진국이 공적 개발 원조(ODA)와 기술 이전을 확대한다', '개발도상국이 자국에 적합한 성장 동력을 발굴한다', '공정 무역과 공정 여행 같은 윤리적 소비를 확대한다', '다국적 기업에 공정한 세금을 부과한다']),
 '보편 윤리와 특수 윤리 간의 갈등': (['유럽 연합 회원국의 난민 수용 문제나 이슬람 세계의 히잡 착용 논란에서 나타난다', '자유와 평등 같은 보편적 가치와 특정 집단 내에서 중요하게 여기는 가치가 충돌한다'],
                          ['보편 윤리를 존중하는 가운데 각 사회의 특수 윤리를 성찰한다', '특수 윤리라도 인간의 존엄성이나 자유, 평등 같은 보편 가치를 무시하는 행위는 인정하지 않는다']),
}
PROB_LABELS = list(PROB) + ['유해 물질과 전염병의 확산', '자원 소비량 증가에 따른 자원 고갈']

CONFLICTS = [('북아일랜드 분쟁', '개신교와 가톨릭 간의 종교 갈등이다'), ('카슈미르 분쟁', '인도와 파키스탄 국경 지대에서 일어난 영토 및 종교 분쟁이다'),
             ('나이지리아 분쟁', '남부의 크리스트교와 북부의 이슬람교 간의 갈등이다'), ('시리아 내전', '정부군과 반군의 대립에 수니파와 시아파 간 종파 갈등이 겹쳤다'),
             ('이스라엘-팔레스타인 분쟁', '이스라엘과 팔레스타인 사람들 간의 종교·민족·영토 갈등이다'),
             ('댜오위다오(센카쿠 열도) 분쟁', '동중국해 남부의 8개 섬을 둘러싼 일본·중국·타이완 사이의 영유권 분쟁이다'),
             ('남중국해(난사 군도) 분쟁', '자원을 둘러싼 주변 국가 간의 영유권 분쟁이다'),
             ('미얀마 내전', '군부와 민주화 세력의 대립에 소수 민족인 로힝야족에 대한 군부의 박해가 더해졌다'),
             ('멕시코 분쟁', '마약 카르텔과 이를 제압하려는 정부군·시민 자경단 사이에 발생한 분쟁이다'),
             ('우크라이나-러시아 전쟁', '두 나라의 국경 지대에서 전투가 시작되면서 발생한 전쟁이다')]

CITY = [('런던', 1592.4), ('뉴욕', 1505.9), ('도쿄', 1367.2), ('파리', 1356.9), ('싱가포르', 1233.8), ('암스테르담', 1226.5),
        ('서울', 1189.1), ('베를린', 1182.9), ('멜버른', 1157.2), ('상하이', 1133.8)]

EFF = [  # (환율 상승 시 참인 문장, 환율 상승 시 거짓인 문장)
    ('수출품의 외화 표시 가격이 내려간다', '수출품의 외화 표시 가격이 올라간다'),
    ('수입품의 원화 표시 가격이 올라간다', '수입품의 원화 표시 가격이 내려간다'),
    ('달러로 빌린 외채의 원화 환산액이 늘어난다', '달러로 빌린 외채의 원화 환산액이 줄어든다'),
    ('미국에 유학 중인 자녀를 둔 부모의 송금 부담이 커진다', '미국에 유학 중인 자녀를 둔 부모의 송금 부담이 줄어든다'),
    ('우리나라 사람의 해외여행이 줄어든다', '우리나라 사람의 해외여행이 늘어난다'),
    ('우리나라를 찾는 외국인 관광객이 늘어난다', '우리나라를 찾는 외국인 관광객이 줄어든다'),
    ('수입 원자재 가격이 올라 국내 물가가 오를 수 있다', '수입 원자재 가격이 내려 국내 물가가 내릴 수 있다'),
]

DUELS = {
 'realism': dict(intro='다음은 국제 관계를 바라보는 두 관점이다.', names=('현실주의', '이상주의'),
   quotes=(['국제 정치는 주권 국가 간의 권력을 둘러싼 투쟁이다.', '국가는 이기적인 개인과 같은 존재여서, 힘의 논리가 지배하는 국제 사회에서 행동한다.'],
           ['국제 분쟁은 상대방에 대한 무지나 오해에서 비롯되므로 이를 풀면 해결할 수 있다.', '국제 사회에서도 국가 간의 도덕성과 보편적 우호 관계를 바탕으로 영원한 평화를 만들 수 있다.']),
   preds=(['평화가 세력 균형으로 유지된다고 본다', '국가의 목표를 자국의 이익과 생존으로 본다', '다른 국가를 자국의 생존을 위협할 수 있는 잠재적 위협으로 본다', '전쟁과 무력행사를 정당화할 위험이 있다는 비판을 받는다'],
          ['국가도 이성적이고 합리적이라고 본다', '평화가 국가 간의 신뢰와 이성적 대화, 협력으로 만들어진다고 본다', '분쟁 해결에 국가뿐 아니라 다양한 주체의 노력이 필요하다고 본다', '현실의 국가 간 경쟁이나 갈등을 설명하기 어렵다는 비판을 받는다']), topic=6),
 'trade_view': dict(intro='다음은 국가 간 무역을 바라보는 두 입장이다.', names=('자유 무역', '보호 무역'),
   quotes=(['무역 장벽을 낮추면 세계 전체의 이익이 커지므로 시장을 최대한 열어야 한다.', '정부가 간섭하지 않고 비교 우위 산업이 스스로 성장하도록 두어야 한다.'],
           ['모든 나라가 같은 조건에서 경쟁하는 것이 아니므로 정부의 개입으로 자국 산업을 지켜야 한다.', '자국 산업이 외국 기업과 대등하게 경쟁할 힘을 기를 때까지는 시장 개방의 속도를 늦춰야 한다.']),
   preds=(['해외 기업과의 경쟁으로 국내 산업의 경쟁력이 높아진다고 본다', '규모의 경제를 실현할 수 있다고 본다', '특화와 교환으로 세계 전체의 생산량이 늘어난다고 본다', '소비자가 다양한 상품을 질 좋고 저렴하게 선택할 수 있다고 본다'],
          ['관세 부과나 수입 할당제 같은 정부의 수입 규제가 필요하다고 본다', '경쟁력을 갖출 때까지 유치 산업을 보호해야 한다고 본다', '경쟁력이 약한 산업과 기업을 보호하여 실업을 예방할 수 있다고 본다', '선진국과 개발도상국 사이의 경제 격차 심화를 막을 수 있다고 본다']), topic=5),
}


class Gen2(M.Gen):
    # ── 국제 사회 행위 주체 ──
    def intl_actor(self, t):
        rng = self.rng
        kind = rng.choice(['ex2label', 'desc2ex', 'bogi'])
        if kind == 'ex2label':
            lab = rng.choice(list(ACTORS))
            a, b = rng.sample(ACTORS[lab][0], 2)
            q = f'다음 두 사례가 공통으로 해당하는 국제 사회의 행위 주체 유형은?\n\n㉠ {a}\n㉡ {b}'
            ch = place(rng, lab, [x for x in ACTOR_LABELS if x != lab], t)
            ex = f'{a}, {b}: {lab}. (국제 사회의 행위 주체: 국가, 정부 간 국제 기구, 국제 비정부 기구, 국가 내부적 행위체, 영향력 있는 개인)'
        elif kind == 'desc2ex':
            lab = rng.choice(['정부 간 국제 기구', '국제 비정부 기구'])
            d = rng.sample(ACTORS[lab][1], 2)
            q = '다음 설명에 해당하는 국제 사회의 행위 주체의 사례로 가장 적절한 것은?\n\n' + '\n'.join(f'• {x}' for x in d)
            right = rng.choice(ACTORS[lab][0])
            others = [e for k, (es, _) in ACTORS.items() if k != lab for e in es]
            ch = place(rng, right, rng.sample(others, 4), t)
            ex = f'{lab}: ' + ', '.join(ACTORS[lab][0]) + ' 등.'
        else:
            truth = [rng.random() < .5 for _ in range(4)]
            if not 1 <= sum(truth) <= 3:
                raise Retry
            labs = list(ACTORS)
            ex_pool = [(e, k) for k, (es, _) in ACTORS.items() for e in es]
            rows = rng.sample(ex_pool, 4)
            stm = []
            for (e, k), ok in zip(rows, truth):
                lab = k if ok else rng.choice([x for x in labs if x != k])
                stm.append(f'{e}의 유형은 {lab}이다')
            q = '국제 사회의 행위 주체에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?\n\n<보기>\n' + '\n'.join(f'{BK[i]}. {s}.' for i, s in enumerate(stm))
            ch = bogi_choices(rng, truth, t)
            ex = ' / '.join(f'{BK[i]}: ' + ('옳음' if ok else f'틀림 → {rows[i][1]}') for i, ok in enumerate(truth)) + '.'
        return q, ch, ex, 6

    # ── 폭력과 평화 ──
    def violence(self, t):
        rng = self.rng
        kind = rng.choice(['map3', 'which', 'peace', 'galtung'])
        types = list(VIOLENCE)
        if kind == 'map3':
            order = types[:]
            rng.shuffle(order)
            exs = {k: rng.choice(VIOLENCE[k]) for k in types}
            show = types[:]
            rng.shuffle(show)
            marks = ['㉠', '㉡', '㉢']
            q = '㉠~㉢에 해당하는 폭력의 유형을 옳게 짝지은 것은?\n\n' + '\n'.join(f'{marks[i]} {exs[show[i]]}' for i in range(3))
            correct = ', '.join(f'{marks[i]} {show[i]}' for i in range(3))
            perms = [', '.join(f'{marks[i]} {p[i]}' for i in range(3)) for p in itertools.permutations(types)]
            ch = place(rng, correct, perms, t)
            ex = '직접적 폭력(전쟁·테러·살인·상해·범죄) / 구조적 폭력(빈곤·정치적 압박·경제적 착취) / 문화적 폭력(성차별을 강조하는 언어, 폭력을 정당화하는 종교·철학).'
        elif kind == 'which':
            lab = rng.choice(types)
            right = rng.choice(VIOLENCE[lab])
            wrongs = [x for k in types if k != lab for x in VIOLENCE[k]]
            q = f'{lab}에 해당하는 사례로 가장 적절한 것은?'
            ch = place(rng, right, rng.sample(wrongs, 4), t)
            ex = f'{lab}의 사례: ' + ', '.join(VIOLENCE[lab]) + '.'
        elif kind == 'peace':
            direct = rng.random() < .3
            inner = rng.choice(['빈곤과 정치적 억압 같은 구조적 폭력', '성차별을 강조하는 언어 같은 문화적 폭력', '인종에 따른 차별 제도와 이를 정당화하는 사상'])
            if direct:
                q = f'갑국에서는 내전으로 전쟁과 테러 같은 직접적 폭력이 이어지고 있다. 갑국의 상태에 대한 설명으로 옳은 것은?'
                right = 'A'
            elif rng.random() < .5:
                q = f'을국에서는 전쟁과 테러 같은 직접적 폭력은 사라졌지만 {inner}이 남아 있다. 을국의 상태에 대한 설명으로 옳은 것은?'
                right = 'B'
            else:
                q = '병국에서는 직접적 폭력은 물론 구조적 폭력과 문화적 폭력까지 모두 해소되었다. 병국의 상태에 대한 설명으로 옳은 것은?'
                right = 'C'
            opts = {'A': '소극적 평화와 적극적 평화가 모두 실현되지 않았다',
                    'B': '소극적 평화는 실현되었으나 적극적 평화는 실현되지 않았다',
                    'C': '소극적 평화와 적극적 평화가 모두 실현되었다',
                    'D': '적극적 평화는 실현되었으나 소극적 평화는 실현되지 않았다',
                    'E': '직접적 폭력이 있어도 적극적 평화는 실현될 수 있다'}
            ch = place(rng, opts[right], [v for k, v in opts.items() if k != right], t)
            ex = '소극적 평화 = 직접적 폭력이 없는 상태, 적극적 평화 = 구조적·문화적 폭력까지 모두 없는 상태이다.'
        else:
            order = types[:]
            rng.shuffle(order)
            descs = {'직접적 폭력': '살인·상해와 같은 폭력', '구조적 폭력': '착취·억압과 같은 폭력', '문화적 폭력': '법·교육·종교·미디어 등을 통해 나머지 두 폭력을 정당화하는 폭력'}
            marks = ['㉠', '㉡', '㉢']
            q = '갈퉁이 분류한 폭력의 유형이다. ㉠~㉢에 해당하는 유형을 옳게 짝지은 것은?\n\n' + '\n'.join(f'{marks[i]} {descs[order[i]]}' for i in range(3))
            correct = ', '.join(f'{marks[i]} {order[i]}' for i in range(3))
            perms = [', '.join(f'{marks[i]} {p[i]}' for i in range(3)) for p in itertools.permutations(types)]
            ch = place(rng, correct, perms, t)
            ex = '갈퉁: 살인·상해 = 직접적 폭력, 착취·억압 = 구조적 폭력, 이를 정당화 = 문화적 폭력.'
        return q, ch, ex, 6

    # ── 갑·을 입장 비교(현실주의·이상주의, 자유·보호 무역) ──
    def duel(self, t, key):
        rng = self.rng
        d = DUELS[key]
        sides = [0, 1]
        rng.shuffle(sides)  # 갑이 어느 쪽인지
        gab, eul = sides
        qg, qe = rng.choice(d['quotes'][gab]), rng.choice(d['quotes'][eul])
        truth = [True] * rng.choice([1, 2, 2, 3])
        truth += [False] * (4 - len(truth))
        rng.shuffle(truth)
        used, stm = set(), []
        for ok in truth:
            who = rng.choice(['갑', '을'])
            side = gab if who == '갑' else eul
            pool = d['preds'][side if ok else 1 - side]
            p = rng.choice([x for x in pool if x not in used])
            used.add(p)
            stm.append(f'{who}은 {p}')
        q = (f'{d["intro"]}\n\n갑: "{qg}"\n을: "{qe}"\n\n갑, 을의 입장에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?\n\n<보기>\n'
             + '\n'.join(f'{BK[i]}. {s}.' for i, s in enumerate(stm)))
        ex = f'갑 = {d["names"][gab]}, 을 = {d["names"][eul]}. ' + ' / '.join(f'{BK[i]}: ' + ('옳음' if ok else '틀림') for i, ok in enumerate(truth)) + '.'
        return q, bogi_choices(rng, truth, t), ex, d['topic']

    def realism(self, t):
        return self.duel(t, 'realism')

    def trade_view(self, t):
        return self.duel(t, 'trade_view')

    # ── 다국적 기업의 공간적 분업 ──
    def mnc(self, t):
        rng = self.rng
        order = list(range(3))
        rng.shuffle(order)
        q = '다음은 다국적 기업의 공간적 분업을 나타낸 것이다. (가)~(다)에 해당하는 기능을 옳게 짝지은 것은?\n\n' + '\n'.join(
            f'{LAB[i]} {rng.choice(MNC[order[i]][1])}' for i in range(3))
        names = [m[0] for m in MNC]
        correct = ', '.join(f'{LAB[i]} {names[order[i]]}' for i in range(3))
        perms = [', '.join(f'{LAB[i]} {names[p[i]]}' for i in range(3)) for p in itertools.permutations(range(3))]
        ch = place(rng, correct, perms, t)
        return q, ch, '본사 = 의사 결정·관리, 연구소 = 핵심 기술·디자인 개발, 생산 공장 = 생산(저렴한 노동력, 주로 개발도상국).', 6

    # ── 세계화의 문제와 해결 ──
    def glob_prob(self, t):
        rng = self.rng
        if rng.random() < .5:
            name = rng.choice(list(PROB))
            q = '다음은 세계화로 나타난 문제를 설명한 것이다. 이 문제를 해결하기 위한 노력으로 가장 적절한 것은?\n\n' + '\n'.join(f'• {x}' for x in PROB[name][0])
            right = rng.choice(PROB[name][1])
            wrongs = [s for k, (_, ss) in PROB.items() if k != name for s in ss]
            ch = place(rng, right, rng.sample(wrongs, 4), t)
            ex = f'{name}의 해결 방안: ' + ' / '.join(PROB[name][1]) + '.'
        else:
            name = rng.choice(list(PROB))
            sols = rng.sample(PROB[name][1], 2)
            q = '다음은 세계화로 나타난 문제를 해결하기 위한 노력이다. 이 노력으로 해결하려는 문제로 가장 적절한 것은?\n\n' + '\n'.join(f'• {x}' for x in sols)
            ch = place(rng, name, [x for x in PROB_LABELS if x != name], t)
            ex = f'{name}: ' + ' / '.join(PROB[name][0]) + '.'
        return q, ch, ex, 6

    # ── 국제 분쟁: 설명 → 분쟁 이름 ──
    def conflict2(self, t):
        rng = self.rng
        rows = rng.sample(CONFLICTS, 5)
        n, c = rows[0]
        q = f'다음 설명에 해당하는 국제 분쟁은?\n\n• {c}'
        ch = place(rng, n, [r[0] for r in rows[1:]] + [r[0] for r in CONFLICTS if r[0] != n], t)
        return q, ch, f'{n}: {c}.', 6

    # ── 그림: 세계 도시 경쟁력 순위 표 ──
    def city_rank(self, t):
        rng = self.rng
        k = rng.choice([6, 7, 8])
        idx = sorted(rng.sample(range(10), k))
        rows = [(i + 1, CITY[i][0], CITY[i][1]) for i in idx]
        neg = rng.random() < .35
        T, F_ = [], []
        for _ in range(8):
            (ra, a, sa), (rb, b, sb) = rng.sample(rows, 2)
            (T if sa > sb else F_).append(f'{a}의 종합 점수는 {b}보다 높다')
            d = round(abs(sa - sb), 1)
            T.append(f'{jo(a, "과", "와")} {b}의 종합 점수 차는 {d}점이다')
            F_.append(f'{jo(a, "과", "와")} {b}의 종합 점수 차는 {round(d + rng.choice([-1, 1]) * rng.choice([5, 10, 20]), 1)}점이다')
            hi, lo = (a, b) if ra < rb else (b, a)
            gap = abs(ra - rb)
            T.append(f'{hi}의 순위는 {lo}보다 {gap}단계 높다')
            F_.append(f'{hi}의 순위는 {lo}보다 {gap + rng.choice([1, 2])}단계 높다')
            F_.append(f'{lo}의 순위는 {hi}보다 {gap}단계 높다')
        cut = rng.choice([1200, 1300, 1400])
        cnt = sum(1 for r in rows if r[2] >= cut)
        T.append(f'종합 점수가 {cut:,}점 이상인 도시는 {cnt}곳이다')
        F_ += [f'종합 점수가 {cut:,}점 이상인 도시는 {cnt + e}곳이다' for e in (-1, 1, 2) if cnt + e >= 0]
        T, F_ = list(dict.fromkeys(T)), list(dict.fromkeys(F_))
        if neg:
            if len(T) < 4 or not F_:
                raise Retry
            right = rng.choice(F_)
            ch = place(rng, right + '.', [x + '.' for x in rng.sample(T, 4)], t)
            q = '표는 세계 도시 경쟁력 순위(모리 재단, 2022)의 일부이다. 이에 대한 설명으로 옳지 않은 것은?'
        else:
            if len(F_) < 4 or not T:
                raise Retry
            right = rng.choice(T)
            ch = place(rng, right + '.', [x + '.' for x in rng.sample(F_, 4)], t)
            q = '표는 세계 도시 경쟁력 순위(모리 재단, 2022)의 일부이다. 이에 대한 설명으로 옳은 것은?'
        fig = dict(type='table', unit='(단위: 점)', header=['순위', '도시', '종합 점수'], rows=[[str(r), c, f'{s:,.1f}'] for r, c, s in rows])
        ex = '세계 도시 경쟁력 점수: ' + ', '.join(f'{c} {s}' for _, c, s in rows) + f'. 정답: {right}.'
        return q, ch, ex, 6, fig

    # ── 그림: 원/달러 환율 표 ──
    def fx_table(self, t):
        rng = self.rng
        r1 = rng.choice([1000, 1100, 1200, 1300])
        step = rng.choice([100, 150, 200, 250])
        up = rng.random() < .5
        r2 = r1 + step if up else r1 - step
        fig = dict(type='table', unit='(단위: 원)', header=['구분', 'A 시점', 'B 시점'], rows=[['원/달러 환율', f'{r1:,}', f'{r2:,}']])
        if rng.random() < .5:
            u = rng.choice([30, 40, 60, 70, 80, 120, 200])
            amt = step * u
            word = '증가' if up else '감소'
            right = f'{amt:,}원 {word}'
            cands = [f'{amt:,}원 {"감소" if up else "증가"}', f'{r2 * u:,}원 {word}', f'{amt * 2:,}원 {word}', f'{u * step // 10:,}원 {word}', f'{r1 * u:,}원 {word}', f'{(amt // 2):,}원 {word}']
            ch = place(rng, right, cands, t)
            q = f'표는 원/달러 환율의 변화를 나타낸 것이다. 미국산 {u}달러짜리 상품을 수입할 때, A 시점과 비교한 B 시점의 원화 지불액 변화로 옳은 것은? (단, 환율 이외의 조건은 고려하지 않는다.)'
            ex = f'환율 {"상승" if up else "하락"}({r1:,}→{r2:,}원): {u}달러 × {step}원 = {amt:,}원 {word}.'
            return q, ch, ex, 4, fig
        rows = rng.sample(EFF, 4)
        truth = [True] * rng.choice([2, 2, 3]) + [False]
        truth = (truth + [False] * 4)[:4]
        rng.shuffle(truth)
        stm = [(r[0] if up else r[1]) if ok else (r[1] if up else r[0]) for r, ok in zip(rows, truth)]
        q = ('표는 원/달러 환율의 변화를 나타낸 것이다. A 시점에서 B 시점으로 바뀔 때 나타날 현상으로 옳은 것만을 <보기>에서 있는 대로 고른 것은? (단, 환율 변동 이외의 조건은 고려하지 않는다.)\n\n<보기>\n'
             + '\n'.join(f'{BK[k]}. {s}.' for k, s in enumerate(stm)))
        ex = f'환율 {"상승" if up else "하락"}: 원화 가치 {"하락" if up else "상승"} → ' + ' / '.join(f'{BK[i]} {"옳음" if ok else "틀림"}' for i, ok in enumerate(truth)) + '.'
        return q, bogi_choices(rng, truth, t), ex, 4, fig


M.FIG_KEYWORDS['city_rank'] = ['세계 도시']
M.FIG_KEYWORDS['fx_table'] = ['환율']

CORE = ['tf_bogi:6', 'tf_bogi:5', 'tf_one:6', 'tf_one:5', 'intl_actor', 'violence', 'realism', 'trade_view', 'mnc', 'glob_prob', 'conflict', 'conflict2', 'fx']
OTHER = ['tf_bogi:1', 'tf_bogi:3', 'tf_bogi:4', 'tf_bogi:7', 'tf_one:1', 'tf_one:3', 'tf_one:4', 'tf_one:7', 'tf_one:8', 'ext', 'goods', 'cap', 'tf_one:2']
FIG_MAIN = ['city_rank', 'fx_table', 'dep', 'transition', 'pyramid']
FIG_RARE = ['opp', 'comp_max', 'comp_cost']  # 비교 우위·합리적 선택은 드물게(4개 회차에 1개씩)
KU = Counter({'tf_one:2': 3})  # 많이 쓴 유형은 덜 고른다
RARE_SETS = None


def choose(rng, menu, k):
    pick = sorted(menu, key=lambda x: KU[x] + rng.random())[:k]
    for x in pick:
        KU[x] += 1
    return pick


def build2(n):
    rng = random.Random(900 + n)
    g = Gen2(rng)
    g.n = n
    if n in RARE_SETS:
        figs_ = choose(rng, FIG_MAIN, 4) + choose(rng, FIG_RARE, 1)
    else:
        figs_ = choose(rng, FIG_MAIN, 5)
    plan = figs_ + ['energy'] * 2 + choose(rng, CORE, 9) + choose(rng, OTHER, 9)
    rng.shuffle(plan)
    targets = [i for i in range(5) for _ in range(5)]
    rng.shuffle(targets)
    qs = []
    for kind, t in zip(plan, targets):
        for _ in range(400):
            try:
                if ':' in kind:
                    base, topic = kind.split(':')
                    q, ch, ex, topic_, *fig = getattr(g, base)(t, int(topic))
                else:
                    q, ch, ex, topic_, *fig = getattr(g, kind)(t)
            except Retry:
                continue
            fig = fig[0] if fig else None
            key = q + '|' + '|'.join(sorted(ch))
            if key not in M.SEEN and not M.leaks(q, fig) and len(set(ch)) == 5:
                break
        else:
            raise RuntimeError(kind)
        M.SEEN.add(key)
        if fig:
            M.check_fig(kind, dict(question=q, explanation=ex), fig)
        qs.append(dict(kind=kind, question=q, choices=ch, answer=t + 1, explanation=ex, basis=f'프린트 {M.TOPIC[topic_]} 단원', topic=topic_, figure=fig))
    return dict(title=f'통합사회2 실전 모의고사 {n}회', subject='통합사회', grade='고1', scope='Ⅰ 자본주의 ~ Ⅴ 인구·에너지',
                analysis=dict(trend='이번 회차는 국제 무역, 세계화와 평화처럼 국제 사회를 다루는 문제를 늘리고, 문제 유형(<보기> 고르기, 사례 분류, 갑·을 입장 비교, 표 읽기, 짝짓기)을 다양하게 섞었어요.',
                              focus='세계화와 평화(국제 행위 주체, 폭력과 평화, 현실주의·이상주의, 다국적 기업), 국제 무역, 환율, 석유·석탄·천연가스 암기 문제를 중심으로 출제했어요.',
                              keyPoints=['국제 행위 주체: 국가, 정부 간 국제 기구, 국제 비정부 기구', '직접적·구조적·문화적 폭력, 소극적·적극적 평화', '현실주의=세력 균형, 이상주의=협력과 신뢰', '석유·석탄·천연가스 생산·소비·수출·수입 1~3위']),
                questions=qs)


def apply_maps(quizzes):
    """회차마다 세계 지도 문제 1개를 넣는다(짝수 회차: 국제 분쟁 위치, 홀수 회차: 에너지 자원 주요 국가 위치).
    다른 문제는 그대로 두고, 같은 정답 번호를 가진 알맞은 문제 하나만 지도 문제로 바꾼다."""
    import society_maps as SM
    used = Counter()
    for n, quiz in zip(range(FIRST, LAST + 1), quizzes):
        rng = random.Random(3000 + n)
        qs = quiz['questions']
        if n % 2 == 0:
            gens, prefer, fallback = SM.CONF_MAPS, ('conflict', 'conflict2'), lambda q: q['kind'].startswith('tf_') and q['topic'] not in (5, 6, 8)
        else:
            gens, prefer, fallback = SM.ENERGY_MAPS, ('tf_one:8', 'tf_bogi:8'), lambda q: q['kind'].startswith('tf_') and q['topic'] in (1, 2, 3, 4, 7)
        cand = [i for i, q in enumerate(qs) if q['kind'] in prefer and not q['figure']] or [i for i, q in enumerate(qs) if fallback(q) and not q['figure']]
        i = rng.choice(cand)
        gen = gens[(n // 2) % len(gens)]
        t = qs[i]['answer'] - 1
        for _ in range(400):
            try:
                q, ch, ex, topic, fig = gen(rng, t, used)
            except Retry:
                continue
            key = q + '|' + '|'.join(sorted(ch))
            if key not in M.SEEN and len(set(ch)) == 5:
                break
        else:
            raise RuntimeError(gen.__name__)
        M.SEEN.add(key)
        qs[i] = dict(kind='map', question=q, choices=ch, answer=t + 1, explanation=ex, basis=f'프린트 {M.TOPIC[topic]} 단원', topic=topic, figure=fig)


if __name__ == '__main__':
    preload()
    rr = random.Random(7)
    RARE_SETS = set(rr.sample(range(FIRST, LAST + 1), 4))
    TOPICS_OUT = {}
    quizzes = [build2(n) for n in range(FIRST, LAST + 1)]
    apply_maps(quizzes)
    figqs = [q for quiz in quizzes for q in quiz['questions'] if q['figure']]
    for url, q in zip(figs.render([q['figure'] for q in figqs], 'society_mocks2'), figqs):
        q['figure'] = url
    for n, quiz in zip(range(FIRST, LAST + 1), quizzes):
        qs = quiz['questions']
        c = Counter(q['answer'] for q in qs)
        assert len(qs) == 25 and all(c[i] == 5 for i in range(1, 6)), c
        nf = sum(1 for q in qs if q['figure'])
        assert nf == 6, nf  # 표·그래프 5개 + 지도 1개
        assert sum('(BP, 2022 자료 기준)' in q['question'] for q in qs) >= 1
        print(n, 'topics', sorted(Counter(q['topic'] for q in qs).items()), 'kinds', sorted(Counter(q['kind'] for q in qs).items()))
        assert sum(q['kind'] in ('opp', 'comp_max', 'comp_cost') for q in qs) <= 1
        assert sum(len(q['figure'] or '') for q in qs) <= 2_000_000
        TOPICS_OUT[n] = [q['topic'] for q in qs]  # 약점 분석(단원 분류) 점검용
        for q in qs:
            q.pop('kind'); q.pop('topic')
        json.dump(quiz, open(os.path.join(M.OUT, f'society_mock{n}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(TOPICS_OUT, open(os.path.join(M.OUT, 'topics2.json'), 'w'))
    print('ok', FIRST, '~', LAST)
