import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { validateQuiz } from '../src/validate.js';

const OUT = new URL('../scripts/out/', import.meta.url);
const mocks = Array.from({ length: 10 }, (_, i) => `society_mock${i + 1}.json`);
const mocks2 = Array.from({ length: 10 }, (_, i) => `society_mock${i + 11}.json`); // 11~20회: society_mocks2.py
const all = [...mocks, ...mocks2, 'society_set.json'];
const load = (f) => (fs.existsSync(new URL(f, OUT)) ? JSON.parse(fs.readFileSync(new URL(f, OUT), 'utf8')) : null);
const data = Object.fromEntries(all.map((f) => [f, load(f)]));
if (all.some((f) => !data[f])) console.log('결과 JSON 없음: python3 -I scripts/society_mocks.py 로 먼저 생성하세요');
const raw = (f) => fs.readFileSync(new URL(f, OUT), 'utf8');

// 파일이 없으면 건너뛰고, 있으면 fn(quiz)를 실행한다.
function each(name, files, fn) {
  for (const f of files) {
    test(`${f}: ${name}`, (t) => {
      if (!data[f]) return t.skip('결과 파일 없음');
      fn(data[f], f);
    });
  }
}
const isMock = (f) => f !== 'society_set.json';
const figs = (quiz) => quiz.questions.map((x, i) => [x, i + 1]).filter(([x]) => x.figure);
// 발문에도 '<보기>에서'가 나오므로, 줄바꿈이 앞뒤에 있는 표지로 발문과 <보기> 본문을 나눈다.
const MARK = '\n<보기>\n';
const stem = (x) => x.question.split(MARK)[0];
const bogi = (x) => (x.question.includes(MARK) ? x.question.split(MARK).slice(1).join(MARK) : '');

each('validateQuiz 통과', all, (q) => assert.equal(validateQuiz(q), null));

// 석유·석탄·천연가스 생산·소비·수출·수입 암기 문항: 회차마다 1개 이상, 조사 표기가 깨지지 않아야 한다.
each('에너지 암기 문항이 1개 이상, 조사 "을(를)" 같은 자리표시 없음', [...mocks, ...mocks2], (q) => {
  const en = q.questions.filter((x) => x.question.includes('(BP, 2022 자료 기준)'));
  assert.ok(en.length >= 1);
  for (const x of en) assert.ok(!/을\(를\)|은\(는\)|이\(가\)/.test(x.question + x.choices.join('')), x.question);
});

each('25문제, 그림 7개', mocks, (q) => {
  assert.equal(q.questions.length, 25);
  assert.equal(figs(q).length, 7);
});
each('25문제, 그림 5개', ['society_set.json'], (q) => {
  assert.equal(q.questions.length, 25);
  assert.equal(figs(q).length, 5);
});

each('figure는 JPEG data URL, 길이 제한', all, (q, f) => {
  const P = 'data:image/jpeg;base64,';
  for (const [x, n] of figs(q)) {
    assert.ok(x.figure.startsWith(P), `${n}번 접두사`);
    assert.ok(x.figure.length <= 300000, `${n}번 길이 ${x.figure.length}`);
    const b = Buffer.from(x.figure.slice(P.length), 'base64');
    assert.ok(b[0] === 0xff && b[1] === 0xd8, `${n}번 JPEG 시그니처 아님`);
  }
  assert.ok(raw(f).length <= 2000000, `세트 길이 ${raw(f).length}`);
});

each('정답 1~5가 5개씩', [...mocks, 'society_set.json'], (q) => {
  const c = [0, 0, 0, 0, 0, 0];
  q.questions.forEach((x) => c[x.answer]++);
  assert.deepEqual(c.slice(1), [5, 5, 5, 5, 5]);
});
each('27문제: 정답 1~5가 5개 이상 6개 이하(두 번호만 6개)', mocks2, (q) => {
  const c = [0, 0, 0, 0, 0, 0];
  q.questions.forEach((x) => c[x.answer]++);
  assert.deepEqual(c.slice(1).sort(), [5, 5, 5, 6, 6]);
});
each('정답은 1~5 정수', ['society_set.json'], (q) => {
  q.questions.forEach((x, i) => assert.ok(Number.isInteger(x.answer) && x.answer >= 1 && x.answer <= 5, `${i + 1}번`));
});

