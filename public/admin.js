import { $, el, NUM, store, renderMath, api, analysisView } from './common.js';

const MAX_SIDE = 2000;            // px; keeps small text readable while staying under Gemini's 20MB inline limit
const photos = { past: [], print: [] }; // canvases of resized photos
let draft = null;                  // generated quiz waiting for review

// ---------- login ----------
const pwHeader = () => ({ 'x-admin-password': store.get('adminPw', '') });
$('#loginBtn').onclick = async () => {
  $('#loginErr').textContent = '';
  try {
    await api('/api/auth', { headers: { 'x-admin-password': $('#pw').value } });
    store.set('adminPw', $('#pw').value);
    $('#login').hidden = true;
    $('#app').hidden = false;
    loadQuizzes();
  } catch (e) {
    $('#loginErr').textContent = e.message;
  }
};
$('#pw').onkeydown = (e) => { if (e.key === 'Enter') $('#loginBtn').click(); }; // must not return false: that blocks typing
// this script loads after the admin screen is shown, so never overwrite what was already typed
const savedPw = store.get('adminPw', '');
if (savedPw && !$('#pw').value) { $('#pw').value = savedPw; $('#loginBtn').click(); }

// ---------- photos ----------
async function toCanvas(file) {
  const bmp = await createImageBitmap(file);
  const s = Math.min(1, MAX_SIDE / Math.max(bmp.width, bmp.height));
  const c = el('canvas', { width: Math.round(bmp.width * s), height: Math.round(bmp.height * s) });
  c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
  bmp.close();
  return c;
}
function drawThumbs(kind) {
  $(`#${kind}Thumbs`).replaceChildren(...photos[kind].map((c, i) =>
    el('div', { className: 'thumb' },
      el('img', { src: c.toDataURL('image/jpeg', 0.5), alt: `${i + 1}쪽` }),
      el('button', { textContent: '×', title: '빼기', onclick: () => { photos[kind].splice(i, 1); drawThumbs(kind); } }))));
}
for (const kind of ['past', 'print']) {
  $('#' + kind).onchange = async (e) => {
    for (const f of e.target.files) {
      try { photos[kind].push(await toCanvas(f)); } catch { alert(`${f.name}: 열 수 없는 사진이에요 (JPG/PNG로 올려 주세요)`); }
    }
    e.target.value = '';
    drawThumbs(kind);
  };
}

// ---------- Gemini ----------
const prompt = (m) => `너는 한국 고등학교 내신 시험 출제 전문가야. 과목: ${m.subject || '사진을 보고 판단'}, 학년: ${m.grade}, 시험 범위: ${m.scope || '올해 프린트 전체'}.
아래 사진들은 [사진 번호]로 표시돼 있어. "작년 시험지"는 이 학교의 작년 같은 시험이고, "올해 프린트"는 올해 선생님이 수업에서 나눠준 자료야.

1단계 분석 (analysis)
- trend: 작년 시험의 출제 경향 (단원별 비중, 난이도, 자주 나온 유형, 그림·그래프·표·지문을 어떻게 활용했는지)
- focus: 올해 프린트에서 선생님이 강조한 내용 (밑줄, 별표, 동그라미, 손글씨 필기, 반복되는 개념)
- keyPoints: 올해 시험에 나올 가능성이 높은 핵심 포인트 5~10개

2단계 예상문제 (questions)
- 객관식 5지선다 정확히 25문제. 서술형·단답형은 절대 만들지 마.
- 작년 시험의 말투·난이도·유형 비율을 따르되, 내용은 올해 프린트 범위에서 출제해. 작년 문제를 그대로 베끼지 마.
- 정답은 반드시 하나. answer는 정답 보기 번호(1~5). 정답 번호가 한쪽으로 몰리지 않게 골고루 섞어.
- choices에는 ①, 1. 같은 번호를 붙이지 말고 내용만 써.
- explanation: 정답인 이유와, 헷갈리기 쉬운 오답이 틀린 이유.
- basis: 출제 근거 (예: "올해 프린트 2쪽 별표 친 ○○ 개념", "작년 시험 14번과 같은 유형").
- 수식·화학식은 LaTeX로 $...$ 안에 써.
- 국어·영어처럼 지문이 필요한 문제는 필요한 지문을 question 안에 직접 옮겨 적어.

그림 활용 (중요)
- 사진 속 그림·그래프·표·도표·지도·실험 장치·도형은 적극적으로 문제에 활용해. 특히 올해 프린트의 그림과, 작년 시험에서 그림이 나왔던 유형은 그림 문제로 만들어.
- 그림을 쓰는 문제는 figure에 {"image": 사진 번호, "box": [ymin, xmin, ymax, xmax]}를 넣어. box는 사진 크기를 0~1000으로 정규화한 좌표이고, 문제 글자나 보기는 빼고 그림 부분만 꼭 맞게 감싸.
- 그림을 쓰는 문제는 문제 글에서 그림을 "<자료>"라고 불러. 그림 속에 정답이 그대로 적혀 있지 않은지 확인해.
- 그림이 필요 없는 문제는 figure를 null로.${m.request ? `

