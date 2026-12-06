// Anonymous result stats: validateResult, src/stats.js with a fake KV, and static checks on the repo files.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { validateResult } from '../src/validate.js';
import { resKey, submitResult, getStats, deleteResults, MAX_RESULTS, MIN_SHOWN } from '../src/stats.js';

const read = (p) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');
const noComments = (s) => s.replace(/^\s*(\/\/|\*|\/\*).*$/gm, '');

const CID = '3f2b8c1e-5a4d-4e6f-9b7a-1c2d3e4f5a6b';
const ID = '11111111-1111-4111-8111-111111111111';
const ID2 = '22222222-2222-4222-8222-222222222222';
const cidN = (i) => `3f2b8c1e-5a4d-4e6f-9b7a-${String(i).padStart(12, '0')}`;
const okOf = (s) => [...s].map((c) => c === '1');

// Fake KV with the same method shapes src/stats.js uses. pageSize is the cap per list call (real KV: 1000).
function fakeKV(pageSize = 1000) {
  const m = new Map();
  return {
    m,
    async get(k) { return m.has(k) ? m.get(k).value : null; },
    async put(k, value, opts = {}) { m.set(k, { value, metadata: opts.metadata }); },
    async delete(k) { m.delete(k); },
    async list({ prefix = '', limit = 1000, cursor } = {}) {
      const all = [...m.keys()].filter((k) => k.startsWith(prefix)).sort();
      const rest = cursor ? all.filter((k) => k > cursor) : all; // key-based cursor like real KV, so deleting between pages is safe
      const page = rest.slice(0, Math.min(limit, pageSize));
      const keys = page.map((name) => ({ name, metadata: m.get(name).metadata }));
      return page.length >= rest.length ? { keys, list_complete: true } : { keys, list_complete: false, cursor: page.at(-1) };
    },
  };
}
const resKeys = (kv, id) => [...kv.m.keys()].filter((k) => k.startsWith(`res:${id}:`));

// ---- 1. validateResult
test('validateResult accepts a good body', () => {
  assert.equal(validateResult({ cid: CID, ok: [true, false, true] }, 3), null);
  assert.equal(validateResult({ ok: [false], cid: CID }, 1), null);
});

test('validateResult rejects bad bodies', () => {
  const n = 3, ok = [true, false, true];
  const bad = {
    null: null, array: [], arrayWithKeys: [CID], string: 'x', number: 1, bool: true, undefined: undefined,
    extraKey: { cid: CID, ok, score: 3 }, oneKey: { cid: CID }, onlyOk: { ok }, empty: {},
    upperCid: { cid: CID.toUpperCase(), ok },
    leadSpace: { cid: ' ' + CID, ok }, trailSpace: { cid: CID + ' ', ok }, trailNewline: { cid: CID + '\n', ok },
    v1: { cid: '3f2b8c1e-5a4d-1e6f-9b7a-1c2d3e4f5a6b', ok },
    badVariant: { cid: '3f2b8c1e-5a4d-4e6f-cb7a-1c2d3e4f5a6b', ok },
    len37: { cid: CID + 'a', ok }, len35: { cid: CID.slice(0, -1), ok },
    cidNumber: { cid: 123, ok }, cidNull: { cid: null, ok }, cidArray: { cid: [CID], ok },
    okObject: { cid: CID, ok: { length: 3, 0: true, 1: true, 2: true } }, okString: { cid: CID, ok: 'tft' }, okNull: { cid: CID, ok: null },
    tooShort: { cid: CID, ok: ok.slice(0, 2) }, tooLong: { cid: CID, ok: [...ok, true] },
    one: { cid: CID, ok: [true, 1, true] }, strTrue: { cid: CID, ok: [true, 'true', true] },
    nul: { cid: CID, ok: [true, null, true] }, undef: { cid: CID, ok: [true, undefined, true] },
    sparse: { cid: CID, ok: new Array(3) },
    sparseHole: { cid: CID, ok: [true, , true] },
  };
  for (const [name, b] of Object.entries(bad)) assert.ok(typeof validateResult(b, n) === 'string', `should reject: ${name}`);
});

test('validateResult rejects __proto__ key from JSON.parse', () => {
  const b = JSON.parse(`{"__proto__":{},"cid":"${CID}","ok":[true,false,true]}`);
  assert.ok(typeof validateResult(b, 3) === 'string');
});

