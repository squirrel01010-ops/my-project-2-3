"""Builds 10 Korean-history mock exams (25 questions each) from a checked fact table.
Every question type is constructed so exactly one choice is correct; asserts check it."""
import json, random, itertools, sys
from collections import Counter

import os
SP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')  # mockN.json files land here; post each with curl to /api/quizzes
os.makedirs(SP, exist_ok=True)

# (date key YYYYMM or YYYYMMDD, statement, government or None)
EV = [
 ('194311', '카이로 회담에서 미·영·중이 한국의 독립을 처음 약속하였다', None),
 ('194507', '포츠담 선언에서 카이로 선언의 내용을 재확인하였다', None),
 ('194508', '여운형·안재홍 등이 조선 건국 준비 위원회를 조직하였다', None),
 ('194509', '미군이 서울에 들어와 미군정을 실시하였다', '미군정기'),
 ('194512', '모스크바 3국 외상 회의에서 미·소 공동 위원회 설치가 결정되었다', '미군정기'),
 ('194602', '북조선 임시 인민 위원회가 조직되었다', None),
 ('194603', '북한에서 무상 몰수·무상 분배 방식의 토지 개혁이 실시되었다', None),
 ('194605', '제1차 미·소 공동 위원회가 무기 휴회되었다', '미군정기'),
 ('194606', '이승만이 정읍에서 남한만의 단독 정부 수립을 주장하였다', '미군정기'),
 ('194607', '여운형·김규식 등이 좌우 합작 위원회를 결성하였다', '미군정기'),
 ('194705', '제2차 미·소 공동 위원회가 열렸다', '미군정기'),
 ('194707', '좌우 합작 운동을 이끌던 여운형이 암살되었다', '미군정기'),
 ('194709', '미국이 한국 문제를 유엔에 넘겼다', '미군정기'),
 ('194711', '유엔 총회가 인구 비례에 따른 남북한 총선거를 결의하였다', '미군정기'),
 ('194802', '유엔 소총회가 선거가 가능한 지역에서만 총선거를 실시하기로 결정하였다', '미군정기'),
 ('194804', '김구·김규식이 평양에서 남북 협상을 벌였다', '미군정기'),
 ('194805', '5·10 총선거로 제헌 국회가 구성되었다', '미군정기'),
 ('194808', '대한민국 정부가 수립되었다', '이승만 정부'),
 ('194809', '반민족 행위 처벌법이 제정되었다', '이승만 정부'),
 ('194810', '여수·순천 10·19 사건이 일어났다', '이승만 정부'),
 ('194812', '국가 보안법이 제정되었다', '이승만 정부'),
 ('194906', '경찰이 반민족 행위 특별 조사 위원회 사무실을 습격하였다', '이승만 정부'),
 ('195001', '미국이 태평양 방위선에서 한반도를 제외한 애치슨 선언을 발표하였다', None),
 ('195006', '북한군의 남침으로 6·25 전쟁이 일어났다', '이승만 정부'),
 ('195009', '국군과 유엔군이 인천 상륙 작전을 전개하였다', '이승만 정부'),
 ('195010', '중국군이 6·25 전쟁에 참전하였다', '이승만 정부'),
 ('195101', '1·4 후퇴로 서울이 다시 함락되었다', '이승만 정부'),
 ('195107', '6·25 전쟁의 정전 회담이 시작되었다', '이승만 정부'),
 ('195207', '부산 정치 파동 속에서 대통령 직선제의 발췌 개헌안이 통과되었다', '이승만 정부'),
 ('195307', '북한·중국·미국(유엔군)이 정전 협정을 체결하였다', '이승만 정부'),
 ('195411', '사사오입 개헌으로 초대 대통령의 중임 제한이 없어졌다', '이승만 정부'),
 ('195605', '민주당 후보 신익희가 선거 도중 사망한 3대 대통령 선거가 치러졌다', '이승만 정부'),
 ('195801', '진보당 사건으로 조봉암이 구속되었다', '이승만 정부'),
 ('195812', '야당의 반대 속에 국가 보안법이 개정되었다', '이승만 정부'),
 ('195904', '정부에 비판적인 경향신문이 폐간되었다', '이승만 정부'),
 ('196003', '3·15 부정 선거가 일어났다', '이승만 정부'),
 ('196004', '4·19 혁명으로 대통령이 하야 성명을 발표하였다', '이승만 정부'),
 ('196006', '내각 책임제와 양원제를 중심으로 하는 3차 개헌이 이루어졌다', '허정 과도 정부'),
 ('196008', '장면 내각이 출범하였다', '장면 내각'),
 ('196105', '5·16 군사 정변이 일어났다', None),
 ('196201', '제1차 경제 개발 5개년 계획이 시작되었다', '박정희 정부'),
 ('196212', '대통령 중심제와 단원제 국회를 골자로 한 5차 개헌이 이루어졌다', '박정희 정부'),
 ('196406', '한·일 회담에 반대하는 6·3 시위가 일어났다', '박정희 정부'),
 ('196506', '한·일 기본 조약이 체결되었다', '박정희 정부'),
 ('196603', '미국이 브라운 각서를 전달하였다', '박정희 정부'),
 ('196801', '북한 무장 공비가 청와대를 습격하였다', '박정희 정부'),
 ('196804', '향토 예비군이 창설되었다', '박정희 정부'),
 ('196812', '국민 교육 헌장이 선포되었다', '박정희 정부'),
 ('196910', '대통령의 3회 연임을 허용하는 3선 개헌이 확정되었다', '박정희 정부'),
 ('197004', '새마을 운동이 시작되었다', '박정희 정부'),
 ('197011', '전태일이 근로 기준법 준수를 외치며 분신하였다', '박정희 정부'),
 ('197108', '광주 대단지 사건이 일어났다', '박정희 정부'),
 ('197207', '7·4 남북 공동 성명이 발표되었다', '박정희 정부'),
 ('197208', '8·3 조치로 기업의 사채가 동결되었다', '박정희 정부'),
 ('197210', '비상계엄 아래 국회를 해산하는 10월 유신이 선포되었다', '박정희 정부'),
 ('197308', '일본에서 김대중 납치 사건이 일어났다', '박정희 정부'),
 ('197310', '제1차 석유 파동이 일어났다', '박정희 정부'),
 ('197312', '개헌 청원 100만 인 서명 운동이 시작되었다', '박정희 정부'),
 ('197603', '3·1 민주 구국 선언이 발표되었다', '박정희 정부'),
 ('197908', 'YH 무역 노동자들이 신민당사에서 농성하였다', '박정희 정부'),
 ('19791016', '부산과 마산에서 부·마 민주 항쟁이 일어났다', '박정희 정부'),
 ('19791026', '10·26 사태로 박정희 대통령이 피살되었다', None),
 ('197912', '전두환·노태우 중심의 신군부가 12·12 군사 반란을 일으켰다', '최규하 정부'),
 ('19800517', '신군부가 비상계엄을 제주도를 포함한 전국으로 확대하였다', '최규하 정부'),
 ('19800518', '광주에서 5·18 민주화 운동이 일어났다', '최규하 정부'),
 ('19800531', '국가 보위 비상 대책 위원회가 설치되었다', '최규하 정부'),
 ('198008', '통일 주체 국민회의에서 전두환이 대통령으로 선출되었다', None),
 ('198010', '대통령 임기 7년 단임의 8차 개헌이 이루어졌다', '전두환 정부'),
 ('198201', '야간 통행금지가 전면 해제되었다', '전두환 정부'),
 ('198502', '총선에서 신한 민주당이 제1야당이 되었다', '전두환 정부'),
 ('198701', '대학생 박종철이 고문으로 사망하였다', '전두환 정부'),
 ('198704', '현행 헌법대로 정부를 이양하겠다는 4·13 호헌 조치가 발표되었다', '전두환 정부'),
 ('198705', '천주교 정의 구현 전국 사제단이 고문치사 은폐·조작을 폭로하였다', '전두환 정부'),
 ('19870609', '대학생 이한열이 최루탄에 맞아 쓰러졌다', '전두환 정부'),
 ('19870629', '여당 대표가 직선제 개헌을 약속하는 6·29 선언을 발표하였다', '전두환 정부'),
 ('198710', '대통령 5년 단임 직선제의 9차 개헌이 이루어졌다', '전두환 정부'),
 ('198707', '6월 민주 항쟁 이후 노동자 대투쟁이 일어났다', '전두환 정부'),
 ('198804', '총선 결과 여소야대 국회가 만들어졌다', '노태우 정부'),
 ('198811', '국회에서 5·18 진상 규명 청문회가 열렸다', '노태우 정부'),
 ('199001', '3당 합당으로 민주 자유당이 만들어졌다', '노태우 정부'),
 ('199009', '한국과 소련이 국교를 맺었다', '노태우 정부'),
 ('199109', '남북한이 유엔에 동시 가입하였다', '노태우 정부'),
 ('199112', '남북 기본 합의서가 채택되었다', '노태우 정부'),
 ('199302', '30여 년 만에 군인 출신이 아닌 대통령이 취임하였다', '김영삼 정부'),
 ('199308', '대통령 긴급 명령으로 금융 실명제가 실시되었다', '김영삼 정부'),
 ('199506', '지방 자치 단체장 선거로 지방 자치제가 전면 실시되었다', '김영삼 정부'),
 ('199508', '옛 조선 총독부 청사 철거가 시작되었다', '김영삼 정부'),
 ('199511', '전국 민주 노동조합 총연맹이 결성되었다', '김영삼 정부'),
 ('199512', '12·12 군사 반란과 5·18 진압 책임자인 두 전직 대통령이 구속되었다', '김영삼 정부'),
 ('199612', '경제 협력 개발 기구(OECD)에 가입하였다', '김영삼 정부'),
 ('199712', '국제 통화 기금(IMF)과 구제 금융 협약을 체결하였다', '김영삼 정부'),
 ('199811', '금강산 관광이 시작되었다', '김대중 정부'),
 ('200006', '첫 남북 정상 회담에서 6·15 남북 공동 선언이 발표되었다', '김대중 정부'),
 ('200101', '여성부가 신설되었다', '김대중 정부'),
 ('200108', 'IMF 지원금을 모두 갚았다', '김대중 정부'),
 ('200111', '국가 인권 위원회가 설치되었다', '김대중 정부'),
 ('200306', '개성 공단 착공식이 열렸다', '노무현 정부'),
 ('200404', '한·칠레 자유 무역 협정(FTA)이 발효되었다', '노무현 정부'),
 ('200405', '노동자가 주도적으로 참여하는 진보 정당이 국회에 진출하였다', '노무현 정부'),
 ('200512', '진실·화해를 위한 과거사 정리 위원회가 활동을 시작하였다', '노무현 정부'),
 ('200710', '제2차 남북 정상 회담에서 10·4 남북 정상 선언이 발표되었다', '노무현 정부'),
 ('201003', '천안함 피격 사건이 일어났다', None),
 ('201602', '개성 공단이 폐쇄되었다', None),
 ('201802', '평창 동계 올림픽을 계기로 남북이 교류하였다', '문재인 정부'),
 ('201804', '남북 정상이 판문점 선언에 합의하였다', '문재인 정부'),
 ('201902', '북·미 정상 회담이 결렬되었다', '문재인 정부'),
]

