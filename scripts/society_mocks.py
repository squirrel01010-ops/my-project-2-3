"""통합사회2 실전 모의고사 생성기 (프린트 내용 기반).
- 개념 문제: 프린트 문장의 (참, 살짝 틀린) 짝에서 만든다.
- 계산 문제: 숫자를 매번 새로 뽑고 정답을 코드로 계산한다.
Run: python3 scripts/society_mocks.py  ->  scripts/out/society_mockN.json"""
import json, math, os, random, itertools, re, sys
from fractions import Fraction as F
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I는 스크립트 폴더를 경로에 넣지 않는다
import figs

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
os.makedirs(OUT, exist_ok=True)
N_SETS = 10

TOPIC = {1: '자본주의의 전개 과정', 2: '경제 체제와 합리적 선택', 3: '시장 실패와 경제 주체의 역할', 4: '금융 생활과 환율',
         5: '국제 무역', 6: '세계화와 평화', 7: '세계의 인구', 8: '에너지 자원과 지속 가능한 발전'}

# (단원, 옳은 문장, 살짝 틀린 문장)
TF = [
 (1, '상업 자본주의는 상품의 생산보다 유통 과정에서 이윤을 추구하였다', '상업 자본주의는 상품의 유통보다 생산 과정에서 이윤을 추구하였다'),
 (1, '상업 자본주의는 절대 왕정의 중상주의 정책 아래 발전하였다', '상업 자본주의는 국가의 간섭을 배제하는 자유방임주의 아래 발전하였다'),
 (1, '산업 자본주의는 영국의 산업 혁명을 배경으로 등장하였다', '산업 자본주의는 1929년 대공황을 배경으로 등장하였다'),
 (1, '애덤 스미스는 《국부론》에서 중상주의를 비판하였다', '애덤 스미스는 《국부론》에서 중상주의를 옹호하였다'),
 (1, '독점 자본주의에서는 카르텔, 트러스트, 콘체른 등의 독점 형태가 나타났다', '독점 자본주의에서는 자유로운 경쟁이 늘어 자원 배분이 효율적이 되었다'),
 (1, '대공황은 과잉 공급과 유효 수요의 부족으로 발생하였다', '대공황은 석유 파동에 따른 원자재 가격 상승으로 발생하였다'),
 (1, '수정 자본주의는 정부의 적극적인 시장 개입을 강조하는 큰 정부를 지향한다', '수정 자본주의는 정부의 역할을 줄이는 작은 정부를 지향한다'),
 (1, '케인스는 유효 수요 이론을 바탕으로 정부의 역할을 강조하였다', '하이에크는 유효 수요 이론을 바탕으로 정부의 역할을 강조하였다'),
 (1, '신자유주의는 1970년대 석유 파동 이후 스태그플레이션과 정부 실패를 배경으로 등장하였다', '신자유주의는 1929년 대공황 이후 시장 실패를 배경으로 등장하였다'),
 (1, '신자유주의는 공기업 민영화, 복지 축소, 규제 완화를 추구한다', '신자유주의는 공기업 확대, 복지 확대, 규제 강화를 추구한다'),
 (1, '2008년 금융 위기 이후 신자유주의의 영향력이 약해졌다', '2008년 금융 위기 이후 신자유주의의 영향력이 크게 강해졌다'),
 (1, '스태그플레이션은 경기 침체와 물가 상승이 동시에 나타나는 현상이다', '스태그플레이션은 경기 호황과 물가 하락이 동시에 나타나는 현상이다'),
 (1, '상업 자본주의의 대표 인물로 콜베르와 토머스 먼이 있다', '상업 자본주의의 대표 인물로 프리드먼과 하이에크가 있다'),
 (1, '뉴딜 정책은 대규모 공공사업으로 일자리를 만들어 경기를 부양하였다', '뉴딜 정책은 공기업을 민영화하고 정부 지출을 줄여 경기를 부양하였다'),
 (2, '기본적인 경제 문제는 자원의 희소성 때문에 발생한다', '기본적인 경제 문제는 자원이 무한하기 때문에 발생한다'),
 (2, '시장 경제 체제는 시장 가격이 신호등 역할을 하여 자원을 배분한다', '시장 경제 체제는 정부의 명령과 계획에 따라 자원을 배분한다'),
 (2, '시장 경제 체제는 자원 배분의 형평성보다 효율성을 중시한다', '시장 경제 체제는 자원 배분의 효율성보다 형평성을 중시한다'),
 (2, '계획 경제 체제에서는 생산 수단이 원칙적으로 국유화된다', '계획 경제 체제에서는 생산 수단의 사적 소유가 원칙적으로 보장된다'),
 (2, '계획 경제 체제는 이익 추구 동기가 약해져 자원이 비효율적으로 배분될 수 있다', '계획 경제 체제는 개인의 이익 추구로 빈부 격차가 심해지는 한계가 있다'),
 (2, '혼합 경제 체제는 시장 경제의 틀을 유지하면서 계획 경제 요소를 결합한 것이다', '혼합 경제 체제는 전통과 관습에 따라 경제 문제를 해결하는 체제이다'),
 (2, "헌법 제119조 ①항의 '개인과 기업의 경제상의 자유와 창의 존중'은 시장 경제 요소이다", "헌법 제119조 ①항의 '개인과 기업의 경제상의 자유와 창의 존중'은 계획 경제 요소이다"),
 (2, '공공복리를 위한 재산권의 제한은 계획 경제적 요소에 해당한다', '공공복리를 위한 재산권의 제한은 시장 경제적 요소에 해당한다'),
 (2, '전통 경제 체제는 전통, 관습, 종교 등에 따라 경제를 운영한다', '전통 경제 체제는 정부의 명령과 계획에 따라 경제를 운영한다'),
 (2, '기회비용은 명시적 비용과 암묵적 비용을 합한 것이다', '기회비용은 실제로 지출한 명시적 비용만을 의미한다'),
 (2, '순편익이 양(+)인 선택은 합리적 선택이다', '순편익이 음(-)이어도 편익이 크면 합리적 선택이다'),
 (2, '개인의 합리적 선택이 사회 전체로는 비합리적인 결과를 낳을 수 있다', '개인이 합리적으로 선택하면 사회 전체도 항상 합리적인 결과가 나타난다'),
 (2, '암묵적 비용은 어떤 선택으로 포기한 대안의 가치이다', '암묵적 비용은 선택을 위해 실제로 지출한 금액이다'),
 (2, '우리나라는 혼합 경제 체제로, 상황에 따라 작은 정부나 큰 정부를 지향하기도 한다', '우리나라는 순수한 시장 경제 체제로, 정부가 경제에 전혀 개입하지 않는다'),
 (3, '공공재는 비배제성과 비경합성을 가진다', '공공재는 배제성과 경합성을 가진다'),
 (3, '공유지의 비극은 경합성은 있지만 배제성이 없는 자원에서 나타난다', '공유지의 비극은 배제성은 있지만 경합성이 없는 자원에서 나타난다'),
 (3, '긍정적 외부 효과가 있으면 사회적 최적 수준보다 적게 생산·소비된다', '긍정적 외부 효과가 있으면 사회적 최적 수준보다 많이 생산·소비된다'),
 (3, '부정적 외부 효과를 줄이기 위해 세금이나 벌금을 부과한다', '부정적 외부 효과를 줄이기 위해 보조금을 지급한다'),
 (3, '생산 측면의 부정적 외부 효과가 있으면 사적 비용이 사회적 비용보다 작다', '생산 측면의 부정적 외부 효과가 있으면 사적 비용이 사회적 비용보다 크다'),
 (3, '소비 측면의 긍정적 외부 효과가 있으면 사적 편익이 사회적 편익보다 작다', '소비 측면의 긍정적 외부 효과가 있으면 사적 편익이 사회적 편익보다 크다'),
 (3, '독과점 시장에서는 기업들이 담합하여 소비자에게 피해를 줄 수 있다', '독과점 시장에서는 기업 간 경쟁이 치열해져 자원이 가장 효율적으로 배분된다'),
 (3, '정보의 비대칭성은 품질 보증 제도나 원산지 표시제로 개선할 수 있다', '정보의 비대칭성은 공해 배출 부담금으로 개선하는 것이 대표적이다'),
 (3, '탄소 배출권 거래제는 외부 불경제를 줄이려는 제도이다', '탄소 배출권 거래제는 외부 경제를 늘리려는 제도이다'),
 (3, '공정 거래 위원회는 독과점의 횡포와 불공정한 거래를 규제한다', '공정 거래 위원회는 공공재를 직접 생산하여 공급한다'),
 (3, '노동 3권은 단결권, 단체 교섭권, 단체 행동권이다', '노동 3권은 단결권, 단체 교섭권, 경영 참여권이다'),
 (3, '윤리적 소비에는 공정 무역 상품이나 친환경 상품을 구매하는 것이 포함된다', '윤리적 소비는 가격과 품질만을 고려하여 가장 싸게 구매하는 것이다'),
 (3, '소비자 주권은 소비자가 생산의 문제를 결정할 수 있는 권한을 갖는 것이다', '소비자 주권은 정부가 소비자의 소비량을 정할 수 있는 권한이다'),
 (3, '누진세와 사회 복지 제도는 소득 재분배를 위한 정책이다', '누진세와 사회 복지 제도는 빈부 격차를 늘려 효율성을 높이는 정책이다'),
 (3, '공공재는 수익성이 낮아 시장에서 충분히 공급되기 어렵다', '공공재는 수익성이 높아 시장에서 지나치게 많이 공급된다'),
 (4, '수익성이 높은 금융 상품일수록 대체로 위험성도 높다', '수익성이 높은 금융 상품일수록 대체로 안전성도 높다'),
 (4, '요구불 예금은 저축성 예금보다 유동성이 높다', '요구불 예금은 저축성 예금보다 수익성이 높다'),
 (4, '예금자 보호 제도는 금융 기관이 부도나도 1억 원 한도 내에서 원금을 보장한다', '예금자 보호 제도는 주식 투자로 생긴 손실도 보장한다'),
 (4, '72의 법칙에 따르면 연 수익률 6%일 때 원금이 두 배가 되는 데 약 12년이 걸린다', '72의 법칙에 따르면 연 수익률 6%일 때 원금이 두 배가 되는 데 약 6년이 걸린다'),
 (4, '100-나이 원칙에 따르면 나이가 들수록 안전성이 높은 자산의 비중을 늘린다', '100-나이 원칙에 따르면 나이가 들수록 수익성이 높은 자산의 비중을 늘린다'),
 (4, '기준 금리가 오르면 은행에서 빌린 돈의 이자 부담이 커진다', '기준 금리가 오르면 은행에서 빌린 돈의 이자 부담이 줄어든다'),
 (4, '물가가 오르면 화폐의 가치는 떨어진다', '물가가 오르면 화폐의 가치도 함께 오른다'),
 (4, '중·장년기는 대체로 수입이 지출보다 많아 자산을 축적하는 시기이다', '노년기는 대체로 수입이 지출보다 많아 자산을 축적하는 시기이다'),
 (4, '평균 수명이 늘면 더 많은 은퇴 자금과 의료비를 준비해야 한다', '평균 수명이 늘면 노후 생활 기간이 짧아져 은퇴 자금이 덜 필요하다'),
 (4, '부동산은 실물 자산, 채권은 금융 자산에 해당한다', '부동산은 금융 자산, 채권은 실물 자산에 해당한다'),
 (4, '자산 관리의 안전성은 원금 손실 위험이 낮을수록 높다', '자산 관리의 안전성은 가치 상승을 기대할 수 있을수록 높다'),
 (5, '절대 우위론은 한 나라가 두 재화 모두 절대 우위일 때의 무역을 설명하지 못한다', '비교 우위론은 한 나라가 두 재화 모두 절대 우위일 때의 무역을 설명하지 못한다'),
 (5, '비교 우위론은 리카도가 주장하였다', '비교 우위론은 애덤 스미스가 주장하였다'),
 (5, '비교 우위는 기회비용이 상대적으로 작은 재화에 있다', '비교 우위는 기회비용이 상대적으로 큰 재화에 있다'),
 (5, '국제 거래에서는 노동, 자본 등 생산 요소의 이동이 국내 거래만큼 자유롭지 못하다', '국제 거래에서는 노동, 자본 등 생산 요소가 국내 거래보다 자유롭게 이동한다'),
 (5, '오늘날 국제 거래는 서비스, 생산 요소, 기술, 지식 재산권 등으로 확대되었다', '오늘날 국제 거래는 자원과 농산물 위주로 축소되었다'),
 (5, '관세는 수입품의 가격을 올려 수입을 줄이는 정책이다', '관세는 정해진 양만 수입을 허가하는 정책이다'),
 (5, '수입 할당제는 정해진 양만 수입을 허가하는 정책이다', '수입 할당제는 수입품에 세금을 부과하는 정책이다'),
 (5, '자유 무역은 특화와 교환으로 세계 전체의 생산량을 늘린다', '자유 무역은 특화와 교환으로 세계 전체의 생산량을 줄인다'),
 (5, '보호 무역은 유치 산업을 경쟁력을 갖출 때까지 보호하려는 목적이 있다', '보호 무역은 해외 기업과의 경쟁으로 규모의 경제를 실현하려는 목적이 있다'),
 (5, '무역을 하면 소비자는 다양한 상품을 저렴하게 선택할 수 있다', '무역을 하면 소비자의 상품 선택 폭이 줄어든다'),
 (5, '세계 무역 기구(WTO) 출범과 FTA 확대로 국가 간 자유 무역이 확대되었다', '세계 무역 기구(WTO) 출범과 FTA 확대로 국가 간 보호 무역이 확대되었다'),
 (5, '국제 분업은 각국이 무역에 유리한 상품을 특화하여 생산하는 것이다', '국제 분업은 각국이 필요한 모든 상품을 스스로 생산하는 것이다'),
 (6, '세계 도시에는 국제기구의 본부와 다국적 기업의 본사가 위치한다', '세계 도시에는 주로 다국적 기업의 생산 공장이 집중한다'),
 (6, '법률·회계·세무 등은 생산자 서비스업이다', '교육·음식·의료 등은 생산자 서비스업이다'),
 (6, '다국적 기업의 생산 공장은 주로 저렴한 노동력이 풍부한 개발도상국에 입지한다', '다국적 기업의 연구소는 주로 저렴한 노동력이 풍부한 개발도상국에 입지한다'),
 (6, '다국적 기업의 생산 공장이 빠져나간 지역은 실업률이 높아질 수 있다', '다국적 기업의 생산 공장이 들어선 지역은 일자리가 줄어든다'),
 (6, '지리적 표시제는 지역화 전략에 해당한다', '지리적 표시제는 지역의 특성을 없애는 세계화 전략이다'),
 (6, '공정 무역은 경제적으로 소외된 생산자와 노동자의 권리를 보호하는 무역 방식이다', '공정 무역은 생산자에게 가장 낮은 가격을 지불하는 무역 방식이다'),
 (6, '보편 윤리를 존중하는 가운데 각 사회의 특수 윤리를 성찰해야 한다', '특수 윤리라는 이유로 인간의 존엄성을 무시하는 관습도 인정해야 한다'),
 (6, '소극적 평화는 전쟁, 테러, 범죄 같은 직접적 폭력이 없는 상태이다', '소극적 평화는 구조적 폭력과 문화적 폭력까지 없는 상태이다'),
 (6, '적극적 평화는 인간의 존엄성을 보장하는 인간 안보와 관련된다', '적극적 평화는 직접적 폭력을 없애는 국가 안보만을 목표로 한다'),
 (6, '현실주의는 평화가 세력 균형으로 유지된다고 본다', '이상주의는 평화가 세력 균형으로 유지된다고 본다'),
 (6, '이상주의는 현실의 국가 간 경쟁이나 갈등을 설명하기 어렵다는 한계가 있다', '이상주의는 전쟁과 무력행사를 정당화할 위험이 있다는 한계가 있다'),
 (6, '칸트는 영원한 평화를 위해 평화 연맹, 공화정 체제, 평화적 방문권을 제시하였다', '칸트는 영원한 평화를 위해 강대국 중심의 세력 균형을 제시하였다'),
 (6, '그린피스와 국제 앰네스티는 국제 비정부 기구이다', '그린피스와 국제 앰네스티는 정부 간 국제기구이다'),
 (6, '국제 통화 기금(IMF)과 세계 보건 기구(WHO)는 정부 간 국제기구이다', '국제 통화 기금(IMF)과 세계 보건 기구(WHO)는 국제 비정부 기구이다'),
 (6, '국제 사회에는 강제력을 가진 중앙 정부가 없다', '국제 사회에는 강제력을 가진 세계 중앙 정부가 있다'),
 (6, '롤스는 빈곤의 원인을 정치·사회 제도의 결함에서 찾았다', '롤스는 빈곤의 원인을 물질적 자원의 부족에서 찾았다'),
 (6, '싱어는 공리주의와 세계 시민주의의 입장에서 원조를 도덕적 의무로 보았다', '싱어는 원조를 개인이 자유롭게 선택하는 자선으로 보았다'),
 (6, '문화적 폭력은 직접적 폭력이나 구조적 폭력을 정당화하는 데 이용된다', '문화적 폭력은 빈곤, 정치적 억압 같은 사회 제도를 통한 폭력이다'),
 (7, '2060년에는 세계 인구의 50% 이상이 아시아와 아프리카에 분포할 것으로 예상된다', '2060년에는 세계 인구의 50% 이상이 유럽과 북아메리카에 분포할 것으로 예상된다'),
 (7, '산업화 이전에는 자연적 요인이 인구 분포에 큰 영향을 미쳤다', '산업화 이전에는 산업과 교통 같은 사회적 요인이 인구 분포에 가장 큰 영향을 미쳤다'),
 (7, '아시아 계절풍 기후 지역은 벼농사에 유리하여 인구가 밀집한다', '아시아 계절풍 기후 지역은 건조하여 인구가 희박하다'),
 (7, '개발도상국은 유소년층 비율이 높은 피라미드형 인구 구조가 나타난다', '개발도상국은 노년층 비율이 높은 방추형 인구 구조가 나타난다'),
 (7, '선진국은 개발도상국보다 중위 연령과 노령화 지수가 높다', '선진국은 개발도상국보다 중위 연령과 노령화 지수가 낮다'),
 (7, '별형 인구 구조는 청장년층이 많이 유입되는 도시 지역에서 나타난다', '별형 인구 구조는 청장년층이 빠져나가는 농촌 지역에서 나타난다'),
 (7, '표주박형 인구 구조는 청장년층이 유출되는 농촌 지역에서 나타난다', '표주박형 인구 구조는 청장년층이 유입되는 도시 지역에서 나타난다'),
 (7, '저출산은 장기적으로 생산 가능 인구를 줄인다', '저출산은 장기적으로 생산 가능 인구를 늘린다'),
 (7, '고령화가 진행되면 노년 부양비가 커진다', '고령화가 진행되면 노년 부양비가 작아진다'),
 (7, '개발도상국의 인구 과잉은 사망률은 감소하였지만 출산율이 높아 나타난다', '개발도상국의 인구 과잉은 출산율은 감소하였지만 사망률이 높아 나타난다'),
 (7, '우리나라는 과거 인구 억제 정책을 펴다가 2000년대부터 출산 장려 정책을 시행하였다', '우리나라는 과거 출산 장려 정책을 펴다가 2000년대부터 인구 억제 정책을 시행하였다'),
 (7, '개발도상국의 청장년층이 일자리를 찾아 선진국으로 가는 것은 경제적 이동이다', '개발도상국의 청장년층이 일자리를 찾아 선진국으로 가는 것은 환경적 이동이다'),
 (7, '유럽과 앵글로아메리카는 대체로 인구 순유입 지역이다', '유럽과 앵글로아메리카는 대체로 인구 순유출 지역이다'),
 (7, '인구 부양력은 한 나라가 사용 가능한 자원으로 인구를 부양할 수 있는 능력이다', '인구 부양력은 노년층 인구를 생산 가능 인구로 나눈 값이다'),
 (7, '2020년 우리나라의 합계 출산율은 1명 미만이었다', '2020년 우리나라의 합계 출산율은 2명을 넘었다'),
 (7, '산아 제한 정책은 개발도상국의 인구 과잉에 대한 해결 방안이다', '산아 제한 정책은 선진국의 저출산에 대한 해결 방안이다'),
 (7, '인구 유출 지역은 해외 이주 노동자의 송금으로 외화가 들어올 수 있다', '인구 유출 지역은 청장년층 노동력이 늘어나 경제가 활성화된다'),
 (8, '석유의 최대 생산국은 미국이다', '석유의 최대 생산국은 중국이다'),
 (8, '석탄의 최대 생산국과 최대 소비국은 모두 중국이다', '석탄의 최대 생산국과 최대 소비국은 모두 미국이다'),
 (8, '천연가스의 최대 생산국, 소비국, 수출국은 모두 미국이다', '천연가스의 최대 생산국, 소비국, 수출국은 모두 러시아이다'),
 (8, '석유의 최대 수출국은 사우디아라비아이다', '석유의 최대 수출국은 중국이다'),
 (8, '석탄의 주요 수출국은 인도네시아와 오스트레일리아이다', '석탄의 주요 수출국은 중국과 인도이다'),
 (8, '우리나라는 석탄을 오스트레일리아에서 가장 많이 수입한다', '우리나라는 석탄을 사우디아라비아에서 가장 많이 수입한다'),
 (8, '우리나라는 석유를 사우디아라비아에서 가장 많이 수입한다', '우리나라는 석유를 오스트레일리아에서 가장 많이 수입한다'),
 (8, '우리나라의 에너지 수입 의존도는 약 95%로 매우 높다', '우리나라는 필요한 에너지의 대부분을 국내에서 생산한다'),
 (8, '아시아·오세아니아는 화석 에너지 생산량보다 소비량이 많다', '아시아·오세아니아는 화석 에너지 소비량보다 생산량이 훨씬 많다'),
 (8, 'OECD 비회원국의 화석 에너지 소비량은 크게 증가하고 있다', 'OECD 비회원국의 화석 에너지 소비량은 크게 감소하고 있다'),
 (8, '지속 가능한 발전은 미래 세대의 필요를 해치지 않는 범위에서 현재 세대의 성장을 추구한다', '지속 가능한 발전은 미래 세대보다 현재 세대의 성장을 우선한다'),
 (8, '세대 간 형평성은 현 세대의 풍요를 위해 다음 세대에게 부담을 주지 않는 것이다', '세대 간 형평성은 현 세대의 풍요를 위해 다음 세대가 부담을 함께 지는 것이다'),
 (8, '자원 분포지와 소비지가 일치하지 않아 자원을 둘러싼 분쟁이 일어나기도 한다', '자원 분포지와 소비지가 대부분 일치하여 자원 분쟁은 거의 일어나지 않는다'),
 (8, '석탄의 주요 소비국은 화력 발전 비중이 높거나 제철 산업이 발달한 곳이다', '석탄의 주요 소비국은 인구가 적고 산업이 발달하지 않은 곳이다'),
]