// ---- 2. resKey
test('resKey is stable, per quiz, and never contains the cid', async () => {
  const a = await resKey(ID, CID);
  assert.equal(a, await resKey(ID, CID));
  assert.notEqual(a, await resKey(ID2, CID));
  assert.notEqual(a, await resKey(ID, cidN(1)));
  assert.match(a, new RegExp(`^res:${ID}:[0-9a-f]{32}$`));
  assert.ok(!a.includes(CID));
});

// ---- 3. submitResult
test('submitResult: same device twice keeps the first result', async () => {
  const kv = fakeKV();
  assert.deepEqual(await submitResult(kv, ID, 3, { cid: CID, ok: okOf('101') }), { status: 201 });
  assert.deepEqual(await submitResult(kv, ID, 3, { cid: CID, ok: okOf('010') }), { status: 200 });
  assert.equal(resKeys(kv, ID).length, 1);
  assert.equal(kv.m.get(await resKey(ID, CID)).metadata.r, '101');
});

test('submitResult: same cid on another quiz is a second key; other cids are stored', async () => {
  const kv = fakeKV();
  await submitResult(kv, ID, 2, { cid: CID, ok: okOf('11') });
  await submitResult(kv, ID2, 2, { cid: CID, ok: okOf('11') });
  assert.equal(resKeys(kv, ID).length, 1);
  assert.equal(resKeys(kv, ID2).length, 1);
  await submitResult(kv, ID, 2, { cid: cidN(1), ok: okOf('00') });
  assert.equal(resKeys(kv, ID).length, 2);
});

test('submitResult stores an empty value and only {r} metadata of 1/0', async () => {
  const kv = fakeKV();
  await submitResult(kv, ID, 4, { cid: CID, ok: okOf('1001') });
  const [rec] = [...kv.m.values()];
  assert.equal(rec.value, '');
  assert.deepEqual(Object.keys(rec.metadata), ['r']);
  assert.equal(rec.metadata.r, '1001');
  assert.match(rec.metadata.r, /^[01]+$/);
  assert.ok(![...kv.m.keys()].join().includes(CID));
});

test('submitResult: 101st is 429, count stays at 100, repeat of an existing device is still 200', async () => {
  assert.equal(MAX_RESULTS, 100);
  const kv = fakeKV();
  for (let i = 0; i < 100; i++) assert.equal((await submitResult(kv, ID, 1, { cid: cidN(i), ok: [true] })).status, 201);
  assert.equal((await submitResult(kv, ID, 1, { cid: cidN(100), ok: [true] })).status, 429);
  assert.equal(resKeys(kv, ID).length, 100);
  assert.equal((await submitResult(kv, ID, 1, { cid: cidN(5), ok: [false] })).status, 200);
  // another quiz is not affected by this one being full
  assert.equal((await submitResult(kv, ID2, 1, { cid: cidN(100), ok: [true] })).status, 201);
});

test('submitResult counts only keys with the exact "res:<id>:" prefix', async () => {
  const kv = fakeKV();
  // a longer id that starts with the same text must not count (colon boundary), nor must quiz: keys
  const longer = ID + 'ff';
  for (let i = 0; i < 100; i++) await kv.put(`res:${longer}:${i}`, '', { metadata: { r: '1' } });
  await kv.put(`quiz:${ID}`, '{}');
  assert.equal((await submitResult(kv, ID, 1, { cid: CID, ok: [true] })).status, 201);
});

// ---- 4. getStats
test('getStats: no quiz or no results gives {n:0}', async () => {
  const kv = fakeKV();
  assert.deepEqual(await getStats(kv, ID, true), { n: 0 });
  await submitResult(kv, ID, 1, { cid: CID, ok: [true] });
  assert.deepEqual(await getStats(kv, ID, false), { n: 0 });
});

test('getStats: below MIN_SHOWN only n is returned', async () => {
  assert.equal(MIN_SHOWN, 1);
  const kv = fakeKV();
  const s = await getStats(kv, ID, true);
  assert.deepEqual(s, { n: 0 });
  assert.deepEqual(Object.keys(s), ['n']);
});

test('getStats: one result is already shown (MIN_SHOWN = 1)', async () => {
  const kv = fakeKV();
  await submitResult(kv, ID, 2, { cid: cidN(1), ok: okOf('10') });
  assert.deepEqual(await getStats(kv, ID, true), { n: 1, total: 2, avg: 1, avg100: 50, wrong: [0, 1] });
});

test('getStats: 3 results match the hand calculation', async () => {
  const kv = fakeKV();
  for (const [i, r] of ['11', '10', '00'].entries()) await submitResult(kv, ID, 2, { cid: cidN(i), ok: okOf(r) });
  // right answers: 2+1+0 = 3 over 3 people = 1.0 of 2 -> 50; wrong: q1 1, q2 2
  assert.deepEqual(await getStats(kv, ID, true), { n: 3, total: 2, avg: 1, avg100: 50, wrong: [1, 2] });
});