관리자 요청사항 (위 지시와 부딪히면 이 요청을 우선해)
${m.request}` : ''}`;

const schema = {
  type: 'OBJECT',
  properties: {
    analysis: {
      type: 'OBJECT',
      properties: { trend: { type: 'STRING' }, focus: { type: 'STRING' }, keyPoints: { type: 'ARRAY', items: { type: 'STRING' } } },
      required: ['trend', 'focus', 'keyPoints'],
    },
    questions: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          question: { type: 'STRING' },
          figure: {
            type: 'OBJECT', nullable: true,
            properties: { image: { type: 'INTEGER' }, box: { type: 'ARRAY', items: { type: 'INTEGER' } } },
            required: ['image', 'box'],
          },
          choices: { type: 'ARRAY', items: { type: 'STRING' } },
          answer: { type: 'INTEGER' },
          explanation: { type: 'STRING' },
          basis: { type: 'STRING' },
        },
        required: ['question', 'choices', 'answer', 'explanation', 'basis'],
        propertyOrdering: ['question', 'figure', 'choices', 'answer', 'explanation', 'basis'],
      },
    },
  },
  required: ['analysis', 'questions'],
  propertyOrdering: ['analysis', 'questions'],
};

// box is [ymin, xmin, ymax, xmax] on a 0-1000 scale (Gemini's detection convention)
function crop(canvas, box) {
  if (!Array.isArray(box) || box.length !== 4) return null;
  const [y0, x0, y1, x1] = box.map((v) => Math.min(1000, Math.max(0, v)) / 1000);
  const pad = 0.01;
  const sx = Math.max(0, x0 - pad) * canvas.width, sy = Math.max(0, y0 - pad) * canvas.height;
  const sw = Math.min(1, x1 + pad) * canvas.width - sx, sh = Math.min(1, y1 + pad) * canvas.height - sy;
  if (sw < 20 || sh < 20) return null;
  const s = Math.min(1, 1200 / sw);
  const out = el('canvas', { width: Math.round(sw * s), height: Math.round(sh * s) });
  out.getContext('2d').drawImage(canvas, sx, sy, sw, sh, 0, 0, out.width, out.height);
  return out.toDataURL('image/jpeg', 0.85);
}

$('#genBtn').onclick = async () => {
  $('#genErr').textContent = '';
  const images = [
    ...photos.past.map((c, i) => ({ c, label: `작년 시험지 ${i + 1}쪽` })),
    ...photos.print.map((c, i) => ({ c, label: `올해 프린트 ${i + 1}쪽` })),
  ];
  if (!photos.print.length) return ($('#genErr').textContent = '올해 프린트 사진을 한 장 이상 올려 주세요.');
  const meta = { subject: $('#subject').value.trim(), grade: $('#grade').value, scope: $('#scope').value.trim(), request: $('#request').value.trim() };
  const parts = [{ text: prompt(meta) }];
  let bytes = 0;
  images.forEach((im, i) => {
    const data = im.c.toDataURL('image/jpeg', 0.85).split(',')[1];
    bytes += data.length;
    parts.push({ text: `[사진 ${i}] ${im.label}` }, { inline_data: { mime_type: 'image/jpeg', data } });
  });
  if (bytes > 18e6) return ($('#genErr').textContent = '사진이 너무 많아요. 몇 장 빼고 다시 해 주세요.');

  $('#genBtn').disabled = true;
  const started = Date.now();
  const timer = setInterval(() => ($('#genStatus').textContent = `AI가 사진 ${images.length}장을 분석하는 중… ${Math.round((Date.now() - started) / 1000)}초 (깊게 생각하는 모델이라 5~10분 걸릴 수 있어요. 화면을 끄지 마세요)`), 1000);
  try {
    // the server adds the Gemini key, model and reasoning level, and retries when Gemini is busy
    const res = await fetch('/api/generate', {
      method: 'POST',
      headers: { 'content-type': 'application/json', ...pwHeader() },
      body: JSON.stringify({ contents: [{ role: 'user', parts }], generationConfig: { responseMimeType: 'application/json', responseSchema: schema } }),
    });
    const raw = await res.text();
    let data;
    try { data = JSON.parse(raw); } catch { throw new Error(`서버 연결이 끊겼어요 (${raw.trim().slice(0, 40) || res.status}). 사진 수를 줄이거나 잠시 후 다시 해 주세요.`); }
    if (!res.ok || data.error) throw new Error(data.error?.message || data.error || `서버 오류 (${res.status})`);
    const cand = data.candidates?.[0];
    const text = (cand?.content?.parts || []).filter((p) => !p.thought).map((p) => p.text || '').join('');
    if (!text) throw new Error(`AI가 답을 주지 않았어요 (${cand?.finishReason || data.promptFeedback?.blockReason || '알 수 없음'})`);
    let out;
    try { out = JSON.parse(text); } catch { throw new Error(`AI 응답이 중간에 끊겼어요 (${cand.finishReason}). 사진 수를 줄여 다시 해 보세요.`); }

    const questions = out.questions
      .filter((q) => q.choices?.length === 5 && q.answer >= 1 && q.answer <= 5)
      .map((q) => ({
        question: q.question,
        choices: q.choices,
        answer: q.answer,
        explanation: q.explanation || '',
        basis: q.basis || '',
        figure: q.figure && images[q.figure.image] ? crop(images[q.figure.image].c, q.figure.box) : null,
      }));
    draft = { title: $('#title').value.trim() || `${meta.subject || '시험'} 예상문제`, ...meta, analysis: out.analysis, questions };
    showDraft();
    $('#genStatus').textContent = questions.length === 25 ? '' : `※ 25문제를 요청했지만 ${questions.length}문제가 만들어졌어요.`;
  } catch (e) {
    $('#genErr').textContent = e.message;
    $('#genStatus').textContent = '';
  } finally {
    clearInterval(timer);
    $('#genBtn').disabled = false;
  }
};