# 프린트 60~61쪽 [자료 분석 1] 에너지 자원의 부문별 주요 국가 비중(BP, 2022), [자료 분석 3] 우리나라의 화석 에너지 주요 수입 국가. 순서는 프린트의 큰 순서 그대로.
ENERGY = {
 '석유': {'생산': [('미국', 17.2), ('사우디아라비아', 13.0), ('러시아', 12.5), ('캐나다', None), ('이라크', 5.0)],
          '소비': [('미국', 18.7), ('중국', 15.0), ('인도', 5.4), ('사우디아라비아', 3.8), ('러시아', 3.7)],
          '수출': [('사우디아라비아', 13.0), ('미국', 12.6), ('러시아', 11.6), ('아랍에미리트', 7.8), ('캐나다', 6.9)],
          '수입': [('중국', 17.8), ('미국', 12.2), ('인도', 8.4), ('일본', 5.1), ('싱가포르', 3.5)]},
 '석탄': {'생산': [('중국', 52.6), ('인도', 8.6), ('인도네시아', 8.0), ('미국', 6.9), ('오스트레일리아', 6.8)],
          '소비': [('중국', 54.8), ('인도', 12.4), ('미국', 6.1), ('일본', 3.1), ('인도네시아', 2.7)],
          '수출': [('인도네시아', 28.3), ('오스트레일리아', 25.9), ('러시아', 16.5), ('미국', 6.9), ('콜롬비아', 4.9)],
          '수입': [('중국', 18.0), ('인도', 15.4), ('일본', 14.8), ('대한민국', 10.3), ('캐나다', 0.5)]},
 '천연가스': {'생산': [('미국', 24.2), ('러시아', 15.3), ('이란', 6.4), ('중국', 5.5), ('캐나다', 4.6)],
          '소비': [('미국', 22.4), ('러시아', 10.4), ('중국', 9.5), ('이란', 5.8), ('캐나다', 3.1)],
          '수출': [('미국', 14.8), ('러시아', 13.1), ('카타르', 10.7), ('노르웨이', 9.6), ('오스트레일리아', 8.9)],
          '수입': [('중국', 12.0), ('일본', 7.8), ('미국', 6.5), ('대한민국', 5.1), ('멕시코', 3.5)]},
}
KOR_IMPORT = {'석탄': [('오스트레일리아', 36.0), ('인도네시아', 22.2), ('러시아', 20.4), ('캐나다', 7.2)],
              '석유': [('사우디아라비아', 32.9), ('미국', 13.2), ('쿠웨이트', 10.1), ('이라크', 8.4), ('아랍에미리트', 8.3)],
              '천연가스': [('오스트레일리아', 25.1), ('카타르', 21.0), ('미국', 12.4), ('말레이시아', 11.9), ('오만', 10.3)]}