each('보기 5개가 서로 다름', all, (q) => {
  q.questions.forEach((x, i) => {
    assert.equal(x.choices.length, 5, `${i + 1}번 보기 수`);
    assert.equal(new Set(x.choices).size, 5, `${i + 1}번 보기 중복`);
  });
});

test('20개 모의고사 전체에서 같은 문제 없음', (t) => {
  const both = [...mocks, ...mocks2];
  if (both.some((f) => !data[f])) return t.skip('결과 파일 없음');
  const seen = new Map();
  for (const f of both) {
    data[f].questions.forEach((x, i) => {
      const key = JSON.stringify([x.question, x.choices]); // 발문+<보기>+보기만. 그림이 달라도 같은 문제로 본다
      assert.ok(!seen.has(key), `${f} ${i + 1}번이 ${seen.get(key)}와 같음`);
      seen.set(key, `${f} ${i + 1}번`);
    });
  }
});

const VALUE_LINE = /\d[\d,.]*\s*(만\s*명|만\s*원|원\b)|최대 생산량\s*[:은는]?\s*\d|\d\s*최대 생산량/;
const STAGE_TYPE = /고위 정체기|초기 팽창기|후기 팽창기|저위 정체기|피라미드형|종형|방추형|별형|표주박형/;
const POP = /인구 변천|인구 피라미드/; // 구현 문구가 '인구 변천 과정'이라 '모형'보다 넓게 잡음

each('그림 문제 발문에 표 값이 없음', all, (q) => {
  for (const [x, n] of figs(q)) {
    const s = stem(x);
    assert.ok(!s.includes('•'), `${n}번 • 있음`);
    assert.ok(!VALUE_LINE.test(s), `${n}번 발문에 표 값: ${s.match(VALUE_LINE)?.[0]}`);
  }
});

// 발문과 <보기> 본문에서 단계·유형 이름을 찾는다. 없으면 undefined.
const stageLeak = (x) => (stem(x) + '\n' + bogi(x)).match(STAGE_TYPE)?.[0];
each('인구 변천·피라미드 문제에 단계·유형 이름 없음', all, (q) => {
  const hit = figs(q).filter(([x]) => POP.test(stem(x)));
  for (const [x, n] of hit) {
    assert.ok(x.question.includes(MARK), `${n}번: <보기> 표지가 없어 본문을 검사하지 못함`);
    assert.equal(stageLeak(x), undefined, `${n}번: ${stageLeak(x)}`);
  }
});
test('음성: <보기> 본문의 단계 이름을 잡아낸다', () => {
  const bad = { figure: 'x', question: '그래프는 인구 변천 과정이다. 옳은 것은 <보기>에서 고른 것은?' + MARK + 'ㄱ. (가)는 고위 정체기이다.\nㄴ. (나)는 후기 팽창기이다.' };
  assert.ok(POP.test(stem(bad)));
  assert.equal(stem(bad).includes('고위 정체기'), false); // 발문만 보면 놓친다
  assert.equal(stageLeak(bad), '고위 정체기');
  assert.equal(stageLeak({ question: '인구 피라미드이다.' + MARK + 'ㄱ. 방추형이다.' }), '방추형');
  assert.equal(stageLeak({ question: '인구 피라미드이다.' + MARK + 'ㄱ. 중위 연령이 높다.' }), undefined);
});
each('인구 그림 문제(변천·피라미드)가 2개 이상 검사됨', mocks, (q) => {
  assert.ok(figs(q).filter(([x]) => POP.test(stem(x))).length >= 2, '변천·피라미드 문제를 못 찾음');
});

each('그림 문제 해설에 단원 키워드', all, (q) => {
  for (const [x, n] of figs(q)) assert.match(x.explanation, /기회비용|순편익|비교 우위|부양비|노령화|인구 변천 모형|인구 피라미드|세계 도시|다국적|환율|분쟁|내전|전쟁|석유|석탄|천연가스/, `${n}번`);
});

test('음성: figure가 외부 URL이면 검증 실패', (t) => {
  const q = data['society_mock1.json'];
  if (!q) return t.skip('결과 파일 없음');
  const c = structuredClone(q);
  c.questions.find((x) => x.figure).figure = 'https://x.example/a.png';
  assert.equal(typeof validateQuiz(c), 'string');
});

