// Anonymous result counts per quiz. Pure functions that take the KV namespace, so node tests can pass a fake.
// Stored per result: key res:<quizId>:<hash>, empty value, metadata {r:'1011…'} (1 = right, 0 = wrong). Nothing else.
export const MAX_RESULTS = 100;
export const MIN_SHOWN = 1; // 소유자가 3명에서 1명으로 낮춤(CLAUDE.md 규칙 4)

export async function resKey(id, cid) {
  const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(id + ':' + cid));
  const hex = [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, '0')).join('');
  return `res:${id}:${hex.slice(0, 32)}`;
}

// Returns {status}: 201 stored, 200 already had this device's first result, 429 quiz is full.
export async function submitResult(kv, id, n, body) {
  const key = await resKey(id, body.cid);
  if (await kv.get(key) !== null) return { status: 200 };
  const { keys } = await kv.list({ prefix: `res:${id}:`, limit: MAX_RESULTS + 1 });
  if (keys.length >= MAX_RESULTS) return { status: 429 };
  let r = '';
  for (let i = 0; i < n; i++) r += body.ok[i] ? '1' : '0';
  await kv.put(key, '', { metadata: { r } });
  return { status: 201 };
}

export async function getStats(kv, id, quizExists) {
  if (!quizExists) return { n: 0 };
  // shortcut: 시험당 결과 100개 상한이라 list 한 번(1000)으로 충분함
  const { keys } = await kv.list({ prefix: `res:${id}:`, limit: 1000 });
  const n = keys.length;
  if (n < MIN_SHOWN) return { n };
  const total = keys.find((k) => k.metadata?.r)?.metadata.r.length ?? 0;
  const wrong = Array(total).fill(0);
  let right = 0;
  for (const k of keys) for (let i = 0; i < total; i++) if (k.metadata?.r?.[i] === '1') right++; else wrong[i]++;
  const avg = Math.round((right / n) * 10) / 10;
  return { n, total, avg, avg100: Math.round((avg / total) * 100), wrong };
}

export async function deleteResults(kv, id) {
  let cursor;
  do {
    const page = await kv.list({ prefix: `res:${id}:`, cursor });
    await Promise.all(page.keys.map((k) => kv.delete(k.name)));
    cursor = page.list_complete ? undefined : page.cursor;
  } while (cursor);
}