EN_USE = Counter()  # 어떤 순위·수치를 얼마나 냈는지: 덜 낸 것부터 고른다

BK = ['ㄱ', 'ㄴ', 'ㄷ', 'ㄹ']
LAB = ['(가)', '(나)', '(다)', '(라)', '(마)']
USE = Counter()  # how often each TF row was used, across all sets

def place(rng, correct, wrongs, t):
    wrongs = list(dict.fromkeys(w for w in wrongs if w != correct))
    rng.shuffle(wrongs)
    ch = wrongs[:4]
    assert len(ch) == 4, (correct, wrongs)
    ch.insert(t, correct)
    assert len(set(ch)) == 5
    return ch

def bogi_choices(rng, truth, t):
    correct = ', '.join(BK[i] for i in range(4) if truth[i])
    combos = [', '.join(c) for r in (1, 2, 3) for c in itertools.combinations(BK, r)]
    near = [c for c in combos if c != correct and abs(len(c) - len(correct)) <= 3]
    return place(rng, correct, near, t)

def jo(w, a, b):  # 받침 있으면 a(을/은/이), 없으면 b(를/는/가). 'ㄹ' 받침도 받침으로 본다
    return w + (a if (ord(w[-1]) - 0xAC00) % 28 else b)


def fr(x):  # Fraction -> '1/2' or '2'
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f'{x.numerator}/{x.denominator}'

def pick_rows(rng, topic, n):
    rows = [r for r in TF if r[0] == topic]
    rows.sort(key=lambda r: USE[r[1]] + rng.random())
    out = rows[:n]
    for r in out:
        USE[r[1]] += 1
    return out

class Retry(Exception):
    pass