# undated policies; each text belongs to exactly one government
POL = {
 '이승만 정부': ['귀속 재산을 민간에 매각하였다', '미국의 원조 물자를 바탕으로 삼백 산업이 발달하였다', '좌익 세력을 관리하려고 국민 보도 연맹을 조직하였다', '가구당 농지 소유를 3정보 이내로 제한하는 농지 개혁을 실시하였다'],
 '장면 내각': ['지방 자치제를 시행하였다', '경제 개발 5개년 계획을 마련하였다', '부정 선거 책임자와 부정 축재자 처벌에 소극적이었다'],
 '박정희 정부': ['베트남 전쟁에 국군을 파병하였다', '철강·화학·조선 등 중화학 공업을 집중 육성하였다', '긴급 조치를 발동하여 민주화 운동을 탄압하였다', '한·일 국교 정상화와 베트남 파병으로 경제 개발 자금을 마련하였다'],
 '전두환 정부': ['중·고등학생의 두발과 교복을 자율화하였다', '대통령 선거인단이 대통령을 간접 선거로 뽑았다', '금강산댐 사건 등으로 안보 위기를 조장하였다', '3저 호황 속에서 경제가 성장하였다'],
 '노태우 정부': ['북방 외교를 추진하여 사회주의 국가와 수교하였다', '한반도 비핵화 공동 선언을 채택하였다'],
 '김영삼 정부': ['군대 안의 사조직인 하나회를 해체하였다', '고위 공직자의 재산을 공개하도록 공직자 윤리법을 고쳤다', '쌀을 제외한 농산물 시장을 개방하였다'],
 '김대중 정부': ['노사정 위원회를 통해 정리 해고제를 도입하였다', '제주 4·3 사건 특별법을 제정하였다', '대북 화해 협력 정책(햇볕 정책)을 추진하였다'],
 '노무현 정부': ['지방 혁신 도시 건설을 추진하였다', '국가 정보원과 검찰 등 권력 기관의 독립성을 강화하였다', '친일 반민족 행위 진상 규명 위원회를 조직하였다'],
 '문재인 정부': [],
}
GOVS = ['미군정기', '이승만 정부', '허정 과도 정부', '장면 내각', '박정희 정부', '최규하 정부', '전두환 정부', '노태우 정부', '김영삼 정부', '김대중 정부', '노무현 정부', '문재인 정부']
MAIN = ['이승만 정부', '박정희 정부', '전두환 정부', '노태우 정부', '김영삼 정부', '김대중 정부', '노무현 정부']