// quiz file saved by the Claude generator artifact (same shape as draft); the server validates it again on save
$('#importFile').onchange = async (e) => {
  const f = e.target.files[0];
  e.target.value = '';
  $('#importErr').textContent = '';
  if (!f) return;
  try {
    const d = JSON.parse(await f.text());
    if (!Array.isArray(d?.questions) || !d.questions.length || typeof d.title !== 'string') throw 0;
    draft = d;
    showDraft();
  } catch {
    $('#importErr').textContent = 'Claude 생성기에서 저장한 파일이 아니에요.';
  }
};

function showDraft() {
  $('#preview').hidden = false;
  $('#analysis').replaceChildren(analysisView(draft.analysis) || '');
  $('#questions').replaceChildren(...draft.questions.map((q, i) => renderMath(el('div', { className: 'card' },
    el('div', { className: 'row' },
      el('b', { className: 'grow', textContent: `${i + 1}번` }),
      q.figure ? el('button', { className: 'danger', textContent: '그림 빼기', onclick: () => { q.figure = null; showDraft(); } }) : null,
      el('button', { className: 'danger', textContent: '문제 빼기', onclick: () => { draft.questions.splice(i, 1); showDraft(); } })),
    q.figure ? el('img', { className: 'q-fig', src: q.figure, alt: '<자료>' }) : null,
    el('div', { className: 'q-text', textContent: q.question }),
    ...q.choices.map((c, j) => el('div', { className: 'choice' + (j + 1 === q.answer ? ' correct' : ''), textContent: `${NUM[j]} ${c}` })),
    el('div', { className: 'explain', textContent: `해설: ${q.explanation}\n근거: ${q.basis}` })))));
  $('#preview').scrollIntoView({ behavior: 'smooth' });
}

$('#saveBtn').onclick = async () => {
  $('#saveBtn').disabled = true;
  $('#saveStatus').textContent = '저장 중…';
  try {
    await api('/api/quizzes', { method: 'POST', headers: { 'content-type': 'application/json', ...pwHeader() }, body: JSON.stringify(draft) });
    $('#saveStatus').textContent = '공개했어요! (목록에 뜨기까지 1분쯤 걸릴 수 있어요)';
    draft = null;
    $('#preview').hidden = true;
    setTimeout(loadQuizzes, 3000);
  } catch (e) {
    $('#saveStatus').textContent = '';
    alert(e.message);
  } finally {
    $('#saveBtn').disabled = false;
  }
};

// ---------- published list ----------
async function loadQuizzes() {
  try {
    const list = await api('/api/quizzes');
    $('#quizList').replaceChildren(...(list.length ? list.map((q) => el('div', { className: 'list-item' },
      el('div', {}, el('div', { textContent: q.title }), el('div', { className: 'muted', textContent: `${q.subject} · ${q.count}문제 · ${q.createdAt.slice(0, 10)}` })),
      el('button', { className: 'danger', textContent: '삭제', onclick: async () => {
        if (!confirm(`"${q.title}"을(를) 삭제할까요? 동생들도 더 이상 못 풀어요.`)) return;
        try { await api('/api/quizzes/' + q.id, { method: 'DELETE', headers: { ...pwHeader() } }); loadQuizzes(); } catch (e) { alert(e.message); }
      } }))) : ['아직 없어요']));
  } catch (e) {
    $('#quizList').textContent = e.message;
  }
}