class Gen:
    def __init__(self, rng):
        self.rng = rng
        self.n = 1  # 세트 번호(build가 채운다)
        self.tries = 0
        self.ecount = 0  # 이 세트에서 낸 에너지 문제 수(유형을 돌리는 데 씀)

    # ── 개념: <보기> 고르기 ──
    def tf_bogi(self, t, topic):
        rng = self.rng
        rows = pick_rows(rng, topic, 4)
        ntrue = rng.choice([2, 2, 3])
        truth = [True] * ntrue + [False] * (4 - ntrue)
        rng.shuffle(truth)
        stmts = [r[1] if ok else r[2] for r, ok in zip(rows, truth)]
        stem = rng.choice([f'{TOPIC[topic]}에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?',
                           f'다음은 \'{TOPIC[topic]}\' 단원을 공부한 학생의 정리이다. 옳은 것만을 <보기>에서 있는 대로 고른 것은?'])
        q = stem + '\n\n<보기>\n' + '\n'.join(f'{BK[i]}. {s}.' for i, s in enumerate(stmts))
        ex = ' / '.join(f'{BK[i]}: ' + ('옳음' if ok else f'틀림 → {r[1]}') for i, (r, ok) in enumerate(zip(rows, truth))) + '.'
        return q, bogi_choices(rng, truth, t), ex, topic

    # ── 개념: 하나 고르기 ──
    def tf_one(self, t, topic):
        rng = self.rng
        rows = pick_rows(rng, topic, 5)
        if rng.random() < .5:
            correct, wrongs = rows[0][1], [r[2] for r in rows[1:]]
            stem, ex = f'{TOPIC[topic]}에 대한 설명으로 옳은 것은?', '오답 선지는 각각 ' + ' / '.join(f'"{r[2]}" → {r[1]}' for r in rows[1:]) + '.'
        else:
            correct, wrongs = rows[0][2], [r[1] for r in rows[1:]]
            stem, ex = f'{TOPIC[topic]}에 대한 설명으로 옳지 않은 것은?', f'바르게 고치면: {rows[0][1]}.'
        return stem, [c + '.' for c in place(rng, correct, wrongs, t)], ex, topic

    # ── 에너지 자원 암기: 프린트 60~61쪽 수치만 쓴다 ──
    def energy(self, t):
        rng = self.rng
        kinds = ['rank', 'bogi', 'pct', 'korea', 'res']
        kind = kinds[(self.n + self.ecount) % len(kinds)]
        self.ecount += 1
        src = '(BP, 2022 자료 기준)'
        def pick(cands, key):  # 덜 낸 것부터
            c = sorted(cands, key=lambda x: EN_USE[key(x)] + rng.random())[0]
            EN_USE[key(c)] += 1
            return c
        def line(res, cat):  # 해설용 순위 줄(캐나다처럼 수치가 비어 있으면 이름만)
            return f'{res} {cat}: ' + ' > '.join(f'{c} {p}%' if p is not None else c for c, p in ENERGY[res][cat])
        res = rng.choice(list(ENERGY)); cat = rng.choice(['생산', '소비', '수출', '수입'])
        if kind == 'rank':
            res, cat, r = pick([(a, b, r) for a in ENERGY for b in ENERGY[a] for r in (1, 2, 3)], key=lambda x: x)
            lst = ENERGY[res][cat]
            pool = {c for b in ENERGY[res].values() for c, _ in b} - {lst[r - 1][0]}
            ch = place(rng, lst[r - 1][0], sorted(pool), t)
            q = f'{res} {cat}량 {r}위 국가로 옳은 것은? {src}'
            return q, ch, f'{line(res, cat)}. {r}위는 {lst[r - 1][0]}이다. (에너지 자원의 생산·소비·수출·수입 국가)', 8
        if kind == 'pct':
            res, cat, i = pick([(a, b, i) for a in ENERGY for b in ENERGY[a] for i, (c, p) in enumerate(ENERGY[a][b]) if p is not None], key=lambda x: x)
            c, p = ENERGY[res][cat][i]
            nums = {x for a in ENERGY.values() for b in a.values() for _, x in b if x is not None} | {x for b in KOR_IMPORT.values() for _, x in b}
            ch = place(rng, f'{p}%', [f'{x}%' for x in sorted(nums - {p}, key=lambda x: abs(x - p))[:8]], t)
            q = f'{res} {cat}량에서 {jo(c, '이', '가')} 차지하는 비중으로 옳은 것은? {src}'
            return q, ch, f'{line(res, cat)}. {jo(c, '은', '는')} {p}%이다. (에너지 자원의 생산·소비·수출·수입 국가 비중)', 8
        if kind == 'korea':
            res = pick(list(KOR_IMPORT), key=lambda x: x)
            lst = KOR_IMPORT[res]
            others = {c for k, v in KOR_IMPORT.items() for c, _ in v}
            if rng.random() < .5:
                ch = place(rng, lst[0][0], sorted(others - {lst[0][0]}), t)
                q = f'우리나라가 {jo(res, '을', '를')} 가장 많이 수입하는 국가는? {src}'
                ex = f'우리나라의 {res} 수입: ' + ' > '.join(f'{c} {p}%' for c, p in lst) + f'. 1위는 {lst[0][0]}이다.'
            else:
                out = sorted(others - {c for c, _ in lst})
                ch = place(rng, rng.choice(out), [c for c, _ in lst][:4] + [c for c, _ in lst][4:], t)
                q = f'우리나라가 {jo(res, '을', '를')} 수입하는 주요 국가가 아닌 것은? {src}'
                ex = f'우리나라의 {res} 수입: ' + ' > '.join(f'{c} {p}%' for c, p in lst) + f'. 정답은 이 목록에 없는 나라이다. (에너지 자원 수입 의존도 95%)'
            return q, ch, ex, 8
        if kind == 'res':
            clues = [(a, b) for a in ENERGY for b in ENERGY[a]]
            for _ in range(200):
                target = rng.choice(list(ENERGY))
                picked = rng.sample([b for b in ENERGY[target]], 3)
                facts = [(b, ENERGY[target][b][0][0]) for b in picked]  # (부문, 1위 국가)
                ok = [a for a in ENERGY if all(ENERGY[a][b][0][0] == c for b, c in facts)]
                if ok == [target]:
                    break
            else:
                raise Retry
            ch = place(rng, target, [x for x in ENERGY if x != target] + ['원자력', '재생 에너지'], t)
            q = '다음 자료는 어떤 에너지 자원에 대한 설명이다. 해당하는 것은? ' + src + '\n\n' + '\n'.join(f'• {b}량 1위 국가: {c}' for b, c in facts)
            return q, ch, f'{target}: ' + ' / '.join(line(target, b) for b in picked) + '. 다른 자원은 이 세 조건을 한꺼번에 만족하지 못한다.', 8
        # bogi: 네 문장의 참/거짓을 같은 표에서 계산
        for _ in range(300):
            stmts = []; refs = []
            for _ in range(4):
                a = rng.choice(list(ENERGY)); b = rng.choice(['생산', '소비', '수출', '수입']); lst = ENERGY[a][b]
                other = [(c, p) for c, p in lst]
                m = rng.choice(['first', 'member', 'cmp', 'korea'])
                if m == 'first':
                    c = rng.choice([c for c, _ in lst]); stmts.append((f'{a} {b}량 1위 국가는 {c}이다', c == lst[0][0])); refs.append(line(a, b))
                elif m == 'member':
                    pool = [c for x in ENERGY[a].values() for c, _ in x]
                    c = rng.choice(pool); stmts.append((f'{jo(c, "은", "는")} {a} {b}량 상위 5개국에 포함된다', c in [x for x, _ in lst])); refs.append(line(a, b))
                elif m == 'cmp':
                    nums = [(c, p) for c, p in lst if p is not None]
                    (c1, p1), (c2, p2) = rng.sample(nums, 2)
                    stmts.append((f'{a} {b}량에서 {c1}의 비중은 {c2}의 비중보다 높다', p1 > p2)); refs.append(line(a, b))
                else:
                    kl = KOR_IMPORT[a]; c = rng.choice([c for k in KOR_IMPORT.values() for c, _ in k])
                    stmts.append((f'우리나라는 {jo(a, "을", "를")} {c}에서 가장 많이 수입한다', c == kl[0][0])); refs.append(f'우리나라의 {a} 수입: ' + ' > '.join(f'{x} {y}%' for x, y in kl))
            texts = [x for x, _ in stmts]; truth = [v for _, v in stmts]
            if len(set(texts)) == 4 and 1 <= sum(truth) <= 3:
                break
        else:
            raise Retry
        q = f'다음은 석유·석탄·천연가스에 대한 학생들의 정리이다. 옳은 것만을 <보기>에서 있는 대로 고른 것은? {src}\n\n<보기>\n' + '\n'.join(f'{BK[i]}. {x}.' for i, x in enumerate(texts))
        ex = ' / '.join(f'{BK[i]}: ' + ('옳음' if v else '틀림') for i, v in enumerate(truth)) + '. 근거(에너지 자원의 생산·소비·수출·수입 국가 비중): ' + ' // '.join(dict.fromkeys(refs))
        return q, bogi_choices(rng, truth, t), ex, 8

    # ── 계산: 기회비용 ──
    def opp(self, t):
        rng = self.rng
        for _ in range(5000):
            names = rng.sample([('여행', 'cost'), ('카페 운영', 'biz'), ('재취업', 'job'), ('대학원 진학', 'cost'), ('식당 운영', 'biz'), ('계약직 근무', 'job')], 3)
            alts = []
            for nm, kind in names:
                if kind == 'cost':
                    alts.append(dict(nm=nm, cost=rng.randrange(2, 13) * 100, rev=0, sal=0, joy=rng.randrange(8, 31) * 100))
                elif kind == 'biz':
                    c = rng.randrange(20, 61) * 100
                    alts.append(dict(nm=nm, cost=c, rev=c + rng.randrange(-5, 31) * 100, sal=0, joy=rng.randrange(2, 11) * 100))
                else:
                    alts.append(dict(nm=nm, cost=0, rev=0, sal=rng.randrange(15, 41) * 100, joy=rng.randrange(2, 11) * 100))
            for a in alts:
                a['ben'] = a['rev'] + a['sal'] + a['joy']
                a['val'] = a['ben'] - a['cost']
            vals = [a['val'] for a in alts]
            if len(set(vals)) < 3 or min(vals) <= 0:
                continue
            for i, a in enumerate(alts):
                a['oc'] = a['cost'] + max(b['val'] for j, b in enumerate(alts) if j != i)
                a['net'] = a['ben'] - a['oc']
            if len({a['oc'] for a in alts}) == 3 and len({a['net'] for a in alts}) == 3:
                break
        mark = ['㉠', '㉡', '㉢']
        best = max(range(3), key=lambda i: alts[i]['net'])
        cands = []
        for i, a in enumerate(alts):
            cands.append((f'{mark[i]}의 기회비용은 {a["oc"]:,}만 원이다', True))
            cands.append((f'{mark[i]}의 기회비용은 {a["oc"] + rng.choice([-1, 1]) * rng.randrange(2, 9) * 100:,}만 원이다', False))
            cands.append((f'{mark[i]}을(를) 선택하는 것이 가장 합리적이다', i == best))
            cands.append((f'{mark[i]}의 순편익은 양(+)이다', a['net'] > 0))
        i, j = rng.sample(range(3), 2)
        cands.append((f'{mark[i]}의 기회비용은 {mark[j]}의 기회비용보다 크다', alts[i]['oc'] > alts[j]['oc']))
        for _ in range(50):
            pick = rng.sample(cands, 4)
            texts = [p[0] for p in pick]
            truth = [p[1] for p in pick]
            if len(set(texts)) == 4 and 1 <= sum(truth) <= 3 and len({x.split('의')[0] + x[-6:] for x in texts}) == 4:
                break
        v = lambda x: f'{x:,}' if x else '-'
        fig = dict(type='table', unit='(단위: 만 원)', header=['대안', '비용', '판매 수입', '연봉', '정신적 만족'],
                   rows=[[f"{mark[k]} {a['nm']}", v(a['cost']), v(a['rev']), v(a['sal']), v(a['joy'])] for k, a in enumerate(alts)])
        q = ('갑은 내년 1년 동안 할 일로 세 대안을 놓고 고민하고 있다. 표는 각 대안을 화폐 단위로 평가한 것이다. 이에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은? (단위: 만 원, 다른 요소는 고려하지 않는다.)\n\n<보기>\n'
             + '\n'.join(f'{BK[k]}. {s}.' for k, s in enumerate(texts)))
        ex = ('각 대안의 가치(편익−명시적 비용): ' + ', '.join(f"{mark[k]} {a['val']:,}" for k, a in enumerate(alts)) + '.\n'
              + '기회비용(명시적 비용 + 포기한 최선의 대안 가치): ' + ', '.join(f"{mark[k]} {a['oc']:,}" for k, a in enumerate(alts)) + '.\n'
              + '순편익: ' + ', '.join(f"{mark[k]} {a['net']:+,}" for k, a in enumerate(alts)) + f' → {mark[best]}이(가) 합리적.')
        return q, bogi_choices(rng, truth, t), ex, 2, fig

    # ── 계산: 비교 우위(최대 생산량) ──
    def comp_max(self, t):
        rng = self.rng
        while True:
            gx, gy, ex_, ey = (rng.randrange(1, 9) * 50 for _ in range(4))
            og, oe = F(gy, gx), F(ey, ex_)  # X재 1개의 기회비용(Y재)
            if og != oe and gx != ex_ and gy != ey:
                break
        g_x = og < oe  # 갑국이 X재에 비교 우위?
        cands = [
            (f'갑국은 X재 생산에 비교 우위가 있다', g_x), (f'을국은 X재 생산에 비교 우위가 있다', not g_x),
            (f'갑국의 X재 1개 생산의 기회비용은 Y재 {fr(og)}개이다', True), (f'을국의 Y재 1개 생산의 기회비용은 X재 {fr(1 / oe)}개이다', True),
            (f'을국의 Y재 1개 생산의 기회비용은 X재 {fr(oe)}개이다', oe == 1 / oe),
            (f'갑국은 X재 생산에 절대 우위가 있다', gx > ex_), (f'을국은 Y재 생산에 절대 우위가 있다', ey > gy),
        ]
        lo, hi = sorted([og, oe])
        mid = (lo + hi) / 2
        out_r = hi * 2 if rng.random() < .5 else lo / 2
        cands += [(f'X재 1개와 Y재 {fr(mid)}개를 교환하면 양국 모두 이익을 얻는다', True),
                  (f'X재 1개와 Y재 {fr(out_r)}개를 교환하면 양국 모두 이익을 얻는다', False)]
        for _ in range(100):
            pick = rng.sample(cands, 4)
            truth = [p[1] for p in pick]
            if 1 <= sum(truth) <= 3 and len({p[0] for p in pick}) == 4:
                break
        fig = dict(type='table', header=['구분', 'X재 최대 생산량', 'Y재 최대 생산량'], rows=[['갑국', str(gx), str(gy)], ['을국', str(ex_), str(ey)]])
        q = ('표는 직선인 생산 가능 곡선상에서 X재와 Y재만 생산하는 갑국과 을국의 최대 생산 가능량이다. 이에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은? (단, 양국의 생산 요소의 양은 같고, 비교 우위가 있는 재화에 특화하여 교역한다.)\n\n'
             '<보기>\n'
             + '\n'.join(f'{BK[k]}. {p[0]}.' for k, p in enumerate(pick)))
        ex = (f'X재 1개의 기회비용: 갑국 Y재 {fr(og)}개, 을국 Y재 {fr(oe)}개 → {"갑국 X재, 을국 Y재" if g_x else "갑국 Y재, 을국 X재"}에 비교 우위. '
              f'Y재 1개의 기회비용: 갑국 X재 {fr(1 / og)}개, 을국 X재 {fr(1 / oe)}개. 양국 모두 이익인 교환 비율은 X재 1개당 Y재 {fr(lo)}~{fr(hi)}개 사이.')
        return q, bogi_choices(rng, truth, t), ex, 5, fig

    # ── 계산: 비교 우위(생산비) ──
    def comp_cost(self, t):
        rng = self.rng
        while True:
            a1, b1, a2, b2 = (rng.randrange(2, 31) * 10 for _ in range(4))
            if b1 > a1 and a2 > b2:  # 1:1 교환이 양국 모두에 이익
                break
        g1, g2 = b1 - a1, a2 - b2  # 갑국은 자동차, 을국은 의류에 특화했을 때의 이익
        cands_true = [f'갑국은 자동차 생산에 비교 우위가 있다', f'1:1로 교환하면 갑국은 {g1}원의 이익을 얻는다', f'1:1로 교환하면 을국은 {g2}원의 이익을 얻는다',
                      f'갑국의 자동차 1단위 생산의 기회비용은 의류 {fr(F(a1, b1))}단위이다']
        cands_false = [f'갑국은 의류 생산에 비교 우위가 있다', f'을국은 자동차 생산에 비교 우위가 있다', f'1:1로 교환하면 갑국은 {g1 + 10 * rng.randrange(1, 4)}원의 이익을 얻는다',
                       f'1:1로 교환하면 을국은 {g2 + 10 * rng.randrange(1, 4)}원의 이익을 얻는다', f'갑국의 자동차 1단위 생산의 기회비용은 의류 {fr(F(b1, a1))}단위이다',
                       f'을국의 의류 1단위 생산의 기회비용은 자동차 {fr(F(a2, b2))}단위이다']
        if a1 < a2 and b1 < b2:
            cands_true.append('갑국은 두 재화 모두에 절대 우위가 있다')
        else:
            cands_false.append('갑국은 두 재화 모두에 절대 우위가 있다')
        correct = rng.choice(cands_true)
        ch = place(rng, correct + '.', [c + '.' for c in cands_false], t)
        fig = dict(type='table', unit='(단위: 원)', header=['구분', '자동차', '의류'], rows=[['갑국', str(a1), str(b1)], ['을국', str(a2), str(b2)]])
        q = '표는 갑국과 을국이 자동차와 의류 1단위를 생산하는 데 드는 비용이다. 양국이 비교 우위 상품에 특화하여 1:1로 교환할 때에 대한 설명으로 옳은 것은? (단, 생산 요소는 생산비만큼만 있다.)'
        ex = (f'자동차 1단위의 기회비용: 갑국 의류 {fr(F(a1, b1))}, 을국 의류 {fr(F(a2, b2))} → 갑국은 자동차, 을국은 의류에 비교 우위가 있어 특화.\n'
              f'갑국: 자동차 2단위({2 * a1}원)를 만들어 1단위를 의류(갑국 가치 {b1}원)와 교환 → {a1 + b1}원 가치 → {g1}원 이익.\n'
              f'을국: 의류 2단위({2 * b2}원)를 만들어 1단위를 자동차(을국 가치 {a2}원)와 교환 → {a2 + b2}원 가치 → {g2}원 이익.')
        return q, ch, ex, 5, fig

    # ── 환율 ──
    def fx(self, t):
        rng = self.rng
        up = rng.random() < .5
        why = rng.choice(['외국인 투자 자금이 대거 빠져나가면서', '미국의 금리 인상으로 달러 수요가 늘면서'] if up else ['수출이 크게 늘어 달러가 많이 들어오면서', '외국인 투자 자금이 대거 들어오면서'])
        eff = [  # (환율 상승 시 참인 문장, 환율 상승 시 거짓인 문장)
            ('수출품의 외화 표시 가격이 내려간다', '수출품의 외화 표시 가격이 올라간다'),
            ('수입품의 원화 표시 가격이 올라간다', '수입품의 원화 표시 가격이 내려간다'),
            ('달러로 빌린 외채의 원화 환산액이 늘어난다', '달러로 빌린 외채의 원화 환산액이 줄어든다'),
            ('미국에 유학 중인 자녀를 둔 부모의 송금 부담이 커진다', '미국에 유학 중인 자녀를 둔 부모의 송금 부담이 줄어든다'),
            ('우리나라 사람의 해외여행이 줄어든다', '우리나라 사람의 해외여행이 늘어난다'),
            ('우리나라를 찾는 외국인 관광객이 늘어난다', '우리나라를 찾는 외국인 관광객이 줄어든다'),
            ('수입 원자재 가격이 올라 국내 물가가 오를 수 있다', '수입 원자재 가격이 내려 국내 물가가 내릴 수 있다'),
        ]
        rows = rng.sample(eff, 4)
        ntrue = rng.choice([2, 2, 3])
        truth = [True] * ntrue + [False] * (4 - ntrue)
        rng.shuffle(truth)
        stmts = [(r[0] if up else r[1]) if ok else (r[1] if up else r[0]) for r, ok in zip(rows, truth)]
        q = (f'다음 기사의 ㉮로 나타날 현상으로 옳은 것만을 <보기>에서 있는 대로 고른 것은? (단, 환율 변동 이외의 조건은 고려하지 않는다.)\n\n'
             f'{why} ㉮ 원/달러 환율이 크게 {"상승" if up else "하락"}하였다.\n\n<보기>\n' + '\n'.join(f'{BK[k]}. {s}.' for k, s in enumerate(stmts)))
        ex = f'환율 {"상승 = 원화 가치 하락: 수출↑ 수입↓ 외채 부담↑ 물가↑ 해외여행↓ 외국인 방문↑ 유학 송금 부담↑" if up else "하락 = 원화 가치 상승: 수출↓ 수입↑ 외채 부담↓ 물가↓ 해외여행↑ 외국인 방문↓ 유학 송금 부담↓"}.'
        return q, bogi_choices(rng, truth, t), ex, 4

    # ── 부양비 ──
    def dep(self, t):
        rng = self.rng
        while True:
            w = rng.randrange(10, 31) * 100
            y, o = rng.randrange(3, 13) * 5, rng.randrange(2, 13) * 5
            if (o * 100) % y == 0 and y != o:
                break
        young, old = w * y // 100, w * o // 100
        aging = o * 100 // y
        true = [f'유소년 부양비는 {y}이다', f'노년 부양비는 {o}이다', f'총부양비는 {y + o}이다', f'노령화 지수는 {aging}이다']
        false = [f'유소년 부양비는 {o}이다', f'노년 부양비는 {y}이다', f'총부양비는 {y + o + 10}이다', f'노령화 지수는 {y * 100 // o if (y * 100) % o == 0 else aging + 50}이다',
                 f'총부양비는 {abs(o - y)}이다', '유소년층 인구가 노년층 인구보다 많다' if young < old else '노년층 인구가 유소년층 인구보다 많다']
        correct = rng.choice(true)
        ch = place(rng, correct + '.', [f + '.' for f in false if f not in true], t)
        fig = dict(type='table', unit='(단위: 만 명)', header=['구분', '0~14세', '15~64세', '65세 이상'], rows=[['인구', f'{young:,}', f'{w:,}', f'{old:,}']])
        q = '표는 갑국의 연령별 인구를 나타낸 것이다. 이에 대한 설명으로 옳은 것은?'
        ex = f'유소년 부양비 = {young}÷{w}×100 = {y}, 노년 부양비 = {old}÷{w}×100 = {o}, 총부양비 = {y + o}, 노령화 지수 = {old}÷{young}×100 = {aging}.'
        return q, ch, ex, 7, fig

    # ── 외부 효과 사례 ──
    def ext(self, t):
        rng = self.rng
        cases = [('양봉업자가 꿀을 생산하자 주변 과수원의 열매 수확량이 늘었다', 1, '생산'),
                 ('기업의 신기술 개발이 다른 기업과 사회 전체의 편익도 늘렸다', 1, '생산'),
                 ('공장이 폐수를 흘려보내 하류의 어민들이 피해를 입었다', -1, '생산'),
                 ('화력 발전소의 매연으로 주변 주민들이 호흡기 질환을 앓게 되었다', -1, '생산'),
                 ('독감 예방 접종을 받으면 주변 사람들의 감염 위험도 줄어든다', 1, '소비'),
                 ('사람들이 교육을 많이 받을수록 사회 전체의 생산성과 시민 의식이 높아진다', 1, '소비'),
                 ('흡연자의 담배 연기로 주변 사람들이 간접흡연 피해를 입는다', -1, '소비'),
                 ('밤늦게 이웃이 크게 튼 음악 소리로 주변 사람들이 잠을 설쳤다', -1, '소비')]
        desc, s, side = rng.choice(cases)
        st = []
        st.append(('시장 거래량이 사회적 최적 거래량보다 많다', s < 0))
        st.append(('시장 거래량이 사회적 최적 거래량보다 적다', s > 0))
        if side == '생산':
            st.append(('사적 비용이 사회적 비용보다 크다', s > 0))
            st.append(('사적 비용이 사회적 비용보다 작다', s < 0))
        else:
            st.append(('사적 편익이 사회적 편익보다 크다', s < 0))
            st.append(('사적 편익이 사회적 편익보다 작다', s > 0))
        st.append(('정부는 보조금을 지급하여 문제를 개선할 수 있다', s > 0))
        st.append(('정부는 세금이나 벌금을 부과하여 문제를 개선할 수 있다', s < 0))
        st.append((f'{"과소" if s > 0 else "과다"} {side} 문제가 나타난다', True))
        st.append((f'{"과다" if s > 0 else "과소"} {side} 문제가 나타난다', False))
        for _ in range(100):
            pick = rng.sample(st, 4)
            truth = [p[1] for p in pick]
            if 1 <= sum(truth) <= 3 and len({p[0][:10] for p in pick}) >= 3:
                break
        q = f'다음 사례에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?\n\n"{desc}."\n\n<보기>\n' + '\n'.join(f'{BK[k]}. {p[0]}.' for k, p in enumerate(pick))
        kind = '긍정적' if s > 0 else '부정적'
        ex = (f'{side} 측면의 {kind} 외부 효과다. ' + ('과소 ' + side + '(시장 거래량 < 사회적 최적), ' if s > 0 else '과다 ' + side + '(시장 거래량 > 사회적 최적), ')
              + (('사적 비용 > 사회적 비용' if s > 0 else '사적 비용 < 사회적 비용') if side == '생산' else ('사적 편익 < 사회적 편익' if s > 0 else '사적 편익 > 사회적 편익'))
              + (', 해결은 보조금 지급.' if s > 0 else ', 해결은 세금·벌금 부과.'))
        return q, bogi_choices(rng, truth, t), ex, 3

    # ── 재화 분류 ──
    def goods(self, t):
        rng = self.rng
        items = [('국방', '공공재', False, False), ('치안', '공공재', False, False), ('공해상의 물고기', '공유재', False, True), ('공유지의 목초지', '공유재', False, True),
                 ('막히는 유료 도로', '사유재', True, True), ('한산한 유료 도로', '인위적 희소 자원', True, False), ('유료 소프트웨어', '인위적 희소 자원', True, False)]
        name, cat, ex_, ri = rng.choice(items)
        desc = lambda e, r, c: f'{"배제성이 있고" if e else "배제성이 없고"} {"경합성이 있는" if r else "경합성이 없는"} {c}에 해당한다'
        combos = [(True, True, '사유재'), (True, False, '인위적 희소 자원'), (False, True, '공유재'), (False, False, '공공재')]
        correct = desc(ex_, ri, cat)
        wrongs = [desc(e, r, c) for e, r, c in combos if c != cat] + [desc(not ex_, ri, cat), desc(ex_, not ri, cat)]
        ch = place(rng, correct + '.', [w + '.' for w in wrongs], t)
        q = f"'{name}'에 대한 설명으로 옳은 것은?"
        return q, ch, f'{name}: {correct}. (배제성=대가를 내지 않으면 못 씀, 경합성=한 사람이 쓰면 다른 사람 몫이 줄어듦)', 3

    # ── 자본주의 단계 ──
    def cap(self, t):
        rng = self.rng
        stages = [('상업 자본주의', '16~18세기', ['절대 왕정의 중상주의', '신항로 개척과 식민지 확대', '유통 과정에서 이윤 추구']),
                  ('산업 자본주의', '18~19세기', ['산업 혁명과 공장제 기계 공업', '애덤 스미스의 보이지 않는 손', '정부 개입을 최소화하는 작은 정부']),
                  ('독점 자본주의', '19세기 말', ['카르텔·트러스트·콘체른', '소수 대기업의 시장 지배', '빈부 격차와 열악한 노동 환경']),
                  ('수정 자본주의', '20세기', ['대공황과 뉴딜 정책', '케인스의 유효 수요 이론', '정부의 적극적 개입과 사회 보장 확대']),
                  ('신자유주의', '20세기 말', ['석유 파동과 스태그플레이션', '프리드먼·하이에크', '공기업 민영화와 규제 완화'])]
        if rng.random() < .5:
            s = rng.choice(stages)
            kws = rng.sample(s[2], 2)
            ch = place(rng, s[0], [x[0] for x in stages if x is not s], t)
            return (f'다음 키워드와 관련 깊은 자본주의는?\n\n#{kws[0].replace(" ", "_")}  #{kws[1].replace(" ", "_")}', ch, f'{s[0]}({s[1]}): {", ".join(s[2])}.', 1)
        sel = sorted(rng.sample(range(5), 4))
        order = sel[:]
        rng.shuffle(order)
        lab = LAB[:4]
        shown = {lab[i]: stages[order[i]] for i in range(4)}
        correct = ' → '.join(sorted(lab, key=lambda L: stages.index(shown[L])))
        perms = [' → '.join(p) for p in itertools.permutations(lab)]
        ch = place(rng, correct, perms, t)
        q = '(가)~(라)를 등장한 순서대로 옳게 나열한 것은?\n\n' + '\n'.join(f'{L} 특징: {rng.choice(shown[L][2])}' for L in lab)
        return q, ch, '순서: ' + ' → '.join(f'{L} {shown[L][0]}' for L in sorted(lab, key=lambda L: stages.index(shown[L]))) + '.', 1

    # ── 분쟁 ──
    def conflict(self, t):
        rng = self.rng
        cs = [('북아일랜드 분쟁', '개신교와 가톨릭 간의 종교 갈등'), ('카슈미르 분쟁', '인도와 파키스탄 간의 영토 및 종교 분쟁'),
              ('나이지리아 분쟁', '남부 크리스트교와 북부 이슬람교 간의 갈등'), ('시리아 내전', '정부군과 반군의 대립, 수니파와 시아파 간 종파 갈등'),
              ('이스라엘-팔레스타인 분쟁', '이스라엘과 팔레스타인 사람들 간의 종교·민족·영토 갈등'), ('우크라이나-러시아 전쟁', '양국의 국경 지대에서 시작된 전쟁'),
              ('댜오위다오(센카쿠 열도) 분쟁', '동중국해 남부의 섬들을 둘러싼 일본·중국·타이완의 영유권 분쟁'), ('남중국해(난사 군도) 분쟁', '자원을 둘러싼 주변 국가 간의 영유권 분쟁'),
              ('미얀마 내전', '군부와 민주화 세력 간의 대립, 로힝야족에 대한 박해'), ('멕시코 분쟁', '마약 카르텔과 이를 제압하려는 정부군·시민 자경단 사이의 분쟁')]
        rows = rng.sample(cs, 6)
        bad_i, swap_i = 0, 1
        wrong = f'{rows[bad_i][0]} – {rows[swap_i][1]}'
        rights = [f'{n} – {c}' for n, c in rows[2:]]
        ch = place(rng, wrong, rights, t)
        return ('국제 분쟁과 그 원인을 잘못 연결한 것은?', ch, f'{rows[bad_i][0]}: {rows[bad_i][1]}. ("{rows[swap_i][1]}"은(는) {rows[swap_i][0]}의 원인이다.)', 6)

    # ── 인구 변천 모형(그래프 읽기) ──
    def transition(self, t):
        rng = self.rng
        N = 48  # 곡선 점 49개, 구간 (가)~(라)는 12칸씩
        sig = lambda x, c, k: 1 / (1 + math.exp(-k * (x - c)))
        for _ in range(300):
            bh, dh = rng.uniform(.88, .95), rng.uniform(.78, .86)
            bl = rng.uniform(.18, .28)
            dl = bl - rng.uniform(0, .08)
            bc, dc, k = rng.uniform(.58, .64), rng.uniform(.29, .35), rng.uniform(13, 16)
            b = [round(bh - (bh - bl) * sig(i / N, bc, k), 3) for i in range(N + 1)]
            d = [round(dh - (dh - dl) * sig(i / N, dc, k), 3) for i in range(N + 1)]
            seg = lambda a, g: a[12 * g:12 * g + 13]
            mean = lambda a, g: sum(seg(a, g)) / 13
            mb, md = [mean(b, g) for g in range(4)], [mean(d, g) for g in range(4)]
            mr = [x - y for x, y in zip(mb, md)]  # 구간별 인구 증가율(출생률-사망률)
            drop_b = [seg(b, g)[0] - seg(b, g)[-1] for g in range(4)]
            drop_d = [seg(d, g)[0] - seg(d, g)[-1] for g in range(4)]
            cands = []  # (템플릿, 문장, 참거짓, 근거 값)
            big = lambda x, y: abs(x - y) >= .1  # 차이가 곡선 높이의 0.1 이상일 때만 문장으로 쓴다
            for x, y in itertools.permutations(range(4), 2):
                for key, m, nm in (('mb', mb, '출생률'), ('md', md, '사망률'), ('mr', mr, '인구 증가율')):
                    if big(m[x], m[y]):
                        cands.append((key, f'{LAB[x]}는 {LAB[y]}보다 {nm}이 높다', m[x] > m[y], f'구간 평균 {nm} {LAB[x]} {m[x]:.2f}, {LAB[y]} {m[y]:.2f}'))
            for key, vals, what, ev in (('db', drop_b, '출생률이 가장 급격히 감소하는', '구간별 출생률 감소량'), ('dd', drop_d, '사망률이 가장 급격히 감소하는', '구간별 사망률 감소량'),
                                        ('mx', mr, '인구 증가율이 가장 높은', '구간별 인구 증가율(평균 출생률-평균 사망률)')):
                top = sorted(vals, reverse=True)
                if top[0] - top[1] >= .15:  # 1·2위 차이가 0.15 이상일 때만
                    for x in range(4):
                        cands.append((key, f'{what} 구간은 {LAB[x]}이다', vals[x] == top[0], ev + ' ' + ', '.join(f'{LAB[g]} {vals[g]:.2f}' for g in range(4))))
            keys = sorted({c[0] for c in cands})
            if len(keys) < 4:
                continue
            for _ in range(60):
                pick = [rng.choice([c for c in cands if c[0] == kk]) for kk in rng.sample(keys, 4)]
                if 1 <= sum(p[2] for p in pick) <= 3:
                    break
            else:
                continue
            break
        else:
            raise RuntimeError('transition')
        texts, truth, evid = [p[1] for p in pick], [p[2] for p in pick], [p[3] for p in pick]
        q = ('그래프는 어느 나라의 인구 변천 과정을 나타낸 것이다. (가)~(라) 구간에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은? (단, 인구 증가율은 출생률에서 사망률을 뺀 값이다.)\n\n<보기>\n'
             + '\n'.join(f'{BK[i]}. {x}.' for i, x in enumerate(texts)))
        names = ['고위 정체기(출생률·사망률 모두 높아 인구 증가 정체)', '초기 팽창기(사망률 급감, 출생률 높음 → 증가율 최고)',
                 '후기 팽창기(출생률 급감, 증가율 둔화)', '저위 정체기(출생률·사망률 모두 낮아 인구 증가 정체)']
        ex = ('인구 변천 모형에서 (가)~(라)는 1~4단계 순서다. ' + ' / '.join(f'{LAB[g]} {g + 1}단계 {names[g]}' for g in range(4)) + '.\n'
              + '구간별 평균 출생률·사망률(그래프 높이 0~1): ' + ', '.join(f'{LAB[g]} {mb[g]:.2f}·{md[g]:.2f}' for g in range(4)) + '.\n'
              + '\n'.join(f'{BK[i]}: ' + ('옳음' if ok else '틀림') + f' - {evid[i]}.' for i, ok in enumerate(truth)))
        return q, bogi_choices(rng, truth, t), ex, 7, dict(type='transition', birth=b, death=d)

    # ── 인구 피라미드(그림 읽기) ──
    SHAPES = {  # 0~4, 5~9, ..., 75~79, 80세 이상의 상대 크기
        '피라미드형': [1, .87, .76, .66, .57, .49, .42, .36, .31, .26, .22, .18, .15, .12, .09, .06, .04],
        '종형': [.9, .93, .96, .98, 1, 1.02, 1.03, 1.03, 1.02, 1, .96, .9, .8, .68, .56, .44, .32],
        '방추형': [.5, .54, .6, .7, .82, .94, 1.04, 1.1, 1.12, 1.1, 1.04, .96, .88, .8, .7, .6, .5],
        '별형': [.5, .46, .46, .6, .95, 1.4, 1.5, 1.42, 1.25, 1, .8, .62, .48, .36, .26, .18, .1],
        '표주박형': [.7, .66, .64, .55, .38, .32, .34, .4, .55, .72, .86, .95, 1, 1, .9, .76, .6],
    }
    PYR_DESC = {'피라미드형': '유소년층이 많고 노년층이 적은 개발도상국형', '종형': '유소년층과 청장년층이 비슷한 선진국형', '방추형': '유소년층이 적고 노년층이 많은 저출산 선진국형',
                '별형': '청장년층 유입이 많은 도시형', '표주박형': '청장년층이 유출된 농촌형'}
    PYR_PAIRS = list(itertools.combinations(SHAPES, 2))

    @staticmethod
    def pyr_stats(a):  # 5세 단위 17칸 -> (유소년 비율, 노년 비율, 중위 연령, 노령화 지수, 총부양비)
        tot = sum(a)
        young, work, old = sum(a[:3]), sum(a[3:13]), sum(a[13:])
        c, med = 0, None
        for i, v in enumerate(a):
            if c + v >= tot / 2:
                med = 5 * i + 5 * (tot / 2 - c) / v
                break
            c += v
        return young / tot * 100, old / tot * 100, med, old / young * 100, (young + old) / work * 100

    def pyramid(self, t):
        rng = self.rng
        pairs = self.PYR_PAIRS
        names = list(pairs[(self.n - 1 + 3 * self.tries) % len(pairs)])
        self.tries += 1
        rng.shuffle(names)
        for _ in range(40):
            arrs = []
            for nm in names:
                a = [v * (1 + rng.uniform(-.05, .05)) for v in self.SHAPES[nm]]
                tot = sum(a)
                arrs.append([round(v * 100 / tot, 2) for v in a])
            st = [self.pyr_stats(a) for a in arrs]
            MIN = (5, 5, 5, 20, 8)  # 지표별 최소 절대 차이: 비율 5%p, 중위 연령 5세, 노령화 지수 20, 총부양비 8
            diff = lambda x, y, i: abs(x - y) >= MIN[i] and abs(x - y) / min(x, y) >= .15  # 절대 차이와 상대 차이 15%를 둘 다 만족할 때만 문장으로 쓴다
            cands = []
            for key, idx, nm in (('young', 0, '유소년층 인구 비율'), ('old', 1, '노년층 인구 비율'), ('med', 2, '중위 연령'), ('aging', 3, '노령화 지수'), ('dep', 4, '총부양비')):
                for x, y in ((0, 1), (1, 0)):
                    if diff(st[x][idx], st[y][idx], idx):
                        cands.append((key, f'{LAB[x]}는 {LAB[y]}보다 {nm}{"이" if (ord(nm[-1]) - 0xAC00) % 28 else "가"} 높다', st[x][idx] > st[y][idx]))
            for x in (0, 1):
                if diff(st[x][0], st[x][1], 0):
                    cands.append(('yo', f'{LAB[x]}는 노년층 인구 비율이 유소년층 인구 비율보다 높다', st[x][1] > st[x][0]))
                if diff(st[x][3], 100, 3):
                    cands.append(('100', f'{LAB[x]}의 노령화 지수는 100보다 크다', st[x][3] > 100))
            keys = sorted({c[0] for c in cands})
            if len(keys) < 4:
                continue
            ok = False
            for _ in range(60):
                ks = rng.sample(keys, 4)
                if 'yo' in ks and '100' in ks:  # 두 보기는 같은 사실(노년>유소년 = 노령화 지수>100)
                    continue
                pick = [rng.choice([c for c in cands if c[0] == kk]) for kk in ks]
                if 1 <= sum(p[2] for p in pick) <= 3:
                    ok = True
                    break
            if ok:
                break
        else:
            raise Retry('pyramid')  # 이 유형 짝으로는 읽을 만한 보기가 모자란다: build가 다음 짝으로 다시 부른다
        texts, truth = [p[1] for p in pick], [p[2] for p in pick]
        q = ('그림은 두 나라 (가), (나)의 인구 피라미드이다. 이에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은? (단, 0~14세는 유소년층, 15~64세는 생산 가능 인구, 65세 이상은 노년층이다.)\n\n<보기>\n'
             + '\n'.join(f'{BK[i]}. {x}.' for i, x in enumerate(texts)))
        ex = ('인구 피라미드 유형: ' + ', '.join(f'{LAB[i]} {nm}({self.PYR_DESC[nm]})' for i, nm in enumerate(names)) + '.\n'
              + ', '.join(f'{LAB[i]}: 유소년층 {s[0]:.0f}%, 노년층 {s[1]:.0f}%, 중위 연령 약 {s[2]:.0f}세, 노령화 지수 {s[3]:.0f}, 총부양비 {s[4]:.0f}' for i, s in enumerate(st)) + '.\n'
              + ' / '.join(f'{BK[i]}: ' + ('옳음' if ok else '틀림') for i, ok in enumerate(truth)) + '. (노령화 지수 = 노년층÷유소년층×100)')
        return q, bogi_choices(rng, truth, t), ex, 7, dict(type='pyramid', labels=['(가)', '(나)'], pops=arrs)