# (date key, quote, answer name, short explanation)
QT = [
 ('194311', '"한국민의 노예 상태에 유념하여 적절한 시기에 한국이 자유롭고 독립적으로 될 것을 결의한다."', '카이로 선언', '미·영·중 정상이 한국 독립을 처음 약속하였다.'),
 ('194512', '"조선을 독립 국가로 재건하기 위하여 임시적인 조선 민주주의 정부를 수립한다. … 미·소 공동 위원회를 설치한다. … 최고 5년 기한으로 4개국 신탁 통치를 실시한다."', '모스크바 3국 외상 회의 결정', '절충안: 임시 정부 수립, 미·소 공위 설치, 최대 5년 신탁 통치.'),
 ('194606', '"무기 휴회된 공동 위원회가 재개될 기색도 보이지 않으며 … 남방만이라도 임시 정부 혹은 위원회 같은 것을 조직하여 …"', '정읍 발언', '이승만이 남한 단독 정부 수립을 처음 공개적으로 주장하였다.'),
 ('194610', '"1. 조선의 민주 독립을 보장한 3상 회의 결정에 의하여 남북을 통한 좌우 합작으로 민주주의 임시 정부를 수립할 것 … 4. 친일파 민족 반역자를 처리할 조례를 입법 기구에서 처리할 것"', '좌우 합작 7원칙', '여운형·김규식 중심의 좌우 합작 위원회가 발표하였다.'),
 ('194802', '"나는 통일 정부를 세우려다가 38도선을 베고 쓰러질지언정 일신의 구차한 안위를 위해서 단독 정부를 세우는 일에는 가담하지 않겠노라."', '삼천만 동포에게 읍고함', '김구가 단독 정부 수립에 반대하며 발표하였다.'),
 ('194807', '"대통령과 부통령은 국회에서 무기명 투표로 각각 선거한다. … 임기는 4년으로 한다. 단, 재선에 의하여 1차 중임할 수 있다."', '제헌 헌법', '제헌 국회가 만든 헌법으로 국회 간선제였다.'),
 ('194809', '"일본 정부와 통모하여 한일 합병에 적극 협력한 자 … 는 사형 또는 무기 징역에 처하고 …"', '반민족 행위 처벌법', '제헌 국회가 제정하였고 이에 따라 반민특위가 구성되었다.'),
 ('196004', '"마산, 서울 기타 각지의 데모는 주권을 빼앗긴 국민의 울분을 대신하여 궐기한 학생들의 순수한 정의감의 발로이며 …"', '4·19 혁명', '대학 교수단 시국 선언(1960.4.25)이다.'),
 ('196105', '"첫째, 반공을 국시의 제일의로 삼고 지금까지 형식적이고 구호에만 그친 반공 태세를 재정비 강화할 것입니다."', '5·16 군사 정변', '군사 정변 세력의 혁명 공약이다.'),
 ('196506', '"1910년 8월 22일 및 그 이전에 대한 제국과 대일본 제국 간에 체결된 모든 조약 및 협정이 이미 무효임을 확인한다."', '한·일 기본 조약', '6·3 시위를 진압하고 1965년에 체결하였다.'),
 ('196603', '"한국에 있는 한국군의 현대화를 위한 장비를 제공한다. … 한국의 경제 개발을 위한 추가 차관을 제공한다."', '브라운 각서', '베트남 전쟁 추가 파병의 대가로 미국이 약속하였다.'),
 ('197207', '"1. 통일은 외세에 의존하거나 외세의 간섭을 받지 않고 자주적으로 해결하여야 한다. 2. … 평화적 방법으로 실현하여야 한다. 3. … 민족적 대단결을 도모하여야 한다."', '7·4 남북 공동 성명', '자주·평화·민족 대단결의 통일 3대 원칙이다.'),
 ('197212', '"대통령은 통일 주체 국민회의에서 토론 없이 무기명 투표로 선거한다. … 대통령은 국회를 해산할 수 있다."', '유신 헌법', '임기 6년, 중임 제한 없음, 국회 의원 1/3 추천권.'),
 ('197603', '"우리는 국민의 자유를 억압하는 긴급 조치를 곧 철폐하고 민주주의를 요구하다가 투옥된 민주 인사들과 학생들을 석방하라고 요구한다."', '3·1 민주 구국 선언', '유신 체제를 비판한 선언(1976)이다.'),
 ('198005', '"광주 시민은 우리의 요구가 관철될 때까지 무장을 강화한다. 계엄군이 발포하지 않는 한 우리가 먼저 발포하지 않는다."', '5·18 민주화 운동', '시민군이 만든 투사회보의 내용이다.'),
 ('198704', '"임기 중 개헌이 불가능하다고 판단하고 현행 헌법에 따라 후임자에게 정부를 이양할 것을 천명하는 바입니다."', '4·13 호헌 조치', '직선제 개헌 요구를 거부한 전두환 정부의 발표다.'),
 ('198706', '"오늘 우리는 40년 독재 정치를 청산하고 희망찬 민주 국가를 건설하기 위한 거보를 … 4·13 폭거를 철회시키기 위한 민주 장정을 시작한다."', '6월 민주 항쟁', '민주 헌법 쟁취 국민운동 본부의 6·10 국민 대회 선언이다.'),
 ('19870629', '"여야 합의 하에 조속히 대통령 직선제 개헌을 하고 새 헌법에 의한 대통령 선거를 통해서 평화적인 정부 이양을 실행하도록 해야겠습니다."', '6·29 선언', '노태우가 직선제 개헌을 약속하였다.'),
 ('199112', '"남과 북은 서로 상대방의 체제를 인정하고 존중한다. 남과 북은 상대방에 대하여 무력을 사용하지 않으며 …"', '남북 기본 합의서', '남북한 유엔 동시 가입(1991)과 같은 해에 채택되었다.'),
 ('199308', '"이 시간 이후 모든 금융 거래는 실명으로만 이루어집니다. 금융 실명제가 실시되지 않고는 이 땅의 부정부패를 원천적으로 봉쇄할 수가 없습니다."', '금융 실명제 실시', '김영삼 정부의 대통령 긴급 명령이다.'),
 ('200006', '"남과 북은 나라의 통일을 위한 남측의 연합제 안과 북측의 낮은 단계의 연방제 안이 서로 공통성이 있다고 인정하고 …"', '6·15 남북 공동 선언', '김대중 정부, 첫 남북 정상 회담.'),
 ('200710', '"남과 북은 서해에서의 우발적 충돌 방지를 위해 공동 어로 수역을 지정하고 이 수역을 평화 수역으로 만들기 위한 방안 …"', '10·4 남북 정상 선언', '노무현 정부, 제2차 남북 정상 회담.'),
]

CONS = [  # (개헌 이름, 내용)
 ('제헌 헌법(1948)', '대통령을 국회에서 간접 선거로 뽑고 임기 4년에 1차 중임을 허용하였다'),
 ('1차 개헌(발췌 개헌, 1952)', '부산 정치 파동 속에서 대통령 직선제를 도입하였다'),
 ('2차 개헌(사사오입 개헌, 1954)', '개헌 당시 대통령에 한하여 중임 제한을 없앴다'),
 ('3차 개헌(1960)', '내각 책임제와 양원제 국회를 채택하였다'),
 ('5차 개헌(1962)', '대통령 중심제와 단원제 국회로 바꾸었다'),
 ('6차 개헌(3선 개헌, 1969)', '대통령의 3회 연임을 허용하였다'),
 ('7차 개헌(유신 헌법, 1972)', '대통령 임기를 6년으로 하고 통일 주체 국민회의에서 선출하게 하였다'),
 ('8차 개헌(1980)', '대통령 임기 7년 단임에 선거인단을 통한 간접 선거를 규정하였다'),
 ('9차 개헌(1987)', '대통령 5년 단임 직선제를 규정하였다'),
]

LAB = ['(가)', '(나)', '(다)', '(라)', '(마)']
BK = ['ㄱ', 'ㄴ', 'ㄷ', 'ㄹ']

def ym(k):  # display
    y, m = k[:4], int(k[4:6])
    return f'{y}.{m}' + (f'.{int(k[6:])}' if len(k) == 8 else '')

def sk(k):
    return int(k.ljust(8, '0'))

def distinct(a, b):  # can the order of two dated items be told apart for sure?
    if a[:6] != b[:6]:
        return True
    return len(a) == 8 and len(b) == 8 and a != b

def ok_set(keys):
    return all(distinct(a, b) for a, b in itertools.combinations(keys, 2))

def gov_facts(g):
    return [t for k, t, gg in EV if gg == g] + POL.get(g, [])

FACT_GOV = {}
for k, t, g in EV:
    FACT_GOV[t] = g
for g, ps in POL.items():
    for p in ps:
        assert p not in FACT_GOV, p
        FACT_GOV[p] = g
DATE_OF = {t: k for k, t, g in EV}

def place(rng, correct, wrongs, target):
    """5 choices with `correct` at index target (0-based)."""
    wrongs = list(dict.fromkeys(w for w in wrongs if w != correct))
    rng.shuffle(wrongs)
    ch = wrongs[:4]
    assert len(ch) == 4, (correct, wrongs)
    ch.insert(target, correct)
    assert len(set(ch)) == 5
    return ch

def pick_window(rng, n, years, pool):
    for _ in range(2000):
        c = rng.choices(pool, weights=[1 / (1 + EV_USE[e[1]]) ** 2 for e in pool])[0]
        near = [e for e in pool if abs(int(e[0][:4]) - int(c[0][:4])) <= years]
        if len(near) < n:
            continue
        s = rng.sample(near, n)
        if ok_set([e[0] for e in s]):
            for e in s: EV_USE[e[1]] += 1
            return s
    raise RuntimeError('no window')

import re
GENERIC = {'선언', '헌법', '결정', '조약', '운동', '혁명', '사건', '실시', '성명', '정변', '회의', '발언', '각서', '조치', '민주', '남북',
           '공동', '정상', '원칙', '정부', '대통령', '국회', '하였다', '되었다', '이루어졌다', '발표', '발표하였다', '체결', '시작', '일어났다', '대한', '있는'}

def toks(x):
    return {w for w in re.findall(r'[가-힣A-Za-z0-9·]{2,}', x) if w not in GENERIC}

def leaks(answer, stem):
    """True when a distinctive word of the answer already shows up in the question."""
    return any(w in stem for w in toks(answer))

def person_of(g):
    return g.split()[0] if g.endswith('정부') else '\0'

def fair_facts(g):  # facts of g that do not name g's own president
    return [f for f in gov_facts(g) if person_of(g) not in f]

def cname(n):  # 개헌 name without nickname/year, so the name does not give the content away
    return re.sub(r'\(.*\)', '', n).strip()

