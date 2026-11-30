export const $ = (s) => document.querySelector(s);
export const NUM = ['①', '②', '③', '④', '⑤'];

// Browser storage can throw (private mode, blocked site data); the app still works without it.
export const store = {
  get(k, d = null) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} },
};

export function el(tag, props = {}, ...children) {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...children.filter((c) => c != null));
  return e;
}

// Renders $...$ LaTeX with KaTeX auto-render (loaded by the page); text stays plain text, never HTML.
export function renderMath(node) {
  window.renderMathInElement?.(node, {
    delimiters: [{ left: '$$', right: '$$', display: true }, { left: '$', right: '$', display: false }],
    throwOnError: false,
  });
  return node;
}

export async function api(path, opts = {}) {
  const res = await fetch(path, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `서버 오류 (${res.status})`);
  return data;
}

export function analysisView(a) {
  if (!a) return null;
  return renderMath(el('details', {},
    el('summary', { textContent: 'AI 출제 분석 보기' }),
    el('p', {}, el('b', { textContent: '작년 출제 경향: ' }), a.trend || ''),
    el('p', {}, el('b', { textContent: '올해 프린트 강조점: ' }), a.focus || ''),
    el('ul', {}, ...(a.keyPoints || []).map((k) => el('li', { textContent: k }))),
  ));
}
