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
 # 프린트 59쪽 자원의 특성·에너지 자원의 종류와 특징
 (8, '자원은 매장량이 한정되어 있어 언젠가는 고갈되는 유한성이 있다', '자원은 매장량이 무한하여 언제까지나 고갈되지 않는 유한성이 있다'),
 (8, '자원의 편재성은 특정 자원이 일부 지역에 편중되어 분포하는 특성으로, 자원의 국제 이동이 나타나는 요인이다', '자원의 편재성은 모든 지역에 자원이 고르게 분포하는 특성으로, 자원의 국제 이동이 필요 없게 한다'),
 (8, '자원의 가변성은 기술적 수준, 경제적 조건, 문화적 배경 등에 따라 자원의 의미와 가치가 달라지는 특성이다', '자원의 가변성은 시대와 장소가 달라져도 자원의 의미와 가치가 변하지 않는 특성이다'),
 (8, '자원은 자연으로부터 얻을 수 있는 것 중 인간에게 이용 가치가 있고 기술적, 경제적으로 이용 가능한 것이다', '자원은 자연으로부터 얻을 수 있는 모든 것으로, 이용 가능성과는 관계가 없다'),
 (8, '석유, 석탄, 천연가스는 화석 에너지이고 태양열(광), 풍력은 신재생 에너지이다', '석유, 석탄, 천연가스는 신재생 에너지이고 태양열(광), 풍력은 화석 에너지이다'),
 (8, '화석 에너지는 생산 지역과 소비 지역이 일치하지 않아 국제 이동량이 많다', '화석 에너지는 생산 지역과 소비 지역이 대부분 일치하여 국제 이동량이 적다'),
 (8, '석탄은 18세기 산업 혁명기에 증기 기관의 연료로 이용되면서 소비가 증가하였다', '석탄은 19세기 내연기관의 발명과 자동차의 발달로 수요가 급증하였다'),
 (8, '석탄은 주로 제철 공업이나 화력 발전 등 산업용으로 이용된다', '석탄은 주로 자동차 등 수송용 연료로 이용된다'),
 (8, '석탄은 화석 연료 중 연소할 때 대기 오염물질 배출량이 가장 많다', '석탄은 화석 연료 중 연소할 때 대기 오염물질 배출량이 가장 적다'),
 (8, '석탄은 석유나 천연가스에 비해 여러 지역에 골고루 매장되어 있다', '석탄은 석유나 천연가스에 비해 일부 지역에 집중해서 매장되어 있다'),
 (8, '석탄은 고기 조산대 주변에 주로 매장되어 있다', '석탄은 신생대 제3기 층의 배사 구조에 주로 매장되어 있다'),
 (8, '석탄은 화석 에너지 중 편재성이 작은 편이어서 생산량 대비 국제 이동량이 상대적으로 적다', '석탄은 화석 에너지 중 편재성이 큰 편이어서 생산량 대비 국제 이동량이 가장 많다'),
 (8, '석유는 내연기관이 발명되고 자동차 등 운송 수단이 발달하면서 수요가 급증하였다', '석유는 증기 기관이 발명되고 산업 혁명이 일어나면서 수요가 급증하였다'),
 (8, '석유는 현재 세계 1차 에너지 소비 구조에서 차지하는 비율이 가장 높다', '석유는 현재 세계 1차 에너지 소비 구조에서 차지하는 비율이 가장 낮다'),
 (8, '석유는 석유 화학 제품의 원료로 생활용품, 의복, 약품 등의 재료로도 이용된다', '석유는 연료로만 이용되고 생활용품이나 의복, 약품의 재료로는 이용되지 않는다'),
 (8, '전 세계 석유 매장량의 절반 정도가 서남아시아의 페르시아만에 집중되어 있다', '전 세계 석유 매장량의 절반 정도가 동남아시아의 열대 우림 지역에 집중되어 있다'),
 (8, '석유는 신생대 제3기 층의 배사 구조에 주로 매장되어 있다', '석유는 고기 조산대 주변에 주로 매장되어 있다'),
 (8, '석유는 지역적 편재성이 커서 국제 이동량이 많다', '석유는 지역적 편재성이 작아서 국제 이동량이 적다'),
 (8, '서남아시아는 석유 생산 국가의 수출 비율이 높다', '서남아시아는 석유 생산 국가의 수입 비율이 높다'),
 (8, '천연가스는 산업용(발전), 가정용(난방), 상업용으로 이용된다', '천연가스는 주로 자동차 등 수송용으로만 이용된다'),
 (8, '천연가스는 냉동 액화 기술(LNG)의 발달과 파이프라인 건설로 운반과 사용이 편리해지면서 소비량이 급증하였다', '천연가스는 증기 기관의 발명으로 운반과 사용이 편리해지면서 소비량이 급증하였다'),
 (8, '천연가스는 화석 에너지 중 연소할 때 대기 오염물질 배출량이 가장 적다', '천연가스는 화석 에너지 중 연소할 때 대기 오염물질 배출량이 가장 많다'),
 (8, '천연가스는 신생대 제3기 층의 배사 구조에 석유와 함께 매장되어 있는 경우가 많다', '천연가스는 고기 조산대 주변에 석탄과 함께 매장되어 있는 경우가 많다'),
 (8, '러시아에서 유럽으로 이어지는 천연가스의 육상 구간은 주로 파이프라인을 이용한다', '러시아에서 유럽으로 이어지는 천연가스의 육상 구간은 주로 액화 천연가스(LNG) 수송선을 이용한다'),
 (8, '서남아시아 및 동남아시아에서 동아시아로 이어지는 천연가스의 해상 구간은 주로 액화 천연가스(LNG) 수송선을 이용한다', '서남아시아 및 동남아시아에서 동아시아로 이어지는 천연가스의 해상 구간은 주로 파이프라인을 이용한다'),
 (8, '세계의 에너지 소비량은 지속해서 증가하였으며 우리나라도 마찬가지이다', '세계의 에너지 소비량은 지속해서 감소하였으나 우리나라는 증가하였다'),
 # 1~4단원 보강
 (1, '독점 자본주의는 산업 자본주의 아래 기업 간의 지나친 경쟁으로 소수 자본가가 시장을 지배하면서 나타났다', '독점 자본주의는 정부의 적극적인 시장 개입으로 시장 실패를 해결하기 위해 나타났다'),
 (1, '자본주의는 생산 수단을 민간의 개인이나 기업이 소유해야 한다는 이념에 근거한 경제 운용 방식이다', '자본주의는 생산 수단을 국가가 소유해야 한다는 이념에 근거한 경제 운용 방식이다'),
 (1, '애덤 스미스는 보이지 않는 손이 시장의 가격 기능을 통해 자원을 효율적으로 배분한다고 보았다', '애덤 스미스는 정부의 적극적인 개입이 자원을 효율적으로 배분한다고 보았다'),
 (1, '산업 자본주의에서는 공장제 기계 공업으로 상품의 대량 생산이 가능해졌다', '산업 자본주의에서는 신항로 개척과 식민지 무역이 주된 이윤의 원천이었다'),
 (1, '뉴딜 정책에는 테네시 계곡 개발 공사법과 사회 보장법 등이 포함된다', '뉴딜 정책은 공기업 민영화와 복지 축소를 핵심 내용으로 한다'),
 (1, '신자유주의는 노동 시장의 유연성 강화와 기업에 대한 세금 감면을 추구한다', '신자유주의는 노동 시장의 규제 강화와 기업에 대한 세금 인상을 추구한다'),
 (1, '정부 실패는 시장 실패를 개선하기 위한 정부의 개입이 오히려 비효율을 초래하는 현상이다', '정부 실패는 시장이 불완전하여 자원의 배분이 효율적으로 이루어지지 못하는 상태이다'),
 (1, '신자유주의는 시장의 효율성을 높이지만 빈부 격차를 심화할 수 있다는 비판을 받는다', '신자유주의는 시장의 효율성을 낮추지만 빈부 격차를 완화한다는 평가를 받는다'),
 (1, '수정 자본주의는 혼합 경제라고도 하며 개인의 자율성을 바탕으로 정부가 개입한다', '수정 자본주의는 계획 경제라고도 하며 정부가 모든 생산 수단을 소유한다'),
 (2, '기본적인 경제 문제에는 무엇을 얼마나, 어떻게, 누구를 위해 생산할 것인가가 있다', '기본적인 경제 문제에는 무엇을 얼마나 생산할 것인가만 있다'),
 (2, '시장 경제 체제의 한계로는 빈부 격차 발생과 환경 오염 등이 있다', '시장 경제 체제의 한계로는 사유 재산권 제한에 따른 이익 추구 동기 약화가 있다'),
 (2, '계획 경제 체제는 자원 배분의 형평성을 효율성보다 중시한다', '계획 경제 체제는 자원 배분의 효율성을 형평성보다 중시한다'),
 (2, '계획 경제 체제는 개별 경제 주체의 경제 활동 자유를 제한한다', '계획 경제 체제는 개별 경제 주체의 경제 활동 자유를 최대한 보장한다'),
 (2, '시장 경제 체제는 의사 결정 주체가 개별 경제 주체이고 경제 문제 해결 수단이 시장 가격 기구이다', '시장 경제 체제는 의사 결정 주체가 정부이고 경제 문제 해결 수단이 정부의 명령과 계획이다'),
 (2, '재산권 보장은 시장 경제 요소이고 공공복리에 따른 재산권 제한은 계획 경제 요소이다', '재산권 보장은 계획 경제 요소이고 공공복리에 따른 재산권 제한은 시장 경제 요소이다'),
 (2, '오늘날 대부분의 국가는 혼합 경제 체제를 채택하고 있다', '오늘날 대부분의 국가는 전통 경제 체제를 채택하고 있다'),
 (2, '순편익은 편익에서 기회비용을 뺀 값이다', '순편익은 편익에서 명시적 비용만을 뺀 값이다'),
 (2, '여러 대안 중 순편익이 가장 큰 대안을 선택하는 것이 합리적이다', '여러 대안 중 편익이 가장 큰 대안을 선택하는 것이 합리적이다'),
 (2, '경기 불황이 우려되어 가계가 소비를 줄이고 저축을 늘리는 것은 개인에게는 합리적이어도 사회 전체에는 불황을 심화시킬 수 있다', '경기 불황이 우려되어 가계가 소비를 줄이고 저축을 늘리는 것은 개인에게도 사회 전체에도 항상 합리적이다'),
 (2, '비용과 편익을 정확하게 파악하기 어려운 경우에는 합리적 선택에 한계가 있다', '비용과 편익은 항상 정확하게 파악할 수 있어 합리적 선택에는 한계가 없다'),
 (3, '독점은 상품을 공급하는 기업이 하나인 경우이고 과점은 기업이 담합할 정도로 소수인 경우이다', '독점은 기업이 담합할 정도로 소수인 경우이고 과점은 상품을 공급하는 기업이 하나인 경우이다'),
 (3, '공공재는 대가를 지불하지 않은 사람도 혜택을 누릴 수 있다', '공공재는 대가를 지불하지 않은 사람은 소비에서 배제된다'),
 (3, '백신 접종은 긍정적 외부 효과로 과소 소비가 나타날 수 있다', '백신 접종은 부정적 외부 효과로 과다 소비가 나타날 수 있다'),
 (3, '흡연은 부정적 외부 효과로 과다 소비가 나타날 수 있다', '흡연은 긍정적 외부 효과로 과소 소비가 나타날 수 있다'),
 (3, '신기술 개발은 긍정적 외부 효과로 과소 생산이 나타날 수 있다', '신기술 개발은 부정적 외부 효과로 과다 생산이 나타날 수 있다'),
 (3, '정보의 비대칭성은 판매자와 소비자가 가진 거래 정보의 양과 질이 서로 다른 상태이다', '정보의 비대칭성은 판매자와 소비자가 가진 거래 정보의 양과 질이 서로 같은 상태이다'),
 (3, '합리적 소비는 가격과 품질을 고려하는 소비이고 윤리적 소비는 생산과 유통 전 과정을 고려하는 소비이다', '합리적 소비는 생산과 유통 전 과정을 고려하는 소비이고 윤리적 소비는 가격과 품질만 고려하는 소비이다'),
 (3, '시장 경제는 효율성은 높지만 분배가 불공정해질 수 있어 정부가 소득 재분배 정책을 시행한다', '시장 경제는 분배가 항상 공정하므로 정부가 소득 재분배 정책을 시행할 필요가 없다'),
 (3, '정부는 공공재가 사회적 최적 생산량보다 적게 생산되므로 직접 생산하여 공급한다', '정부는 공공재가 사회적 최적 생산량보다 많이 생산되므로 생산을 제한한다'),
 (4, '자산 관리의 수익성은 가치 상승이나 이자 수익을 기대하는 정도이다', '자산 관리의 수익성은 자산을 현금으로 쉽게 바꿀 수 있는 정도이다'),
 (4, '환금성(유동성)은 자산을 현금으로 쉽게 바꿀 수 있는 정도이다', '환금성(유동성)은 원금 손실 위험이 낮은 정도이다'),
 (4, '예금은 수익성이 낮고 안전성과 유동성이 높은 편이다', '예금은 수익성이 높고 안전성과 유동성이 낮은 편이다'),
 (4, '환율이 상승하면 수입품의 원화 표시 가격이 올라 수입이 감소한다', '환율이 상승하면 수입품의 원화 표시 가격이 내려 수입이 증가한다'),
 (4, '환율이 하락하면 외채의 원화 환산액이 줄어 외채 상환 부담이 감소한다', '환율이 하락하면 외채의 원화 환산액이 늘어 외채 상환 부담이 증가한다'),
 (4, '청년기는 대체로 수입이 지출보다 적은 시기이다', '청년기는 대체로 수입이 지출보다 많아 자산을 축적하는 시기이다'),
 (4, '노년기에는 은퇴로 소득이 줄고 생활비와 의료비 등 소비가 늘어 수입이 지출보다 적다', '노년기에는 소득이 늘고 소비가 줄어 수입이 지출보다 많다'),
 (4, '100-나이 원칙은 100에서 나이를 뺀 비율만큼을 수익성이 높은 자산에 투자하는 것이다', '100-나이 원칙은 100에서 나이를 뺀 비율만큼을 안전성이 높은 자산에 투자하는 것이다'),
 (4, '72의 법칙은 72를 연간 복리 수익률로 나누어 원금이 두 배가 되는 기간을 구하는 것이다', '72의 법칙은 72에 연간 복리 수익률을 곱하여 원금이 두 배가 되는 기간을 구하는 것이다'),
 (4, '기준 금리는 중앙은행이 결정한다', '기준 금리는 시중 은행이 각자 결정한다'),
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


