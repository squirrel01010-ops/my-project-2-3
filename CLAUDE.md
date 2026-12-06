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
2. **관리자 경로**: `/api/generate`, 퀴즈 등록·삭제는 `x-admin-password` 검사를 통과해야 한다. 공개 경로는 학생용 GET(`/api/quizzes`, `/api/stats/<id>`)과 공개 쓰기 `POST /api/results/<id>` 하나뿐이다. 공개 쓰기는 규칙 3의 `validateResult`를 거치고, 본문은 1000자 이하이며, 실제 있는 시험에만 쓰고, 클라이언트가 키 이름을 정하지 못한다(서버가 계산한 `res:<id>:<해시>` 키 하나만, 이미 있으면 쓰지 않는다). 시험당 결과 수에는 상한(100)이 있다.
3. **입력 검증**: 서버에 저장되는 퀴즈는 `src/validate.js`를 거친다(보기 5개, 정답 1~5, 그림은 JPEG data URL만). 검증을 약화하지 않는다. 공개 결과 저장은 `validateResult`를 거친다.
4. **사용자 데이터**: 학생 기록(첫 점수, 오답 노트, 약점 통계, 푼 답)은 브라우저 `localStorage`에만 둔다. 예외는 하나뿐이다: 시험을 처음 끝까지 푼 결과의 익명 집계용 데이터(시험 id, 문제별 맞힘/틀림, 시험 id와 기기 무작위 id로 만든 해시)를 `POST /api/results/<id>`로 서버에 둔다. 기기 무작위 id(`cid`)는 `localStorage`의 `cid` 키에 두고 기록 초기화로 지우지 않으며, 서버로 전송은 되지만 저장·기록하지 않는다. 이름·IP·기기 정보·시각·고른 보기는 저장하지 않는다. 앱 코드 로그(`console.*`)와 오류 응답에 요청 내용을 남기지 않고 Workers Logs(observability)를 켜지 않는다. 응시 1명 미만(0명)이면 응시 수만 응답하고 평균과 문제별 오답 수는 응답하지 않는다(소유자가 3명에서 1명으로 낮췄다. 응시자가 1~2명이면 그 사람의 점수가 그대로 드러날 수 있다. 가짜 결과로 이 기준을 피할 수 있어 개인 보호 장치는 아니다). `localStorage` 쓰기는 try/catch로 감싼다.
5. **XSS**: 문제·해설·사료 텍스트는 `textContent`로만 넣는다. 외부 문자열을 `innerHTML`에 넣지 않는다.
6. **저작권**: 학교 시험지·프린트 원본 사진과 PDF는 저장소에 올리지 않는다. 문제는 새로 쓴 문항만 올린다(원문 통째 복사 금지).
7. **배포**: 배포 뒤 실제 사이트에 새 코드가 반영됐는지 확인한다(`curl`로 새 코드의 문자열 확인). 이 환경에서는 배포가 옛 코드를 올리는 일이 있었다.
8. **지우기**: 공개된 시험을 지우는 일은 소유자가 요청했을 때만 한다. 지우면 학생 폰의 첫 점수와 오답 기록이 깨진다는 점을 알린다.
9. **정답 검사**: 생성된 문제는 정답이 하나뿐인지, 보기에 정답이 문제 안에서 새지 않는지 확인한다. 정답 번호는 세트마다 1~5가 고르게 나뉘게 한다.