# other wordings of the same fact, so repeated facts do not look repeated
ALT = {
 '모스크바 3국 외상 회의에서 미·소 공동 위원회 설치가 결정되었다': ['미·영·소 외상이 모여 최대 5년의 신탁 통치를 결정하였다', '신탁 통치 결정이 알려지면서 우익의 반탁 운동이 시작되었다'],
 '제1차 미·소 공동 위원회가 무기 휴회되었다': ['임시 정부 참여 단체 문제로 미·소가 대립하여 공동 위원회가 멈추었다'],
 '이승만이 정읍에서 남한만의 단독 정부 수립을 주장하였다': ['"남방만이라도 임시 정부를 조직하자"는 발언이 나왔다'],
 '여운형·김규식 등이 좌우 합작 위원회를 결성하였다': ['중도 세력이 좌우 합작 운동을 시작하였다', '좌우 합작 7원칙을 내세운 위원회가 만들어졌다'],
 '유엔 총회가 인구 비례에 따른 남북한 총선거를 결의하였다': ['유엔이 인구 비례 총선거를 통한 정부 수립을 결정하였다'],
 '유엔 소총회가 선거가 가능한 지역에서만 총선거를 실시하기로 결정하였다': ['소련의 거부로 남한에서만 총선거를 치르는 방안이 결정되었다'],
 '김구·김규식이 평양에서 남북 협상을 벌였다': ['단독 선거 반대와 미·소 양군 철수를 요구하는 남북 지도자 회의가 열렸다'],
 '5·10 총선거로 제헌 국회가 구성되었다': ['우리 역사상 최초의 보통 선거로 국회 의원이 뽑혔다', '임기 2년의 제헌 국회 의원 선거가 치러졌다'],
 '반민족 행위 처벌법이 제정되었다': ['친일 반민족 행위자를 처벌하는 특별법이 만들어졌다'],
 '경찰이 반민족 행위 특별 조사 위원회 사무실을 습격하였다': ['국회 프락치 사건과 경찰의 습격으로 반민특위 활동이 위축되었다'],
 '국가 보안법이 제정되었다': ['좌익 세력을 처벌하기 위한 국가 보안법이 처음 만들어졌다'],
 '국군과 유엔군이 인천 상륙 작전을 전개하였다': ['국군과 유엔군이 서울을 되찾고 압록강 쪽으로 북진하기 시작하였다'],
 '중국군이 6·25 전쟁에 참전하였다': ['압록강까지 올라간 국군과 유엔군이 중국군에 밀려 후퇴하기 시작하였다'],
 '1·4 후퇴로 서울이 다시 함락되었다': ['흥남 철수에 이어 서울을 다시 빼앗겼다'],
 '6·25 전쟁의 정전 회담이 시작되었다': ['군사 분계선과 포로 송환 문제를 놓고 정전 협상이 시작되었다'],
 '부산 정치 파동 속에서 대통령 직선제의 발췌 개헌안이 통과되었다': ['임시 수도 부산에서 계엄 속에 기립 표결로 직선제 개헌안이 통과되었다'],
 '사사오입 개헌으로 초대 대통령의 중임 제한이 없어졌다': ['정족수에 한 표 모자란 개헌안이 반올림 논리로 통과되었다'],
 '진보당 사건으로 조봉암이 구속되었다': ['평화 통일을 주장한 진보 정당의 지도자가 간첩 혐의로 구속되었다'],
 '야당의 반대 속에 국가 보안법이 개정되었다': ['여당이 단독으로 국가 보안법 개정안을 처리한 보안법 파동이 일어났다'],
 '3·15 부정 선거가 일어났다': ['3인조·5인조 공개 투표 등 조직적인 부정 선거가 치러졌다'],
 '내각 책임제와 양원제를 중심으로 하는 3차 개헌이 이루어졌다': ['허정 과도 정부 아래 의원 내각제 헌법이 마련되었다'],
 '5·16 군사 정변이 일어났다': ['군인들이 "반공을 국시의 제일의로" 삼겠다는 공약을 내걸고 정권을 장악하였다'],
 '대통령 중심제와 단원제 국회를 골자로 한 5차 개헌이 이루어졌다': ['군정 아래 대통령제·단원제로 헌법이 바뀌었다'],
 '한·일 회담에 반대하는 6·3 시위가 일어났다': ['학생들이 "굴욕적 한·일 외교 반대"를 외치며 대규모 시위를 벌였다'],
 '한·일 기본 조약이 체결되었다': ['한국과 일본이 국교를 정상화하였다'],
 '미국이 브라운 각서를 전달하였다': ['미국이 국군 추가 파병의 대가로 군 현대화와 차관 제공을 약속하였다'],
 '북한 무장 공비가 청와대를 습격하였다': ['북한 특수 부대가 청와대 근처까지 침투한 사건이 일어났다'],
 '향토 예비군이 창설되었다': ['북한의 도발에 대비해 예비군 제도가 만들어졌다'],
 '대통령의 3회 연임을 허용하는 3선 개헌이 확정되었다': ['대통령이 세 번까지 연이어 할 수 있도록 헌법이 바뀌었다'],
 '새마을 운동이 시작되었다': ['"근면·자조·협동"을 내건 농촌 개발 운동이 시작되었다'],
 '전태일이 근로 기준법 준수를 외치며 분신하였다': ['평화 시장의 재단사가 "근로 기준법을 준수하라"고 외치며 목숨을 끊었다'],
 '7·4 남북 공동 성명이 발표되었다': ['남북이 자주·평화·민족 대단결의 통일 원칙에 처음 합의하였다'],
 '8·3 조치로 기업의 사채가 동결되었다': ['정부가 긴급 명령으로 기업의 채무 상환을 미뤄 주었다'],
 '비상계엄 아래 국회를 해산하는 10월 유신이 선포되었다': ['대통령이 비상계엄을 선포하고 국회를 해산한 뒤 새 헌법을 마련하였다'],
 '개헌 청원 100만 인 서명 운동이 시작되었다': ['장준하·백기완 등이 유신 헌법 개정을 요구하는 서명 운동을 벌였다'],
 '3·1 민주 구국 선언이 발표되었다': ['명동 성당에서 긴급 조치 철폐와 민주 인사 석방을 요구하는 선언이 나왔다'],
 'YH 무역 노동자들이 신민당사에서 농성하였다': ['가발 공장 여성 노동자들이 폐업에 항의하며 야당 당사에서 농성하였다'],
 '부산과 마산에서 부·마 민주 항쟁이 일어났다': ['야당 총재의 국회 의원직 제명에 항의하여 부산과 마산에서 시위가 일어났다'],
 '신군부가 비상계엄을 제주도를 포함한 전국으로 확대하였다': ['"서울의 봄"의 민주화 요구에 맞서 계엄이 전국으로 확대되었다'],
 '국가 보위 비상 대책 위원회가 설치되었다': ['입법·사법·행정을 아우르는 초헌법적 기구가 만들어졌다'],
 '대통령 임기 7년 단임의 8차 개헌이 이루어졌다': ['대통령 선거인단이 7년 임기의 대통령을 뽑도록 헌법이 바뀌었다'],
 '야간 통행금지가 전면 해제되었다': ['밤 12시 이후의 통행을 막던 제도가 없어졌다'],
 '총선에서 신한 민주당이 제1야당이 되었다': ['창당한 지 한 달도 안 된 야당이 총선에서 돌풍을 일으켰다'],
 '대학생 박종철이 고문으로 사망하였다': ['경찰이 "탁 치니 억 하고 죽었다"며 대학생 고문치사를 숨기려 하였다'],
 '천주교 정의 구현 전국 사제단이 고문치사 은폐·조작을 폭로하였다': ['고문치사 사건이 조작·은폐되었다는 사실이 폭로되었다'],
 '대학생 이한열이 최루탄에 맞아 쓰러졌다': ['시위 도중 최루탄에 맞은 대학생의 사진이 알려지며 시위가 거세졌다'],
 '대통령 5년 단임 직선제의 9차 개헌이 이루어졌다': ['여야 합의로 지금의 대통령 직선제 헌법이 마련되었다'],
 '총선 결과 여소야대 국회가 만들어졌다': ['여당이 국회 과반을 차지하지 못하는 총선 결과가 나왔다'],
 '3당 합당으로 민주 자유당이 만들어졌다': ['여당과 두 야당이 합쳐 거대 여당이 탄생하였다'],
 '한국과 소련이 국교를 맺었다': ['북방 외교로 사회주의 대국과 수교하였다'],
 '남북한이 유엔에 동시 가입하였다': ['남과 북이 같은 날 유엔 회원국이 되었다'],
 '남북 기본 합의서가 채택되었다': ['남북이 서로의 체제를 인정하고 불가침에 합의하였다'],
 '대통령 긴급 명령으로 금융 실명제가 실시되었다': ['모든 금융 거래를 본인 이름으로만 하도록 하였다'],
 '지방 자치 단체장 선거로 지방 자치제가 전면 실시되었다': ['시장·도지사까지 주민이 직접 뽑기 시작하였다'],
 '경제 협력 개발 기구(OECD)에 가입하였다': ['선진국 중심의 국제 경제 기구에 가입하였다'],
 '국제 통화 기금(IMF)과 구제 금융 협약을 체결하였다': ['외환 보유고가 바닥나 국제기구에 긴급 자금을 요청하였다'],
 '첫 남북 정상 회담에서 6·15 남북 공동 선언이 발표되었다': ['남북 정상이 평양에서 처음 만나 공동 선언을 발표하였다'],
 '국가 인권 위원회가 설치되었다': ['인권 침해를 조사·구제하는 독립 기구가 만들어졌다'],
 '제2차 남북 정상 회담에서 10·4 남북 정상 선언이 발표되었다': ['두 번째 남북 정상 회담에서 서해 평화 협력 특별 지대 설치에 합의하였다'],
}

