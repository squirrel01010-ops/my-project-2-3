import { test } from 'node:test';
import assert from 'node:assert/strict';
import { validateQuiz } from '../src/validate.js';

const q = (over = {}) => ({ question: '1+1은?', choices: ['1', '2', '3', '4', '5'], answer: 2, explanation: '', basis: '', ...over });

test('accepts a valid quiz', () => {
  assert.equal(validateQuiz({ title: '중간고사', questions: [q(), q({ figure: 'data:image/jpeg;base64,AAAA' })] }), null);
});

test('rejects bad input', () => {
  assert.ok(validateQuiz(null));
  assert.ok(validateQuiz({ title: ' ', questions: [q()] }));
  assert.ok(validateQuiz({ title: 't', questions: [] }));
  assert.ok(validateQuiz({ title: 't', questions: [q({ choices: ['a', 'b'] })] }));
  assert.ok(validateQuiz({ title: 't', questions: [q({ answer: 0 })] }));
  assert.ok(validateQuiz({ title: 't', questions: [q({ answer: 6 })] }));
  assert.ok(validateQuiz({ title: 't', questions: [q({ figure: 'https://evil.example/x.png' })] }));
  assert.ok(validateQuiz({ title: 't', questions: [q({ figure: 'data:image/svg+xml;base64,AAAA' })] }));
});