PROPS = {'유한성': ('매장량이 한정되어 언젠가는 고갈됨(가채 연수)', ['석유를 계속 캐내어 쓰면 언젠가 매장량이 바닥날 수 있다', '자원을 채굴하여 쓸수록 이용할 수 있는 햇수(가채 연수)가 줄어든다']),
         '편재성': ('특정 자원이 일부 지역에 편중되어 분포함, 국제 이동의 요인', ['석유 매장량의 절반 정도가 페르시아만 일대에 집중되어 있다', '자원이 일부 지역에 치우쳐 있어 다른 지역으로의 국제 이동이 일어난다']),
         '가변성': ('기술 수준, 경제적 조건, 문화적 배경에 따라 자원의 의미와 가치가 달라짐', ['내연기관이 발명되고 자동차가 보급되면서 석유의 가치가 크게 높아졌다', '액화 기술이 발달하여 천연가스를 먼 곳까지 운반해 쓸 수 있게 되었다'])}
FEAT = {'석탄': ['18세기 산업 혁명기에 증기 기관의 연료로 이용되면서 소비가 증가하였다', '주로 제철 공업이나 화력 발전 등 산업용으로 이용된다', '화석 연료 중 연소할 때 대기 오염물질 배출량이 가장 많다',
                '석유나 천연가스에 비해 여러 지역에 골고루 매장되어 있다', '고기 조산대 주변에 주로 매장되어 있다', '화석 에너지 중 편재성이 작은 편이고 국제 이동량도 상대적으로 적다'],
        '석유': ['내연기관이 발명되고 자동차 등 운송 수단이 발달하면서 수요가 급증하였다', '현재 세계 1차 에너지 소비 구조에서 차지하는 비율이 가장 높다', '전 세계 매장량의 절반 정도가 서남아시아의 페르시아만에 집중되어 있다',
               '지역적 편재성이 커서 국제 이동량이 많다', '화학 제품의 원료로 생활용품, 의복, 약품 등의 재료로도 이용된다', '서남아시아는 이 자원을 생산하는 국가의 수출 비율이 높다'],
        '천연가스': ['냉동 액화 기술(LNG)과 파이프라인 건설로 운반과 사용이 편리해지면서 소비량이 급증하였다', '화석 에너지 중 연소할 때 대기 오염물질 배출량이 가장 적다',
                 '러시아에서 유럽으로 이어지는 육상 구간은 주로 파이프라인으로 운반한다', '서남아시아·동남아시아에서 동아시아로 이어지는 해상 구간은 액화 상태로 수송선을 이용해 운반한다', '가정용(난방)과 상업용으로도 이용된다']}