def paraphrase(rng, *texts):
    """Swap each fact for one of its wordings (same wording everywhere in one question)."""
    pick = {k: rng.choice([k] + v) for k, v in ALT.items() if any(k in t for t in texts if isinstance(t, str)) or any(k in c for t in texts if isinstance(t, list) for c in t)}
    def sub(x):
        if isinstance(x, list):
            return [sub(i) for i in x]
        for k in sorted(pick, key=len, reverse=True):
            x = x.replace(k, pick[k])
        return x
    return [sub(t) for t in texts]

# 인물: facts shared by two people make the trap; the right person is the only one matching every bullet
PERSONS = {
 '여운형': ['광복 직후 조선 건국 준비 위원회를 이끌었다', '좌우 합작 위원회에 참여하였다', '좌우 합작 운동 중 1947년에 암살되었다'],
 '김규식': ['좌우 합작 위원회에 참여하였다', '평양에서 열린 남북 협상에 참여하였다', '5·10 총선거에 불참하였다'],
 '김구': ['평양에서 열린 남북 협상에 참여하였다', '「삼천만 동포에게 읍고함」을 발표하였다', '5·10 총선거에 불참하였다', '정부 수립 이듬해인 1949년에 암살되었다'],
 '이승만': ['정읍에서 남한 단독 정부 수립을 주장하였다', '발췌 개헌으로 직선제를 도입해 다시 당선되었다', '4·19 혁명으로 대통령직에서 물러났다'],
 '조봉암': ['3대 대통령 선거에서 진보 세력의 후보로 출마해 많은 표를 얻었다', '평화 통일을 주장하였다', '진보당 사건으로 사형되었다'],
 '장면': ['3대 정부통령 선거에서 민주당 부통령으로 당선되었다', '4·19 혁명 후 국무총리로 내각을 이끌었다', '5·16 군사 정변으로 물러났다'],
 '박정희': ['5·16 군사 정변을 주도하였다', '6·3 시위를 억누르고 한·일 협정을 체결하였다', '3선 개헌으로 다시 대통령이 되었다', '10·26 사태로 피살되었다'],
 '김대중': ['1971년 대통령 선거에 야당 후보로 출마하였다', '1973년 일본에서 납치되었다', '첫 남북 정상 회담을 가졌다', '노벨 평화상을 받았다'],
 '김영삼': ['YH 무역 사건 이후 국회 의원직에서 제명되었다', '3당 합당에 참여하였다', '금융 실명제를 실시하였다', '하나회를 해체하였다'],
 '전두환': ['12·12 군사 반란을 주도하였다', '통일 주체 국민회의에서 대통령으로 선출되었다', '4·13 호헌 조치를 발표하였다'],
 '노태우': ['12·12 군사 반란에 참여하였다', '여당 대표로 6·29 선언을 발표하였다', '북방 외교를 추진하였다', '3당 합당에 참여하였다'],
 '노무현': ['제2차 남북 정상 회담을 가졌다', '지방 혁신 도시 건설을 추진하였다'],
 '전태일': ['평화 시장의 재단사로 일하였다', '근로 기준법 준수를 외치며 분신하였다'],
 '여운형·김규식': [],  # placeholder never used as answer
}
PERSONS.pop('여운형·김규식')
P_YEAR = {'여운형': 1946, '김규식': 1947, '김구': 1948, '이승만': 1952, '조봉암': 1956, '장면': 1960, '박정희': 1970, '전태일': 1970,
          '김대중': 1985, '전두환': 1983, '노태우': 1988, '김영삼': 1990, '노무현': 2005}  # 오답 인물은 비슷한 시기에서 고름

# 인과 흐름: (앞, 가운데, 뒤, 대략의 연도 — 오답은 가까운 시기의 흐름에서 고름)
CHAINS = [
 ('제1차 미·소 공동 위원회가 무기 휴회되었다', '이승만이 정읍에서 남한 단독 정부 수립을 주장하였다', '좌우 합작 위원회가 결성되었다', 1946),
 ('제2차 미·소 공동 위원회가 결렬되었다', '미국이 한국 문제를 유엔에 넘겼다', '유엔 총회가 남북한 총선거를 결의하였다', 1947),
 ('유엔 소총회가 선거 가능한 지역의 총선거를 결정하였다', '김구·김규식이 평양에서 남북 협상을 벌였다', '5·10 총선거가 실시되었다', 1948),
 ('국회 간선으로는 이승만의 재선이 어려워졌다', '부산 정치 파동 속에 발췌 개헌이 통과되었다', '직선제로 이승만이 2대 대통령에 당선되었다', 1952),
 ('3·15 부정 선거가 일어났다', '4·19 혁명이 일어났다', '허정 과도 정부에서 내각 책임제 개헌이 이루어졌다', 1960),
 ('김종필-오히라 메모로 한·일 회담이 추진되었다', '학생들이 6·3 시위를 벌였다', '계엄 속에 한·일 협정이 체결되었다', 1964),
 ('미국이 국군의 베트남 파병을 요청하였다', '미국이 브라운 각서로 군 현대화와 차관을 약속하였다', '베트남 특수로 경제가 성장하였다', 1966),
 ('닉슨 독트린으로 냉전이 완화되었다', '7·4 남북 공동 성명이 발표되었다', '평화 통일을 명분으로 10월 유신이 선포되었다', 1972),
 ('YH 무역 노동자들이 신민당사에서 농성하였다', '신민당 총재 김영삼이 국회 의원직에서 제명되었다', '부·마 민주 항쟁이 일어났다', 1979),
 ('부·마 민주 항쟁이 일어났다', '10·26 사태로 유신 체제가 무너졌다', '12·12 군사 반란이 일어났다', 1979),
 ('"서울의 봄" 민주화 시위가 이어졌다', '신군부가 비상계엄을 전국으로 확대하였다', '광주에서 5·18 민주화 운동이 일어났다', 1980),
 ('5·18 민주화 운동을 무력으로 진압하였다', '국가 보위 비상 대책 위원회가 설치되었다', '통일 주체 국민회의에서 전두환이 대통령으로 선출되었다', 1980),
 ('박종철 고문치사 사건이 일어났다', '4·13 호헌 조치가 발표되었다', '민주 헌법 쟁취 국민운동 본부가 결성되었다', 1987),
 ('6월 민주 항쟁이 일어났다', '6·29 선언이 발표되었다', '5년 단임 직선제의 9차 개헌이 이루어졌다', 1987),
 ('9차 개헌으로 직선제가 도입되었다', '야당 후보가 나뉘어 노태우가 대통령에 당선되었다', '총선에서 여소야대 국회가 만들어졌다', 1988),
 ('기업들이 해외에서 단기 외채를 많이 들여왔다', '외환 위기가 일어났다', '국제 통화 기금(IMF)에 구제 금융을 요청하였다', 1997),
 ('외환 위기가 일어났다', '노사정 위원회에서 정리 해고제가 도입되었다', '비정규직 노동자가 늘어났다', 1998),
 ('정부가 저임금 정책으로 노동자의 권리를 제한하였다', '전태일이 근로 기준법 준수를 외치며 분신하였다', '청계 피복 노동조합 등 노동 운동이 활발해졌다', 1970),
 ('제1차 석유 파동이 일어났다', '기업과 노동자가 중동 건설 시장에 진출하였다', '벌어들인 외화로 위기를 극복하였다', 1973),
 ('국회 프락치 사건과 경찰의 습격이 일어났다', '반민족 행위 특별 조사 위원회가 해체되었다', '친일파 청산이 좌절되었다', 1949),
 ('저곡가 정책으로 도시와 농촌의 소득 격차가 커졌다', '농촌 인구가 도시로 몰렸다', '와우 아파트 붕괴, 광주 대단지 사건 같은 도시 문제가 생겼다', 1970),
]

EV_USE = Counter()  # across all sets: least-used facts are picked first

