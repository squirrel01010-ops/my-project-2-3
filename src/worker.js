import { validateQuiz, validateResult } from './validate.js';
import { submitResult, getStats, deleteResults } from './stats.js';
import index from '../public/index.html';
import admin from '../public/admin.js';
import css from '../public/style.css';
import common from '../public/common.js';

const PAGES = {
  '/': [index, 'text/html'],
  '/index.html': [index, 'text/html'],
  '/admin.js': [admin, 'text/javascript'],
  '/style.css': [css, 'text/css'],
  '/common.js': [common, 'text/javascript'],
};

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8' } });

const GEMINI = 'https://generativelanguage.googleapis.com/v1beta';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Tries each key in turn; Gemini often answers 429/503 under load, so wait and go round again.
async function callGemini(env, body) {
  const keys = env.GEMINI_KEYS.split(',').map((k) => k.trim()).filter(Boolean);
  let last = '';
  for (let attempt = 0; attempt < 30; attempt++) {
    try {
      const res = await fetch(`${GEMINI}/models/${env.GEMINI_MODEL}:generateContent`, {
        method: 'POST',
        headers: { 'content-type': 'application/json', 'x-goog-api-key': keys[attempt % keys.length] },
        body,
      });
      const data = await res.json();
      if (res.ok) return data;
      last = data.error?.message || `Gemini 오류 (${res.status})`;
      if (![429, 500, 503].includes(res.status)) break;
    } catch (e) {
      last = e.message;
    }
    await sleep(attempt % keys.length === keys.length - 1 ? 30000 : 1500);
  }
  return { error: { message: 'Gemini가 지금 너무 바빠요. 잠시 후 다시 해 주세요. (' + last + ')' } };
}

// Public stats cache per quiz id for 60s (caches.default does not work on *.workers.dev); one per isolate is fine here.
const statsCache = new Map();
const STATS_TTL = 60_000;
const MAX_BODY = 1000;

// Quiz existence and question count come from KV metadata only; the quiz JSON (up to 20MB) is never parsed.
async function quizCount(env, id) {
  const { value, metadata } = await env.QUIZZES.getWithMetadata('quiz:' + id, { type: 'stream' });
  await value?.cancel();
  return value ? Number(metadata?.count) || 0 : null;
}

const isAdmin = (req, env) => !!env.ADMIN_PASSWORD && req.headers.get('x-admin-password') === env.ADMIN_PASSWORD;

