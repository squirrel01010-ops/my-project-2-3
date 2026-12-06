# 시험 대비 예상문제 앱 (현재 과목: 통합사회2)

https://exam-prep.ststst.workers.dev — 학생은 바로 문제 풀기, 맨 아래 "관리자"(또는 `/#admin`)로 관리자 화면.

관리자가 작년 시험지와 올해 프린트 사진을 올리면 Gemini(`gemini-4-hydrogen`, 추론 high)가 분석해서 객관식 25문제를 만든다(그림은 사진에서 잘라 문제에 붙임). 확인 후 공개하면 학생 화면에서 풀고 바로 채점된다.

- 모델/추론 등급: `wrangler.toml`의 `[vars]`
- 비밀번호·Gemini 키(쉼표로 여러 개, 바쁘면 돌아가며 재시도): `npx wrangler secret put ADMIN_PASSWORD` / `GEMINI_KEYS`
- 로컬 실행: `.dev.vars`에 같은 값 넣고 `npm run dev`
- 배포: `npm run deploy`, 테스트: `npm test`

- 통합사회2 문제: `python3 scripts/society_set.py`(작년 기출 반영 25문제), `python3 scripts/society_mocks.py`(실전 모의고사 10세트) → `scripts/out/*.json`을 `/api/quizzes`에 POST (그림 생성에 Playwright(chromium)와 Pillow가 필요함)

- 응시 통계: 처음 끝까지 푼 결과를 익명으로 서버에 모아(시험당 최대 100명) 전체 평균과 문제별 오답률을 보여 준다. 응시 3명 미만이면 숨기고, 시험을 지우면 통계도 지워진다.