# government in which each quote was issued (only clear-cut ones)
QGOV = {'반민족 행위 처벌법': '이승만 정부', '한·일 기본 조약': '박정희 정부', '브라운 각서': '박정희 정부',
        '7·4 남북 공동 성명': '박정희 정부', '유신 헌법': '박정희 정부', '3·1 민주 구국 선언': '박정희 정부',
        '4·13 호헌 조치': '전두환 정부', '6월 민주 항쟁': '전두환 정부', '6·29 선언': '전두환 정부',
        '남북 기본 합의서': '노태우 정부', '금융 실명제 실시': '김영삼 정부', '6·15 남북 공동 선언': '김대중 정부',
        '10·4 남북 정상 선언': '노무현 정부'}
QUOTE_USE = Counter()  # across all sets, so the same quote is not leaned on again and again

class Gen:
    def __init__(self, rng, used):
        self.rng = rng
        self.used = used  # texts used as main targets in this set

    def pick_quote(self, ok=lambda x: True):
        cand = [x for x in QT if x[2] not in self.used and ok(x)]
        low = min(QUOTE_USE[x[2]] for x in cand)
        qt = self.rng.choice([x for x in cand if QUOTE_USE[x[2]] == low])
        QUOTE_USE[qt[2]] += 1
        self.used.add(qt[2])
        return qt

    def fresh(self, items, key=lambda x: x):
        f = [i for i in items if key(i) not in self.used]
        return f or items

    # 1. 순서 나열 (4 events)
    def order(self, t):
        rng = self.rng
        evs = pick_window(rng, 4, rng.choice([3, 4, 5]), self.fresh(EV, lambda e: e[1]))
        lab = LAB[:4]
        rng.shuffle(evs)
        by_date = sorted(range(4), key=lambda i: sk(evs[i][0]))
        correct = ' → '.join(lab[i] for i in by_date)
        perms = [' → '.join(lab[i] for i in p) for p in itertools.permutations(range(4))]
        # prefer near-miss distractors: one adjacent swap away
        near = []
        for j in range(3):
            p = by_date[:]; p[j], p[j + 1] = p[j + 1], p[j]
            near.append(' → '.join(lab[i] for i in p))
        rest = [p for p in perms if p != correct and p not in near]
        rng.shuffle(rest)
        ch = place(rng, correct, near + rest[:1], t)
        for e in evs: self.used.add(e[1])
        q = rng.choice(['(가)~(라)를 일어난 순서대로 옳게 나열한 것은?', '(가)~(라)를 시기 순으로 바르게 나열한 것은?', '다음 사실들을 먼저 일어난 것부터 차례대로 나열한 것은?']) + '\n\n' + '\n'.join(f'{lab[i]} {evs[i][1]}.' for i in range(4))
        ex = '순서: ' + ' → '.join(f'{lab[i]} {evs[i][1]}({ym(evs[i][0])})' for i in by_date) + '.'
        return q, ch, ex, '작년 21번(순서 나열) 유형'

    # 2. n번째로 일어난 사건 (5 events)
    def nth(self, t):
        rng = self.rng
        evs = pick_window(rng, 5, rng.choice([4, 5, 6]), self.fresh(EV, lambda e: e[1]))
        evs.sort(key=lambda e: sk(e[0]))
        k = rng.choice([2, 3, 4])  # 1-based position asked
        target_ev = evs[k - 1]
        others = [e for e in evs if e is not target_ev]
        rng.shuffle(others)
        labeled = others[:t] + [target_ev] + others[t:]
        ch = LAB[:]
        for e in evs: self.used.add(e[1])
        word = {2: '두', 3: '세', 4: '네'}[k]
        q = f'(가)~(마) 중 {word} 번째로 일어난 사건은?\n\n' + '\n'.join(f'{LAB[i]} {labeled[i][1]}.' for i in range(5))
        order = sorted(range(5), key=lambda i: sk(labeled[i][0]))
        ex = '순서: ' + ' → '.join(f'{LAB[i]} {labeled[i][1]}({ym(labeled[i][0])})' for i in order) + f'. {word} 번째는 {LAB[t]}이다.'
        return q, ch, ex, '작년 6번(몇 번째로 일어난 사건) 유형'

    def _timeline(self, t, date, exclude):
        """6 anchors so that `date` falls strictly inside interval t."""
        rng = self.rng
        anchors_pool = [e for e in EV if e[1] not in exclude]
        for _ in range(3000):
            before = [e for e in anchors_pool if sk(e[0]) < sk(date) and distinct(e[0], date)]
            after = [e for e in anchors_pool if sk(e[0]) > sk(date) and distinct(e[0], date)]
            if len(before) < t + 1 or len(after) < 5 - t:
                return None
            # keep anchors fairly close so the question is hard
            before = before[-(t + 1) * 4:]
            after = after[:(5 - t) * 4]
            w = lambda xs: sorted(xs, key=lambda e: EV_USE[e[1]] + rng.random() * 2)
            b = sorted(w(before)[:t + 1], key=lambda e: sk(e[0]))
            a = sorted(w(after)[:5 - t], key=lambda e: sk(e[0]))
            an = b + a
            if ok_set([e[0] for e in an]):
                for e in an: EV_USE[e[1]] += 1
                return an
        return None

    def _short(self, s):
        return s if len(s) <= 18 else s[:17] + '…'

    # 3. 연표 시기 고르기 (사건)
    def timeline_event(self, t):
        rng = self.rng
        for _ in range(500):
            ev = rng.choice(self.fresh(EV, lambda e: e[1]))
            an = self._timeline(t, ev[0], {ev[1]})
            if an:
                break
        self.used.add(ev[1])
        stem = rng.choice(['다음 사실이 있었던 시기를 연표에서 옳게 고른 것은?', '다음 일이 일어난 시기로 옳은 것은?', '다음 사실이 들어갈 위치를 연표에서 고른 것은?'])
        q = f'{stem}\n\n"{ev[1]}."\n\n' + self._line(an)
        ex = f'{ev[1]}({ym(ev[0])}). 따라서 {self._label(an[t][1])}({ym(an[t][0])})와 {self._label(an[t + 1][1])}({ym(an[t + 1][0])}) 사이인 {LAB[t]}이다.'
        return q, LAB[:], ex, '작년 13·15번(연표에서 시기 고르기) 유형'

    def _label(self, text):
        return text.rstrip('.')

    def _line(self, an):
        parts = []
        for i, a in enumerate(an):
            parts.append(f'• {ym(a[0])} {a[1]}')
            if i < 5:
                parts.append(f'      ↓ {LAB[i]}')
        return '\n'.join(parts)

    # 9. 사료 → 연표 시기
    def timeline_quote(self, t):
        rng = self.rng
        for _ in range(500):
            qt = self.pick_quote()
            an = self._timeline(t, qt[0], set())
            if an:
                break
        stem = rng.choice(['다음 자료가 발표된 시기를 연표에서 옳게 고른 것은?', '다음 자료가 나온 시기로 옳은 것은?', '다음 자료가 발표된 때를 연표의 (가)~(마)에서 고른 것은?'])
        q = f'{stem}\n\n{qt[1]}\n\n' + self._line(an)
        ex = f'자료는 {qt[2]}({ym(qt[0])})이다. {qt[3]} 따라서 {LAB[t]}이다.'
        return q, LAB[:], ex, '작년 13번(사료 + 연표) 유형'

    # 8. 사료 → 무엇인가
    def quote_id(self, t):
        rng = self.rng
        mode = rng.choice(['name', 'after', 'before', 'gov'])
        if mode == 'gov':
            qt = self.pick_quote(lambda x: x[2] in QGOV)
            g = QGOV[qt[2]]
            idx = GOVS.index(g)
            near = [x for x in MAIN if x != g and abs(GOVS.index(x) - idx) <= 3]
            ch = place(rng, rng.choice([f for f in fair_facts(g) if not leaks(f, qt[1])]), [rng.choice(gov_facts(rng.choice(near))) for _ in range(12)], t)
            stem = rng.choice(['다음 자료가 발표된 정부 시기의 사실로 옳은 것은?', '다음 자료가 나온 시기의 정부에 대한 설명으로 옳은 것은?'])
            ex = f'자료는 {qt[2]}({ym(qt[0])}), {g} 시기다. {qt[3]} 정답 외의 선지는 다른 정부 시기의 일이다.'
            return f'{stem}\n\n{qt[1]}', [c + '.' for c in ch], ex, '작년 19·24번(사료 → 시기의 사실) 유형'
        if mode in ('after', 'before'):
            qt = self.pick_quote()
            win = [e for e in EV if distinct(e[0], qt[0]) and abs(int(e[0][:4]) - int(qt[0][:4])) <= 12]
            aft = [e for e in win if sk(e[0]) > sk(qt[0])]
            bef = [e for e in win if sk(e[0]) < sk(qt[0])]
            right, wrong = (aft, bef) if mode == 'after' else (bef, aft)
            if right and len(wrong) >= 4:
                ans = rng.choice(right)
                ch = place(rng, ans[1] + '.', [e[1] + '.' for e in wrong], t)
                stem = rng.choice(['다음 자료가 발표된 이후에 일어난 일로 옳은 것은?', '다음 자료가 나온 뒤에 있었던 사실로 옳은 것은?'] if mode == 'after'
                                  else ['다음 자료가 발표되기 이전에 일어난 일로 옳은 것은?', '다음 자료가 나오기 전에 있었던 사실로 옳은 것은?'])
                ex = f'자료는 {qt[2]}({ym(qt[0])})이다. 정답 "{ans[1]}"은 {ym(ans[0])}의 일이고, 나머지는 모두 자료 {"이전" if mode == "after" else "이후"}의 일이다.'
                return f'{stem}\n\n{qt[1]}', ch, ex, '작년 13번(사료 + 시기) 유형'
            self.used.discard(qt[2]); QUOTE_USE[qt[2]] -= 1
        qt = self.pick_quote(lambda x: not leaks(x[2], x[1]))
        others = sorted([x for x in QT if x is not qt and not leaks(x[2], qt[1])], key=lambda x: abs(sk(x[0]) - sk(qt[0])))[:7]
        ch = place(rng, qt[2], [x[2] for x in others], t)
        stem = rng.choice(['다음 자료와 가장 관련 깊은 것은?', '다음 자료에 해당하는 것으로 옳은 것은?', '다음 자료가 가리키는 문서·사건은?'])
        return f'{stem}\n\n{qt[1]}', ch, f'{qt[2]}({ym(qt[0])})이다. {qt[3]}', '작년 4·11·24번(사료 읽고 찾기) 유형'

    # 4. 정부와 정책 잘못 연결
    def mismatch(self, t):
        rng = self.rng
        govs = rng.sample(MAIN, 5)
        rows = []
        for i, g in enumerate(govs):
            if i == t:
                other = rng.choice([x for x in MAIN if x != g])
                fact = rng.choice(gov_facts(other))
                rows.append((g, fact, other))
            else:
                rows.append((g, rng.choice(fair_facts(g)), g))
        ch = [f'{g} – {f}' for g, f, _ in rows]
        bad = rows[t]
        return (rng.choice(['정부와 그 시기의 사실을 잘못 연결한 것은?', '정부와 그 시기에 있었던 일의 연결이 옳지 않은 것은?', '각 정부 시기의 사실로 옳지 않은 것은?']), ch,
                f'"{bad[1]}"는 {bad[2]} 시기의 일이다. 나머지는 바르게 연결되었다.', '작년 19번·프린트 평화적 정권 교체(정부별 정책) 유형')

    # 5. ㄱㄴㄷ: 같은 정부 시기의 사실
    def bogi(self, t):
        rng = self.rng
        g = rng.choice([x for x in MAIN if len(fair_facts(x)) >= 6])
        facts = fair_facts(g)
        rng.shuffle(facts)
        clue = facts[0]
        ntrue = rng.choice([2, 3])
        trues = facts[1:1 + ntrue]
        idx = GOVS.index(g)
        near = [x for x in GOVS if x not in (g, '최규하 정부') and abs(GOVS.index(x) - idx) <= 2 and gov_facts(x)]  # 신군부 시기는 정부 경계가 애매해서 오답 보기로 쓰지 않음
        falses = []
        while len(falses) < 4 - ntrue:
            f = rng.choice(gov_facts(rng.choice(near)))
            if f not in falses:
                falses.append(f)
        stmts = trues + falses
        rng.shuffle(stmts)
        truth = [s in trues for s in stmts]
        correct = ', '.join(BK[i] for i in range(4) if truth[i])
        combos = [', '.join(c) for r in (2, 3) for c in itertools.combinations(BK, r)]
        ch = place(rng, correct, [c for c in combos if c != correct], t)
        self.used.add(clue)
        stem = rng.choice(['다음 사실이 있었던 정부 시기의 사실로 옳은 것만을 <보기>에서 있는 대로 고른 것은?', '다음과 같은 일이 있었던 정부에 대한 설명으로 옳은 것만을 <보기>에서 고른 것은?', '밑줄 친 \'이 정부\' 시기에 있었던 일로 옳은 것만을 <보기>에서 있는 대로 고른 것은?'])
        clue_txt = f'이 정부 시기에 {clue}.' if '이 정부' in stem else f'"{clue}."'
        q = (f'{stem}\n\n{clue_txt}\n\n<보기>\n'
             + '\n'.join(f'{BK[i]}. {stmts[i]}.' for i in range(4)))
        ex = f'자료는 {g} 시기다. ' + ' / '.join(f'{BK[i]}: {FACT_GOV[stmts[i]]}' + (f'({ym(DATE_OF[stmts[i]])})' if stmts[i] in DATE_OF else '') for i in range(4))
        return q, ch, ex, '작년 9·11·14·17번(<보기> 고르기) 유형'

    # 6. 정부 찾기
    def which_gov(self, t):
        rng = self.rng
        g = rng.choice(MAIN)
        facts = rng.sample(fair_facts(g), 3)
        idx = GOVS.index(g)
        near = sorted([x for x in GOVS if x != g and x != '미군정기'], key=lambda x: abs(GOVS.index(x) - idx))
        ch = place(rng, g, near[:6], t)
        q = rng.choice(['다음 사실이 모두 있었던 정부는?', '다음 일들이 있었던 시기의 정부로 옳은 것은?', '다음 정책을 추진한 정부는?']) + '\n\n' + '\n'.join(f'• {f}.' for f in facts)
        return q, ch, f'모두 {g} 시기의 사실이다.', '작년 19·23번(정부 찾기) 유형'

    # 7. 개헌
    def cons(self, t):
        rng = self.rng
        mode = rng.choice(['name', 'content', 'order', 'mismatch'])
        if mode == 'name':
            name, content = rng.choice(CONS)
            ch = place(rng, cname(name), [cname(c[0]) for c in CONS if c[0] != name], t)
            return (f'다음 내용의 헌법(개헌)으로 옳은 것은?\n\n"{content}."', ch, f'{name}: {content}.', '작년 7·22번(개헌 구분) 유형')
        if mode == 'content':
            name, content = rng.choice(CONS)
            ch = place(rng, content + '.', [c[1] + '.' for c in CONS if c[0] != name], t)
            return (f'다음 개헌의 내용으로 옳은 것은?\n\n[{cname(name)}]', ch, f'{name}: {content}.', '작년 7·22번(개헌 구분) 유형')
        if mode == 'order':
            rows = rng.sample(CONS, 4)
            lab = LAB[:4]
            by = sorted(range(4), key=lambda i: CONS.index(rows[i]))
            correct = ' → '.join(lab[i] for i in by)
            perms = [' → '.join(lab[i] for i in p) for p in itertools.permutations(range(4))]
            ch = place(rng, correct, [p for p in perms if p != correct], t)
            q = '다음 내용의 개헌을 이루어진 순서대로 옳게 나열한 것은?\n\n' + '\n'.join(f'{lab[i]} {rows[i][1]}.' for i in range(4))
            return q, ch, '순서: ' + ' → '.join(f'{lab[i]} {rows[i][0]}' for i in by) + '.', '작년 7·22번(개헌 구분) + 순서 나열'
        rows = rng.sample(CONS, 5)
        ch, bad = [], None
        for i, (n, c) in enumerate(rows):
            if i == t:
                wrong_c = rng.choice([x[1] for x in CONS if x[0] != n])
                ch.append(f'{cname(n)} – {wrong_c}')
                bad = (n, c, wrong_c)
            else:
                ch.append(f'{cname(n)} – {c}')
        return (rng.choice(['개헌과 그 내용을 잘못 연결한 것은?', '헌법 개정과 주요 내용의 연결이 옳지 않은 것은?']), ch, f'{bad[0]}는 "{bad[1]}"이다. "{bad[2]}"는 다른 개헌의 내용이다.', '작년 7·22번(개헌 구분) 유형')

    # 12. 인물
    def person(self, t):
        rng = self.rng
        for _ in range(500):
            who = rng.choice([p for p in PERSONS if p not in self.used and len(PERSONS[p]) >= 2])
            bullets = rng.sample(PERSONS[who], 2)
            # wrong choices may match one bullet (the trap) but never both
            others = [p for p in PERSONS if p != who and not all(b in PERSONS[p] for b in bullets)]
            traps = [p for p in others if any(b in PERSONS[p] for b in bullets)]
            if len(others) >= 4:
                break
        self.used.add(who)
        rest = sorted([p for p in others if p not in traps], key=lambda p: abs(P_YEAR[p] - P_YEAR[who]))
        ch = place(rng, who, traps[:2] + rest[:4 - min(2, len(traps))], t)
        stem = rng.choice(['다음 설명에 해당하는 인물로 옳은 것은?', '다음 학생들이 공통으로 설명하는 인물은?', '(가) 인물로 옳은 것은?'])
        if stem.startswith('다음 학생'):
            body = f'갑: {bullets[0]}.\n을: {bullets[1]}.'
        elif stem.startswith('(가)'):
            body = f'(가) 은/는 {bullets[0]}. 또한 {bullets[1]}.'
        else:
            body = '\n'.join(f'• {b}.' for b in bullets)
        ex = f'{who}: {" / ".join(PERSONS[who])}.' + (f' 함정: {", ".join(p for p in traps[:2] if p in ch)}은(는) 설명 하나만 맞는다.' if any(p in ch for p in traps[:2]) else '')
        return f'{stem}\n\n{body}', ch, ex, '작년 1·23번(인물·단체 찾기) 유형'

    # 13. 인과 흐름
    def chain(self, t):
        rng = self.rng
        c = rng.choice([c for c in CHAINS if c[1] not in self.used])
        self.used.add(c[1])
        pos = rng.choice([1, 1, 2])  # usually the middle, sometimes the result
        near = sorted([x for x in CHAINS if x is not c and x[pos] not in c], key=lambda x: abs(x[3] - c[3]) + rng.random())
        ch = place(rng, c[pos], [x[pos] for x in near[:5]], t)
        flow = [c[0], c[1], c[2]]
        flow[pos] = '(가)'
        stem = rng.choice(['다음 흐름의 (가)에 들어갈 내용으로 옳은 것은?', '(가)에 들어갈 사실로 가장 적절한 것은?', '다음 사건의 흐름에서 (가)에 해당하는 것은?'])
        q = f'{stem}\n\n' + '\n   ↓\n'.join(flow)
        return q, [x + '.' for x in ch], f'{c[0]} → {c[1]} → {c[2]}.', '작년 16번(배경·결과 연결) 유형'

    # 11. 갑을병정무
    def table(self, t):
        rng = self.rng
        g = rng.choice([x for x in MAIN if len(fair_facts(x)) >= 5])
        facts = fair_facts(g)
        rng.shuffle(facts)
        clue = facts[0]
        ntrue = rng.choice([2, 3])
        trues = facts[1:1 + ntrue]
        idx = GOVS.index(g)
        near = [x for x in GOVS if x not in (g, '최규하 정부') and abs(GOVS.index(x) - idx) <= 2 and gov_facts(x)]  # 신군부 시기는 정부 경계가 애매해서 오답 보기로 쓰지 않음
        falses = []
        while len(falses) < 4 - ntrue:
            f = rng.choice(gov_facts(rng.choice(near)))
            if f not in falses:
                falses.append(f)
        stmts = trues + falses
        rng.shuffle(stmts)
        truth = tuple(s in trues for s in stmts)
        pats = [p for p in itertools.product([True, False], repeat=4) if p != truth and any(p)]
        rng.shuffle(pats)
        students = pats[:4]
        students.insert(t, truth)
        names = ['갑', '을', '병', '정', '무']
        rowtxt = []
        for i, s in enumerate(stmts):
            who = [names[j] for j in range(5) if students[j][i]]
            rowtxt.append(f'{"ABCD"[i]}. {s}.  → ✓한 학생: {", ".join(who) if who else "없음"}')
        q = (f'다음 사실이 있었던 정부 시기에 대한 옳은 진술에만 모두 ✓ 표시를 한 학생은?\n\n"{clue}."\n\n' + '\n'.join(rowtxt))
        ex = f'자료는 {g} 시기다. ' + ' / '.join(f'{"ABCD"[i]}: {"옳음" if truth[i] else "틀림(" + FACT_GOV[stmts[i]] + ")"}' for i in range(4)) + f'. 옳은 것에만 표시한 학생은 {names[t]}이다.'
        return q, names, ex, '작년 23번(갑을병정무 표) 유형'