ECON = {'시장 경제 체제': ['시장 가격이 신호등 역할을 하여 사회적 자원을 효율적으로 배분한다', '자원 배분의 효율성을 형평성보다 중시한다', '생산 수단의 사유와 개인의 이익 추구를 보장한다'],
        '계획 경제 체제': ['정부의 명령과 계획에 따라 경제 문제를 해결한다', '생산 수단이 원칙적으로 국유화된다', '사유 재산권 제한으로 이익 추구 동기가 약화되어 비효율적으로 자원이 배분될 수 있다', '자원 배분의 형평성을 효율성보다 중시한다'],
        '혼합 경제 체제': ['시장 경제 체제의 틀을 유지하는 가운데 계획 경제적 요소가 혼합되어 있다', '시장 경제 체제의 부작용을 완화하기 위해 오늘날 대부분의 국가가 채택하고 있다'],
        '전통 경제 체제': ['전통, 관습, 종교 등에 따라 경제를 운영한다']}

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

    # ── 부양비 표(간단한 숫자판): 생산 가능 인구를 100·200·400으로 두고 비율을 10%의 배수로 잡아 암산으로 풀린다 ──
    def dep(self, t):
        rng = self.rng
        w = rng.choice([100, 200, 400])
        y, o = rng.choice([10, 20, 30, 40, 50]), rng.choice([10, 20, 30, 40, 50])
        if y == o or (o * 100) % y:  # 노령화 지수가 정수로 떨어질 때만
            raise Retry
        young, old = w * y // 100, w * o // 100
        aging = o * 100 // y
        true = [f'유소년 부양비는 {y}이다', f'노년 부양비는 {o}이다', f'총부양비는 {y + o}이다', f'노령화 지수는 {aging}이다']
        false = [f'유소년 부양비는 {o}이다', f'노년 부양비는 {y}이다', f'총부양비는 {y + o + 10}이다', f'총부양비는 {abs(o - y)}이다', f'노령화 지수는 {aging + 50}이다',
                 '유소년층 인구가 노년층 인구보다 많다' if young < old else '노년층 인구가 유소년층 인구보다 많다']
        correct = rng.choice(true)
        ch = place(rng, correct + '.', [f + '.' for f in false if f not in true], t)
        fig = dict(type='table', unit='(단위: 만 명)', header=['구분', '0~14세', '15~64세', '65세 이상'], rows=[['인구', str(young), str(w), str(old)]])
        q = '표는 갑국의 연령별 인구를 나타낸 것이다. 이에 대한 설명으로 옳은 것은?'
        ex = f'유소년 부양비 = {young}÷{w}×100 = {y}, 노년 부양비 = {old}÷{w}×100 = {o}, 총부양비 = {y + o}, 노령화 지수 = {old}÷{young}×100 = {aging}.'
        return q, ch, ex, 7, fig

    # ── 자원의 특성 ──
    def prop3(self, t):
        rng = self.rng
        names = list(PROPS)
        if rng.random() < .5:
            order = names[:]
            rng.shuffle(order)
            q = '다음 사례가 나타내는 자원의 특성을 (가)~(다)에 옳게 짝지은 것은?\n\n' + '\n'.join(f'{LAB[i]} {rng.choice(PROPS[order[i]][1])}' for i in range(3))
            correct = ', '.join(f'{LAB[i]} {order[i]}' for i in range(3))
            perms = [', '.join(f'{LAB[i]} {p[i]}' for i in range(3)) for p in itertools.permutations(names)]
            ch = place(rng, correct, perms, t)
        else:
            nm = rng.choice(names)
            q = f'자원의 {nm}을 보여 주는 사례로 가장 적절한 것은?'
            others = [e for k in names if k != nm for e in PROPS[k][1]]
            ch = place(rng, rng.choice(PROPS[nm][1]) + '.', [e + '.' for e in others], t)
        ex = ' / '.join(f'{k}: {PROPS[k][0]}' for k in names)
        return q, ch, ex, 8

    # ── 석탄·석유·천연가스 특징 ──
    def res_feat(self, t):
        rng = self.rng
        names = list(FEAT)
        if rng.random() < .55:
            order = names[:]
            rng.shuffle(order)
            q = '다음 설명에 해당하는 에너지 자원을 (가)~(다)에 옳게 짝지은 것은?\n\n' + '\n'.join(f'{LAB[i]} {rng.choice(FEAT[order[i]])}' for i in range(3))
            correct = ', '.join(f'{LAB[i]} {order[i]}' for i in range(3))
            perms = [', '.join(f'{LAB[i]} {p[i]}' for i in range(3)) for p in itertools.permutations(names)]
            ch = place(rng, correct, perms, t)
        else:
            nm = rng.choice(names)
            d = rng.sample(FEAT[nm], 2)
            q = '다음 설명에 해당하는 에너지 자원은?\n\n' + '\n'.join(f'• {x}' for x in d)
            ch = place(rng, nm, [x for x in names if x != nm] + ['태양열', '풍력'], t)
        ex = ' / '.join(f'{k}: {FEAT[k][0]}' for k in names)
        return q, ch, ex, 8

    # ── 경제 체제 ──
    def econ_sys(self, t):
        rng = self.rng
        names = list(ECON)
        if rng.random() < .5:
            three = rng.sample(names, 3)
            order = three[:]
            rng.shuffle(order)
            q = '다음 설명에 해당하는 경제 체제를 (가)~(다)에 옳게 짝지은 것은?\n\n' + '\n'.join(f'{LAB[i]} {rng.choice(ECON[order[i]])}' for i in range(3))
            correct = ', '.join(f'{LAB[i]} {order[i]}' for i in range(3))
            perms = [', '.join(f'{LAB[i]} {p[i]}' for i in range(3)) for p in itertools.permutations(three)]
            ch = place(rng, correct, perms, t)
            ex = ' / '.join(f'{k}: {ECON[k][0]}' for k in three)
        else:
            truth = [True] * rng.choice([1, 2, 3])
            truth += [False] * (4 - len(truth))
            rng.shuffle(truth)
            used, stm, subs = set(), [], []
            for ok in truth:
                sub = rng.choice([x for x in names if x not in subs] or names)
                subs.append(sub)
                if ok:
                    pool = ECON[sub]
                else:
                    ban = {'혼합 경제 체제': {'시장 경제 체제'}, '시장 경제 체제': {'혼합 경제 체제'}}.get(sub, set())  # 겹치는 특징은 거짓 보기로 쓰지 않는다
                    pool = [c for k in names if k != sub and k not in ban for c in ECON[k]]
                pool = [c for c in pool if c not in used]
                if not pool:
                    raise Retry
                c = rng.choice(pool)
                used.add(c)
                stm.append(f'{jo(sub, "은", "는")} {c}')
            q = '경제 체제에 대한 설명으로 옳은 것만을 <보기>에서 있는 대로 고른 것은?\n\n<보기>\n' + '\n'.join(f'{BK[i]}. {x}.' for i, x in enumerate(stm))
            ch = bogi_choices(rng, truth, t)
            ex = ' / '.join(f'{BK[i]}: ' + ('옳음' if ok else '틀림') for i, ok in enumerate(truth)) + '.'
        return q, ch, ex, 2