PLAN = ['tf_bogi'] * 7 + ['tf_one'] * 3 + ['energy'] * 2 + ['opp'] * 2 + ['comp_max', 'comp_cost', 'fx', 'dep', 'goods', 'cap', 'conflict', 'transition', 'pyramid'] + ['ext'] * 2
TOPIC_OF = {'opp': 2, 'comp_max': 5, 'comp_cost': 5, 'fx': 4, 'dep': 7, 'ext': 3, 'goods': 3, 'cap': 1, 'conflict': 6, 'transition': 7, 'pyramid': 7}
SEEN = set()
FIG_KEYWORDS = {'opp': ['기회비용', '순편익'], 'comp_max': ['비교 우위'], 'comp_cost': ['비교 우위'], 'dep': ['부양비', '노령화'],
                'transition': ['인구 변천 모형', '출생률', '사망률'], 'pyramid': ['인구 피라미드', '노령화 지수']}
SECRET_NAMES = {'transition': ['고위', '저위', '정체기', '팽창기', '단계'], 'pyramid': ['피라미드형', '종형', '방추형', '별형', '표주박형']}

def raw_nums(fig):  # 그림에 적힌 숫자(표의 값). 곡선·피라미드 값은 소수라 문장에 쓰이지 않는다.
    if not fig or fig['type'] != 'table':
        return set()
    return {int(x.replace(',', '')) for row in fig['rows'] for c in row[1:] for x in re.findall(r'\d[\d,]*', c)}