PLAN = (['order'] * 2 + ['nth'] * 2 + ['timeline_event'] * 2 + ['timeline_quote'] * 2 + ['quote_id'] * 3 + ['mismatch'] * 2
        + ['bogi'] * 3 + ['which_gov'] + ['cons'] * 2 + ['table'] + ['person'] * 2 + ['chain'] * 3)

SEEN = set()  # every question already used in an earlier set

def qkey(q, ch):
    # a stem that carries content (has a 자료/보기) must differ; a bare stem must at least have different 선지
    return q if '\n' in q else q + '|' + '|'.join(sorted(ch))

LATE_GOVS = ('노태우', '김영삼', '김대중', '노무현', '문재인')

def is_late(ex):
    """Is the question mostly about 1988 onward (노태우 정부 이후)?"""
    ys = sorted(int(y) for y in re.findall(r'(19[4-9]\d|20[0-2]\d)', ex))
    if ys:
        return ys[len(ys) // 2] >= 1988
    return any(g in ex for g in LATE_GOVS)

def build(n):
    late_cap = 3 if n > 10 else 99  # 11회부터는 노태우 이후 문제를 세트당 3개까지만
    late = 0
    rng = random.Random(1000 + n)
    targets = [i for i in range(5) for _ in range(5)]
    rng.shuffle(targets)
    plan = PLAN[:]
    rng.shuffle(plan)
    g = Gen(rng, set())
    qs = []
    for kind, t in zip(plan, targets):
        for _ in range(200):
            q, ch, ex, basis = getattr(g, kind)(t)
            q, ch, ex = paraphrase(rng, q, ch, ex)
            ans = ch[t]
            giveaway = len([w for w in re.findall(r'[가-힣A-Za-z0-9·]{3,}', ans) if w not in GENERIC and w in q]) >= 2 and '→' not in ans
            if qkey(q, ch) not in SEEN and not giveaway and not (late >= late_cap and is_late(ex)):
                break
        else:
            raise RuntimeError(f'could not make a fresh {kind} question')
        SEEN.add(qkey(q, ch))
        late += is_late(ex)
        assert len(ch) == 5 and len(set(ch)) == 5, (kind, ch)
        qs.append(dict(question=q, choices=ch, answer=t + 1, explanation=ex, basis=basis, figure=None))
    return dict(
        title=f'한국사 실전 모의고사 {n}회' + (' (노태우 이후 줄임)' if n > 10 else ''), subject='한국사', grade='고1', scope='광복 직후 ~ 현대 (2022 개정)',
        analysis=dict(
            trend='작년 시험 형식(순서 나열, 몇 번째 사건, 연표 시기 고르기, 사료 읽고 찾기, <보기> 고르기, 갑을병정무 표, 잘못 연결 고르기)을 그대로 따랐어요. 보기는 같은 시기·이웃 정부의 사실로 섞어 놓아 난이도를 작년 수준으로 맞췄어요.',
            focus='프린트 전체(광복 직후 ~ 현대)의 사건·정책·사료를 날짜와 정부까지 확인한 자료표에서 출제했어요.',
            keyPoints=['비슷한 시기 사건의 앞뒤 순서', '정부별 정책 구분', '사료 → 사건·문서 찾기', '개헌별 내용'],
        ),
        questions=qs,
    )

if __name__ == '__main__':
    out = []
    for n in range(1, 16):
        quiz = build(n)
        assert len(quiz['questions']) == 25
        c = Counter(q['answer'] for q in quiz['questions'])
        assert all(c[i] == 5 for i in range(1, 6)), c
        out.append(quiz)
        json.dump(quiz, open(f'{SP}/mock{n}.json', 'w'), ensure_ascii=False)
    # how often each question text repeats across all 250
    rep = Counter(q['question'] for qz in out for q in qz['questions'] if '\n' in q['question'])
    full = Counter(qkey(q['question'], q['choices']) for qz in out for q in qz['questions'])
    dup = sum(v - 1 for v in rep.values() if v > 1) + sum(v - 1 for v in full.values() if v > 1)
    assert dup == 0, dup
    print('sets ok; duplicate questions:', dup, '| quote use:', dict(QUOTE_USE))
    if '--show' in sys.argv:
        for q in out[0]['questions'][:25]:
            print('-' * 40); print(q['question']); print(q['choices'], '정답', q['answer']); print(q['explanation'])
