// Checks a quiz posted by the admin page before it is stored. Returns an error message or null.
const str = (v, max) => typeof v === 'string' && v.length <= max;

export function validateQuiz(q) {
  if (!q || typeof q !== 'object') return '데이터 형식이 잘못됐어요';
  if (!str(q.title, 100) || !q.title.trim()) return '제목이 필요해요 (100자 이하)';
  if (!str(q.subject ?? '', 30) || !str(q.grade ?? '', 30) || !str(q.scope ?? '', 500)) return '과목·학년·범위가 너무 길어요';
  if (q.analysis != null && (typeof q.analysis !== 'object' || JSON.stringify(q.analysis).length > 30000)) return '분석 내용이 잘못됐어요';
  if (!Array.isArray(q.questions) || q.questions.length < 1 || q.questions.length > 50) return '문제는 1~50개여야 해요';
  for (const [i, x] of q.questions.entries()) {
    const n = `${i + 1}번 문제`;
    if (!str(x?.question, 8000) || !x.question.trim()) return `${n}: 문제 내용이 없어요`;
    if (!Array.isArray(x.choices) || x.choices.length !== 5 || !x.choices.every((c) => str(c, 1000))) return `${n}: 보기는 5개여야 해요`;
    if (!Number.isInteger(x.answer) || x.answer < 1 || x.answer > 5) return `${n}: 정답은 1~5번이어야 해요`;
    if (!str(x.explanation ?? '', 5000) || !str(x.basis ?? '', 1000)) return `${n}: 해설이 너무 길어요`;
    // only JPEG data URLs, so the student page never loads anything from elsewhere
    if (x.figure != null && !(str(x.figure, 3_000_000) && x.figure.startsWith('data:image/jpeg;base64,'))) return `${n}: 그림 형식이 잘못됐어요`;
  }
  if (JSON.stringify(q).length > 20_000_000) return '그림이 너무 많아서 저장할 수 없어요';
  return null;
}

// Checks an anonymous result posted by a student: {cid, ok:[bool × n]}. Returns an error message or null.
const CID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;

export function validateResult(body, n) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) return '데이터 형식이 잘못됐어요';
  if (Object.keys(body).sort().join() !== 'cid,ok') return '데이터 형식이 잘못됐어요';
  if (typeof body.cid !== 'string' || !CID.test(body.cid)) return '기기 번호가 잘못됐어요';
  if (!Array.isArray(body.ok) || body.ok.length !== n) return '결과 개수가 시험 문제 수와 달라요';
  // index loop on purpose: every/forEach skip the holes of a sparse array
  for (let i = 0; i < n; i++) if (typeof body.ok[i] !== 'boolean') return '결과 값이 잘못됐어요';
  return null;
}
