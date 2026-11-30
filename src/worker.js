import { validateQuiz } from './validate.js';
import index from '../public/index.html';
import admin from '../public/admin.html';
import css from '../public/style.css';
import common from '../public/common.js';

const PAGES = {
  '/': [index, 'text/html'],
  '/index.html': [index, 'text/html'],
  '/admin': [admin, 'text/html'],
  '/admin.html': [admin, 'text/html'],
  '/style.css': [css, 'text/css'],
  '/common.js': [common, 'text/javascript'],
};

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8' } });

const isAdmin = (req, env) => !!env.ADMIN_PASSWORD && req.headers.get('x-admin-password') === env.ADMIN_PASSWORD;

export default {
  async fetch(req, env) {
    const { pathname } = new URL(req.url);
    const page = PAGES[pathname];
    if (page) return new Response(page[0], { headers: { 'content-type': page[1] + '; charset=utf-8' } });
    if (pathname === '/api/auth') return isAdmin(req, env) ? json({ ok: true }) : json({ error: '비밀번호가 틀렸어요' }, 401);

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
      return json(keys.map((k) => ({ id: k.name.slice(5), ...k.metadata })).sort((a, b) => b.createdAt.localeCompare(a.createdAt)));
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
      return json({ ok: true });
    }
    return json({ error: 'method not allowed' }, 405);
  },
};