test('getStats: average is rounded to one decimal', async () => {
  const kv = fakeKV();
  // 3 questions; rights 3+3+2 = 8 / 3 = 2.666.. -> 2.7 ; 2.7/3 = 0.9 -> 90
  for (const [i, r] of ['111', '111', '110'].entries()) await submitResult(kv, ID, 3, { cid: cidN(i), ok: okOf(r) });
  assert.deepEqual(await getStats(kv, ID, true), { n: 3, total: 3, avg: 2.7, avg100: 90, wrong: [0, 0, 1] });
  // rights 1+0+0 = 1/3 = 0.333.. -> 0.3 ; 0.3/3 -> 10
  const kv2 = fakeKV();
  for (const [i, r] of ['100', '000', '000'].entries()) await submitResult(kv2, ID, 3, { cid: cidN(i), ok: okOf(r) });
  assert.deepEqual(await getStats(kv2, ID, true), { n: 3, total: 3, avg: 0.3, avg100: 10, wrong: [2, 3, 3] });
});

test('getStats ignores other quizzes', async () => {
  const kv = fakeKV();
  for (let i = 0; i < 3; i++) await submitResult(kv, ID, 2, { cid: cidN(i), ok: okOf('11') });
  for (let i = 0; i < 4; i++) await submitResult(kv, ID2, 3, { cid: cidN(i), ok: okOf('000') });
  assert.deepEqual(await getStats(kv, ID, true), { n: 3, total: 2, avg: 2, avg100: 100, wrong: [0, 0] });
  assert.equal((await getStats(kv, ID2, true)).n, 4);
});

// ---- 5. deleteResults
test('deleteResults removes only this quiz results, across list pages', async () => {
  const kv = fakeKV(50); // 130 keys -> 3 pages
  for (let i = 0; i < 130; i++) await kv.put(`res:${ID}:${i}`, '', { metadata: { r: '1' } });
  for (let i = 0; i < 5; i++) await kv.put(`res:${ID2}:${i}`, '', { metadata: { r: '1' } });
  await kv.put(`quiz:${ID}`, '{}');
  await kv.put(`quiz:${ID2}`, '{}');
  await deleteResults(kv, ID);
  assert.equal(resKeys(kv, ID).length, 0);
  assert.equal(resKeys(kv, ID2).length, 5);
  assert.ok(kv.m.has(`quiz:${ID}`) && kv.m.has(`quiz:${ID2}`));
});

// ---- 6. static checks
test('no console.* in src/ or public/ and no observability in wrangler.toml', () => {
  for (const f of ['src/worker.js', 'src/stats.js', 'src/validate.js', 'public/index.html', 'public/common.js', 'public/admin.js']) {
    assert.ok(!/\bconsole\s*\./.test(noComments(read(f))), f);
  }
  assert.ok(!/observability/.test(read('wrangler.toml')));
});

test('resetAll does not touch cid; no localStorage.clear()', () => {
  const html = read('public/index.html');
  const start = html.indexOf('function resetAll(');
  assert.ok(start >= 0);
  const body = html.slice(start, html.indexOf('\n}\n', start));
  assert.ok(!/cid/.test(body));
  assert.ok(!/localStorage\s*\.\s*clear\s*\(/.test(noComments(html)));
  const removed = [...body.matchAll(/startsWith\('([^']*)'\)|k === '([^']*)'/g)].map((m) => m[1] ?? m[2]).sort();
  assert.deepEqual(removed, ['ans:', 'first:', 'stats2', 'wrong']);
});

test('worker routes results and stats before the quizzes matcher; no CORS headers', () => {
  const w = read('src/worker.js');
  const q = w.indexOf("pathname.match(/^\\/api\\/quizzes");
  const r = w.indexOf('\\/api\\/results\\/');
  const s = w.indexOf('\\/api\\/stats\\/');
  assert.ok(q > 0 && r > 0 && s > 0);
  assert.ok(r < q && s < q);
  assert.ok(!/Access-Control-Allow/i.test(w));
  for (const f of ['src/stats.js', 'public/index.html', 'public/common.js', 'public/admin.js']) assert.ok(!/Access-Control-Allow/i.test(read(f)), f);
});

test('public/ never uses innerHTML', () => {
  for (const f of ['index.html', 'common.js', 'admin.js']) assert.ok(!/innerHTML|insertAdjacentHTML|outerHTML/.test(read(`public/${f}`)), f);
});