def leaks(q, fig):  # 발문·<보기>에 그림의 숫자가 그대로 나오면 True
    return bool(raw_nums(fig) & {int(x.replace(',', '')) for x in re.findall(r'\d[\d,]*', q)})

def check_fig(kind, q, fig):  # 그림 문제 검사: 정답·유형 이름이 새지 않는지, 해설에 단원 키워드가 있는지
    assert not leaks(q['question'], fig), q['question']
    assert not any(w in q['question'] for w in SECRET_NAMES.get(kind, [])), q['question']
    assert set(fig) <= {'type', 'unit', 'header', 'rows', 'birth', 'death', 'labels', 'pops'}, set(fig)
    blob = json.dumps(fig, ensure_ascii=False)
    assert not any(w in blob for w in ('answer', 'truth', '정답', '옳', '고위', '정체기', '피라미드형', '종형', '방추형', '별형', '표주박형')), blob[:80]
    has = [w in q['explanation'] for w in FIG_KEYWORDS[kind]]
    assert all(has) if kind in SECRET_NAMES else any(has), q['explanation'][:60]  # 변천·피라미드는 키워드 전부, 나머지는 하나 이상

def fig_key(fig):  # 중복 검사용 그림 구조: 소수 난수는 빼고 정수로 반올림한 값만 쓴다
    if not fig:
        return ''
    if fig['type'] == 'table':
        return json.dumps(fig, sort_keys=True, ensure_ascii=False)
    if fig['type'] == 'transition':  # 구간 경계 5곳의 출생률·사망률을 0~5 정수로
        return str([[round(v * 5) for v in fig[k][::12]] for k in ('birth', 'death')])
    return str([[round(v) for v in p] for p in fig['pops']])  # 피라미드: 연령층별 정수 %