M.FIG_KEYWORDS['city_rank'] = ['세계 도시']
M.FIG_KEYWORDS['fx_table'] = ['환율']

# 27문제, 작년 시험(27문항: 경제 12, 세계화와 평화 7, 인구 4, 에너지 4)에 맞춘 단원별 문제 수(회차마다 같다)
UNIT_COUNT = {1: 4, 2: 2, 3: 3, 4: 2, 5: 1, 6: 7, 7: 4, 8: 4}
N_Q = sum(UNIT_COUNT.values())
KU = Counter()  # 많이 쓴 유형은 덜 고른다
RARE_OPP, RARE_COMP = set(), set()  # 합리적 선택(기회비용)·비교 우위 그림 문제가 들어가는 회차(드물게)
MAP_USED = Counter()


def choose(rng, menu, k):
    pick = sorted(menu, key=lambda x: KU[x] + rng.random())[:k]
    for x in pick:
        KU[x] += 1
    return pick


def plan_for(n, rng):
    """회차 n의 문제 구성: 단원마다 유형 목록에서 골라, 회차마다 유형 조합이 달라진다."""
    p = choose(rng, ['tf_bogi:1', 'tf_one:1', 'cap', 'tf_one_b:1', 'tf_bogi_b:1'], 4)                           # 1단원 4
    p += (['opp'] if n in RARE_OPP else []) + choose(rng, ['tf_bogi:2', 'tf_one:2', 'econ_sys', 'tf_one_b:2'], 2 - (n in RARE_OPP))  # 2단원 2
    p += choose(rng, ['tf_bogi:3', 'tf_one:3', 'ext', 'goods'], 3)                                         # 3단원 3
    p += ['fx_table'] + choose(rng, ['tf_bogi:4', 'tf_one:4', 'fx'], 1)                                    # 4단원 2
    p += [rng.choice(['comp_max', 'comp_cost'])] if n in RARE_COMP else choose(rng, ['tf_bogi:5', 'tf_one:5', 'trade_view'], 1)  # 5단원 1
    even = n % 2 == 0
    p += ['city_rank'] + (['map_conf'] if even else []) + choose(rng, ['tf_bogi:6', 'tf_one:6', 'intl_actor', 'violence', 'realism', 'mnc', 'glob_prob', 'conflict', 'conflict2', 'tf_one_b:6'], 6 - even)  # 6단원 7
    p += choose(rng, ['dep', 'transition', 'pyramid'], 2) + choose(rng, ['tf_bogi:7', 'tf_one:7', 'tf_one_b:7'], 2)  # 7단원 4
    p += ['energy'] * 2 + (['map_energy'] + choose(rng, ['res_feat', 'prop3', 'tf_one:8'], 1) if not even else choose(rng, ['res_feat', 'prop3', 'tf_one:8', 'tf_bogi:8'], 2))  # 8단원 4
    return p


