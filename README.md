# 시험 대비 예상문제 앱

https://exam-prep.ststst.workers.dev — 학생은 바로 문제 풀기, 맨 아래 "관리자"(또는 `/#admin`)로 관리자 화면.

문제 생성 방법은 두 가지:
- Claude 생성기(`artifact/generator.html`, https://claude.ai/artifact/Q5voQ8HJehtVFxBGXtkPRW): Opus 5.5 / Sonnet 5.5가 관리자의 Claude 사용량으로 문제를 만들고 JSON으로 저장 → 사이트 관리자 화면 "파일 불러오기"로 올린다.
- 사이트 관리자 화면에서 바로: 아래 Gemini 방식.

관리자가 작년 시험지와 올해 프린트 사진을 올리면 Gemini(`gemini-4-hydrogen`, 추론 high)가 분석해서 객관식 25문제를 만든다(그림은 사진에서 잘라 문제에 붙임). 확인 후 공개하면 학생 화면에서 풀고 바로 채점된다.

- 모델/추론 등급: `wrangler.toml`의 `[vars]`
- 비밀번호·Gemini 키(쉼표로 여러 개, 바쁘면 돌아가며 재시도): `npx wrangler secret put ADMIN_PASSWORD` / `GEMINI_KEYS`
- 로컬 실행: `.dev.vars`에 같은 값 넣고 `npm run dev`
- 배포: `npm run deploy`, 테스트: `npm test`