def build(n):
    rng = random.Random(500 + n)
    g = Gen(rng)
    g.n = n
    targets = [i for i in range(5) for _ in range(5)]
    rng.shuffle(targets)
    plan = PLAN[:]
    rng.shuffle(plan)
    # 개념 문제 10개가 단원을 고르게 돌도록(8단원 에너지는 암기 문제 2개가 따로 맡는다)
    topics = [1, 2, 3, 4, 5, 6, 7] + rng.sample([1, 2, 3, 4, 5, 6, 7, 8], 3)
    rng.shuffle(topics)
    qs = []
    for kind, t in zip(plan, targets):
        for _ in range(300):
            try:
                if kind in ('tf_bogi', 'tf_one'):
                    q, ch, ex, topic, *fig = getattr(g, kind)(t, topics[len([x for x in qs if x['kind'] in ('tf_bogi', 'tf_one')]) % 10])
                else:
                    q, ch, ex, topic, *fig = getattr(g, kind)(t)
            except Retry:
                continue
            fig = fig[0] if fig else None
            key = q + '|' + '|'.join(sorted(ch)) + '|' + fig_key(fig)
            if key not in SEEN and not leaks(q, fig):
                break
        else:
            raise RuntimeError(kind)
        SEEN.add(key)
        if fig:
            check_fig(kind, dict(question=q, explanation=ex), fig)
        assert len(ch) == 5 and len(set(ch)) == 5, (kind, ch)
        qs.append(dict(kind=kind, question=q, choices=ch, answer=t + 1, explanation=ex, basis=f'프린트 {TOPIC[topic]} 단원', topic=topic, figure=fig))
    for q in qs:
        q.pop('kind'); q.pop('topic')
    return dict(title=f'통합사회2 실전 모의고사 {n}회', subject='통합사회', grade='고1', scope='Ⅰ 자본주의 ~ Ⅴ 인구·에너지',
                analysis=dict(trend='작년 시험처럼 <보기> 고르기와 계산 문제(기회비용, 비교 우위, 환율, 부양비)를 많이 넣었어요. 계산 문제는 숫자를 회마다 새로 뽑아요.',
                              focus='프린트 전 단원(자본주의, 경제 체제, 합리적 선택, 시장 실패, 금융·환율, 무역, 세계화와 평화, 인구, 에너지)에서 고르게 출제했어요.',
                              keyPoints=['기회비용 = 명시적 비용 + 포기한 최선의 대안 가치', '비교 우위: 기회비용이 더 작은 재화', '외부 효과: 긍정=과소·보조금 / 부정=과다·세금', '환율 상승·하락의 효과 표']),
                questions=qs)

if __name__ == '__main__':
    quizzes = [build(n) for n in range(1, N_SETS + 1)]
    figqs = [q for quiz in quizzes for q in quiz['questions'] if q['figure']]
    for url, q in zip(figs.render([q['figure'] for q in figqs], 'society_mocks'), figqs):  # 그림은 한 번에 모아서 렌더링
        q['figure'] = url
    for n, quiz in enumerate(quizzes, 1):
        c = Counter(q['answer'] for q in quiz['questions'])
        assert len(quiz['questions']) == 25 and all(c[i] == 5 for i in range(1, 6)), c
        assert sum(1 for q in quiz['questions'] if q['figure']) == 7
        assert sum(1 for q in quiz['questions'] if '(BP, 2022 자료 기준)' in q['question']) >= 1  # 회차마다 에너지 암기 문제가 있어야 한다
        assert sum(len(q['figure'] or '') for q in quiz['questions']) <= 2_000_000
        json.dump(quiz, open(os.path.join(OUT, f'society_mock{n}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('ok', N_SETS, 'sets; TF rows used min/max:', min(USE[r[1]] for r in TF), max(USE[r[1]] for r in TF))