def build2(n):
    import society_maps as SM
    rng = random.Random(900 + n)
    g = Gen2(rng)
    g.n = n
    plan = plan_for(n, rng)
    rng.shuffle(plan)
    targets = [i for i in range(5) for _ in range(N_Q // 5)] + rng.sample(range(5), N_Q % 5)  # 27문제: 정답 번호 5개씩 + 2개 번호는 6개
    rng.shuffle(targets)
    qs = []
    for kind, t in zip(plan, targets):
        for _ in range(400):
            try:
                if kind.startswith('map_'):
                    gens = SM.CONF_MAPS if kind == 'map_conf' else SM.ENERGY_MAPS
                    q, ch, ex, topic_, *fig = gens[(n // 2) % len(gens)](rng, t, MAP_USED)
                elif ':' in kind:
                    base, topic = kind.split(':')
                    base = base[:-2] if base.endswith('_b') else base  # 같은 유형을 한 회차에 둘 쓰려고 붙인 별칭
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
        if fig and fig['type'] == 'table':
            M.check_fig(kind, dict(question=q, explanation=ex), fig)
        qs.append(dict(kind=kind, question=q, choices=ch, answer=t + 1, explanation=ex, basis=f'프린트 {M.TOPIC[topic_]} 단원', topic=topic_, figure=fig))
    return dict(title=f'통합사회2 실전 모의고사 {n}회', subject='통합사회', grade='고1', scope='Ⅰ 자본주의 ~ Ⅴ 인구·에너지',
                analysis=dict(trend='이번 회차는 국제 무역, 세계화와 평화처럼 국제 사회를 다루는 문제를 늘리고, 문제 유형(<보기> 고르기, 사례 분류, 갑·을 입장 비교, 표 읽기, 세계 지도, 짝짓기)을 다양하게 섞었어요.',
                              focus='세계화와 평화(국제 행위 주체, 폭력과 평화, 현실주의·이상주의, 다국적 기업), 국제 무역, 환율, 에너지 자원(생산·소비·수출·수입 순위와 석탄·석유·천연가스의 특징)을 중심으로 출제했어요.',
                              keyPoints=['국제 행위 주체: 국가, 정부 간 국제 기구, 국제 비정부 기구', '직접적·구조적·문화적 폭력, 소극적·적극적 평화', '현실주의=세력 균형, 이상주의=협력과 신뢰', '석유·석탄·천연가스 생산·소비·수출·수입 1~3위와 특징']),
                questions=qs)


if __name__ == '__main__':
    preload()
    rr = random.Random(7)
    picked = rr.sample(range(FIRST, LAST + 1), 4)
    RARE_OPP, RARE_COMP = set(picked[:2]), set(picked[2:])
    TOPICS_OUT = {}
    quizzes = [build2(n) for n in range(FIRST, LAST + 1)]
    figqs = [q for quiz in quizzes for q in quiz['questions'] if q['figure']]
    for url, q in zip(figs.render([q['figure'] for q in figqs], 'society_mocks2'), figqs):
        q['figure'] = url
    for n, quiz in zip(range(FIRST, LAST + 1), quizzes):
        qs = quiz['questions']
        c = Counter(q['answer'] for q in qs)
        assert len(qs) == N_Q and sorted(c.values()) == [5, 5, 5, 6, 6], c
        units = Counter(q['topic'] for q in qs)
        assert dict(units) == UNIT_COUNT, (n, sorted(units.items()))
        nf = sum(1 for q in qs if q['figure'])
        assert nf in (5, 6), nf  # 표·그래프 4~5개 + 지도 1개
        assert sum('(BP, 2022 자료 기준)' in q['question'] for q in qs) >= 1
        assert sum(q['kind'] in ('opp', 'comp_max', 'comp_cost') for q in qs) <= 1
        assert sum(len(q['figure'] or '') for q in qs) <= 2_000_000
        TOPICS_OUT[n] = [q['topic'] for q in qs]  # 약점 분석(단원 분류) 점검용
        print(n, 'kinds', sorted(Counter(q['kind'] for q in qs).items()))
        for q in qs:
            q.pop('kind'); q.pop('topic')
        json.dump(quiz, open(os.path.join(M.OUT, f'society_mock{n}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(TOPICS_OUT, open(os.path.join(M.OUT, 'topics2.json'), 'w'))
    print('ok', FIRST, '~', LAST)
