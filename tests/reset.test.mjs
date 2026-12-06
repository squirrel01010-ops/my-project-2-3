// Static checks on the reset buttons in public/index.html (browser behavior is checked by hand with Playwright).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const html = readFileSync(new URL('../public/index.html', import.meta.url), 'utf8');
const fn = (name) => {
  const start = html.indexOf(`function ${name}(`);
  assert.ok(start >= 0, `${name} not found`);
  const end = html.indexOf('\n}\n', start);
  return html.slice(start, end + 2);
};

test('no localStorage.clear() anywhere in public/ (the cid key must survive)', () => {
  for (const f of ['index.html', 'common.js', 'admin.js']) {
    const code = readFileSync(new URL(`../public/${f}`, import.meta.url), 'utf8').replace(/^\s*\/\/.*$/gm, ''); // a warning comment may mention it
    assert.ok(!/localStorage\s*\.\s*clear\s*\(/.test(code), f);
  }
});

test('resetAll removes exactly the prefixes ans:, first: and keys wrong, stats2', () => {
  const body = fn('resetAll');
  assert.ok(!/sessionStorage|\.clear\(/.test(body));
  const prefixes = [...body.matchAll(/startsWith\('([^']*)'\)/g)].map((m) => m[1]).sort();
  const exact = [...body.matchAll(/k === '([^']*)'/g)].map((m) => m[1]).sort();
  assert.deepEqual(prefixes, ['ans:', 'first:']);
  assert.deepEqual(exact, ['stats2', 'wrong']);
  assert.ok(/confirm\(/.test(body) && /try\s*\{/.test(body), 'needs confirm and try/catch');
});

test('resetQuiz touches only this quiz keys and leaves stats2 alone', () => {
  const body = fn('resetQuiz');
  assert.ok(!/stats2/.test(body));
  assert.deepEqual([...body.matchAll(/removeItem\('([^']*)' \+ quiz\.id\)/g)].map((m) => m[1]), ['ans:', 'first:']);
  assert.ok(/startsWith\(quiz\.id \+ ':'\)/.test(body), 'wrong filter must use "<id>:" prefix');
  assert.ok(/confirm\(/.test(body));
});

test('reset-quiz button is hidden for the wrong-notes quiz', () => {
  assert.ok(/quiz\.id === 'wrong' \? null : el\('button'[^\n]*onclick: resetQuiz/.test(html));
});

test('wrong filter keeps other quizzes whose id merely starts the same way', () => {
  // the filter is `!k.startsWith(id + ':')`; the colon stops "ab" from matching "abc:0"
  const keep = (wrong, id) => wrong.filter((k) => !k.startsWith(id + ':'));
  assert.deepEqual(keep(['ab:0', 'abc:1', 'ab:2'], 'ab'), ['abc:1']);
});

test('wrong notes: a question leaves the notes only when answered right inside the 오답 노트 quiz', () => {
  assert.ok(/else if \(quiz\.id === 'wrong'\) notes\.delete\(key\)/.test(html));
  assert.ok(!/notes\.delete\(key\); else/.test(html), 'old rule: any right answer removed the note');
});
