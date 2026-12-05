# 시험 대비 앱 규칙

Cloudflare Worker(`src/worker.js`) + 정적 페이지(`public/`). 학생은 문제를 풀고, 관리자는 사진으로 문제를 만든다. 소유자에게는 한국어로 말한다.

## 명령
- 테스트: `npm test` (`node --test tests/*.test.mjs`)
- 로컬 실행: `npm run dev` (`.dev.vars`에 `ADMIN_PASSWORD`, `GEMINI_KEYS` 필요, git에 올리지 않음)
- 배포: `CLOUDFLARE_API_TOKEN=dummy npx wrangler deploy` (프록시가 토큰을 대신 넣는다)
- 문제 생성(통합사회2): `python3 -I scripts/society_set.py`, `python3 -I scripts/society_mocks.py` → `scripts/out/*.json` (그림 생성에 Playwright(chromium)와 Pillow가 필요함)
- 문제 게시: `curl -X POST $URL/api/quizzes -H 'x-admin-password: …' --data-binary @파일.json` (파이썬 urllib은 Cloudflare가 403으로 막는다)

## 금지 규칙 (감사 기준)
1. **비밀 키**: Gemini 키, 관리자 비밀번호는 코드, README, 커밋, 로그, 응답에 넣지 않는다. 서버 비밀값(`wrangler secret`)과 gitignore된 `.dev.vars`에만 둔다. 클라이언트 코드(`public/`)에 키를 넣지 않는다.
2. **관리자 경로**: `/api/generate`, 퀴즈 등록·삭제는 `x-admin-password` 검사를 통과해야 한다. 학생용 GET만 공개다.
3. **입력 검증**: 서버에 저장되는 퀴즈는 `src/validate.js`를 거친다(보기 5개, 정답 1~5, 그림은 JPEG data URL만). 검증을 약화하지 않는다.
4. **사용자 데이터**: 학생 기록(첫 점수, 오답 노트, 약점 통계)은 브라우저 `localStorage`에만 둔다. 서버로 보내지 않는다. 쓰기는 try/catch로 감싼다.
5. **XSS**: 문제·해설·사료 텍스트는 `textContent`로만 넣는다. 외부 문자열을 `innerHTML`에 넣지 않는다.
6. **저작권**: 학교 시험지·프린트 원본 사진과 PDF는 저장소에 올리지 않는다. 문제는 새로 쓴 문항만 올린다(원문 통째 복사 금지).
7. **배포**: 배포 뒤 실제 사이트에 새 코드가 반영됐는지 확인한다(`curl`로 새 코드의 문자열 확인). 이 환경에서는 배포가 옛 코드를 올리는 일이 있었다.
8. **지우기**: 공개된 시험을 지우는 일은 소유자가 요청했을 때만 한다. 지우면 학생 폰의 첫 점수와 오답 기록이 깨진다는 점을 알린다.
9. **정답 검사**: 생성된 문제는 정답이 하나뿐인지, 보기에 정답이 문제 안에서 새지 않는지 확인한다. 정답 번호는 세트마다 1~5가 고르게 나뉘게 한다.