export default {
  async fetch(req, env, ctx) {
    const { pathname } = new URL(req.url);
    if (pathname === '/admin') return Response.redirect(new URL('/#admin', req.url), 302);
    const page = PAGES[pathname];
    if (page) return new Response(page[0], { headers: { 'content-type': page[1] + '; charset=utf-8' } });
    if (pathname === '/api/auth') return isAdmin(req, env) ? json({ ok: true }) : json({ error: '비밀번호가 틀렸어요' }, 401);

    if (pathname === '/api/generate' && req.method === 'POST') {
      if (!isAdmin(req, env)) return json({ error: '관리자 비밀번호가 필요해요' }, 401);
      const body = await req.json();
      body.generationConfig = { ...body.generationConfig, thinkingConfig: { thinkingLevel: env.THINKING_LEVEL } };
      // Deep thinking can take minutes; stream a space every 15s so no proxy drops the idle connection.
      // Leading spaces are valid JSON whitespace, so the page just JSON.parses the whole text.
      const { readable, writable } = new TransformStream();
      const w = writable.getWriter();
      const enc = new TextEncoder();
      const ping = setInterval(() => w.write(enc.encode(' ')).catch(() => {}), 15000);
      ctx.waitUntil(callGemini(env, JSON.stringify(body)).then(async (result) => {
        clearInterval(ping);
        await w.write(enc.encode(JSON.stringify(result)));
        await w.close();
      }).catch(() => {}));
      // event-stream so Cloudflare neither compresses nor buffers the keepalive spaces (otherwise it times out with 524 after 100s)
      return new Response(readable, { headers: { 'content-type': 'text/event-stream; charset=utf-8', 'cache-control': 'no-cache, no-transform' } });
    }

    const rm = pathname.match(/^\/api\/results\/([0-9a-f-]{36})$/);
    if (rm) {
      if (req.method !== 'POST') return json({ error: 'method not allowed' }, 405);
      const id = rm[1];
      const tooBig = () => json({ error: '데이터가 너무 커요' }, 413);
      if (Number(req.headers.get('content-length')) > MAX_BODY) return tooBig();
      const text = await req.text();
      if (text.length > MAX_BODY) return tooBig();
      let body;
      try { body = JSON.parse(text); } catch { return json({ error: '잘못된 데이터예요' }, 400); }
      const n = await quizCount(env, id);
      if (n === null) return json({ error: '없는 시험이에요' }, 404);
      const err = validateResult(body, n);
      if (err) return json({ error: err }, 400);
      const { status } = await submitResult(env.QUIZZES, id, n, body);
      if (status === 201) statsCache.delete(id);
      if (status === 429) return json({ error: '이 시험은 더 이상 결과를 받지 않아요' }, 429);
      return json({ ok: true }, status);
    }
    const sm = pathname.match(/^\/api\/stats\/([0-9a-f-]{36})$/);
    if (sm) {
      if (req.method !== 'GET') return json({ error: 'method not allowed' }, 405);
      const id = sm[1];
      const hit = statsCache.get(id);
      if (hit && Date.now() - hit.at < STATS_TTL) return json(hit.body);
      const exists = (await quizCount(env, id)) !== null;
      const body = await getStats(env.QUIZZES, id, exists);
      if (exists) statsCache.set(id, { at: Date.now(), body }); // only real quiz ids, so the Map cannot be filled with junk
      return json(body);
    }

    const m = pathname.match(/^\/api\/quizzes(?:\/([0-9a-f-]{36}))?$/);
    if (!m) return json({ error: 'not found' }, 404);
    const id = m[1];

    if (req.method === 'GET') {
      if (id) {
        const quiz = await env.QUIZZES.get('quiz:' + id);
        return quiz ? new Response(quiz, { headers: { 'content-type': 'application/json; charset=utf-8' } }) : json({ error: '없는 시험이에요' }, 404);
      }
      // shortcut: KV list is eventually consistent (a new quiz can take up to ~60s to appear) and returns at most 1000; fine for one family
      const { keys } = await env.QUIZZES.list({ prefix: 'quiz:' });
      return json(keys.map((k) => ({ id: k.name.slice(5), ...k.metadata })).sort((a, b) => a.title.localeCompare(b.title, 'ko', { numeric: true }) || b.createdAt.localeCompare(a.createdAt))); // 제목의 회차 번호순(1회→10회), 같으면 최신순
    }

    if (!isAdmin(req, env)) return json({ error: '관리자 비밀번호가 필요해요' }, 401);

    if (req.method === 'POST' && !id) {
      let quiz;
      try { quiz = await req.json(); } catch { return json({ error: '잘못된 데이터예요' }, 400); }
      const err = validateQuiz(quiz);
      if (err) return json({ error: err }, 400);
      const newId = crypto.randomUUID();
      const createdAt = new Date().toISOString();
      const { title, subject = '', grade = '', scope = '', analysis = null, questions } = quiz;
      await env.QUIZZES.put('quiz:' + newId, JSON.stringify({ id: newId, createdAt, title, subject, grade, scope, analysis, questions }), {
        metadata: { title, subject, count: questions.length, createdAt },
      });
      return json({ id: newId }, 201);
    }
    if (req.method === 'DELETE' && id) {
      await env.QUIZZES.delete('quiz:' + id);
      statsCache.delete(id);
      ctx.waitUntil(deleteResults(env.QUIZZES, id));
      return json({ ok: true });
    }
    return json({ error: 'method not allowed' }, 405);
  },
};