// 11~20회: 국제 문제 비중, 비교 우위·합리적 선택 축소, 회차마다 다른 유형 구성
const INTL = /세계화|다국적|세계 도시|국제 사회|국제 분쟁|국제 무역|국제 분업|평화|폭력|현실주의|이상주의|자유 무역|보호 무역|환율/;
const COMP = /비교 우위|기회비용|순편익/;
each('27문제(작년 시험과 같은 수), 그림 5~6개(표·그래프 + 지도 1개), 비교 우위·합리적 선택 문제 1개 이하', mocks2, (q) => {
  assert.equal(q.questions.length, 27);
  assert.ok([5, 6].includes(figs(q).length), `그림 ${figs(q).length}개`);
  const comp = q.questions.filter((x) => COMP.test(stem(x)) && !/(BP, 2022|<보기>)/.test(stem(x)) || (x.figure && COMP.test(x.explanation)));
  assert.ok(comp.length <= 1, `비교 우위·기회비용 문제 ${comp.length}개`);
});
each('국제 문제가 9개 이상', mocks2, (q) => {
  const n = q.questions.filter((x) => INTL.test(x.question + x.explanation)).length;
  assert.ok(n >= 9, `국제 문제 ${n}개`);
});
test('11~20회는 회차마다 문제 유형 구성이 다름(같은 구성이 반복되지 않음)', (t) => {
  if (mocks2.some((f) => !data[f])) return t.skip('결과 파일 없음');
  const sig = (q) => q.questions.map((x) => (x.figure ? 'F' : '') + x.question.split('\n')[0].slice(0, 8)).sort().join('|');
  const sigs = mocks2.map((f) => sig(data[f]));
  assert.equal(new Set(sigs).size, sigs.length);
  // 회차마다 새 유형(행위 주체·폭력·갑을 입장·공간적 분업·세계 도시 표)이 고르게 퍼져야 한다
  for (const w of ['다국적 기업 ', '갑, 을의 입장', '공간적 분업', '행위 주체', '폭력']) {
    const k = mocks2.filter((f) => data[f].questions.some((x) => x.question.includes(w))).length;
    assert.ok(k >= 3 && k <= 10, `${w}: ${k}개 회차`);
  }
});

// 지도 문제: 회차마다 정확히 1개, 짝수 회차는 국제 분쟁 위치, 홀수 회차는 에너지 자원 국가 위치
mocks2.forEach((f, i) => {
  test(`${f}: 지도 문제 1개(${(i + 11) % 2 === 0 ? '분쟁' : '에너지'})`, (t) => {
    if (!data[f]) return t.skip('결과 파일 없음');
    const maps = data[f].questions.filter((x) => /지도/.test(x.question));
    assert.equal(maps.length, 1);
    assert.ok(maps[0].figure, '지도 그림 없음');
    assert.ok((i + 11) % 2 === 0 ? /분쟁|전쟁|내전/.test(maps[0].question + maps[0].explanation) : maps[0].question.includes('(BP, 2022 자료 기준)'));
    assert.ok(!/지도/.test(data[f].questions.filter((x) => x !== maps[0]).map((x) => x.question).join('')));
  });
});

// 단원별 문제 수(작년 27문항 비율): 1단원 4, 2단원 2, 3단원 3, 4단원 2, 5단원 1, 6단원 7, 7단원 4, 8단원 4 (생성기가 scripts/out/topics2.json 에 단원을 적어 둔다)
test('11~20회 단원별 문제 수', (t) => {
  const f = new URL('topics2.json', OUT);
  if (!fs.existsSync(f)) return t.skip('topics2.json 없음');
  const T = JSON.parse(fs.readFileSync(f, 'utf8'));
  for (let n = 11; n <= 20; n++) {
    const c = {};
    T[n].forEach((u) => (c[u] = (c[u] || 0) + 1));
    assert.deepEqual(c, { 1: 4, 2: 2, 3: 3, 4: 2, 5: 1, 6: 7, 7: 4, 8: 4 }, `${n}회`);
  }
});

// 59쪽 에너지 자원 특징 문제가 10개 회차 합쳐 여러 번 나옴
test('11~20회에 자원의 특성·석탄 석유 천연가스 특징 문제가 있음', (t) => {
  if (mocks2.some((f) => !data[f])) return t.skip('결과 파일 없음');
  const n = mocks2.flatMap((f) => data[f].questions).filter((x) => /편재성|가변성|유한성|고기 조산대|배사 구조|LNG|내연기관|파이프라인|가채 연수/.test(x.question + x.choices.join('') + x.explanation)).length;
  assert.ok(n >= 12, `${n}개`);
});
