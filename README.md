# 시험 대비 예상문제 앱

- 학생용: https://exam-prep.ststst.workers.dev
- 관리자용: https://exam-prep.ststst.workers.dev/admin

관리자가 작년 시험지와 올해 프린트 사진을 올리면 Gemini가 분석해서 객관식 25문제를 만든다(그림은 사진에서 잘라 문제에 붙임). 확인 후 공개하면 학생 페이지에서 풀고 바로 채점된다.

- Gemini 키는 관리자 기기 브라우저에만 저장된다.
- 관리자 비밀번호 변경: `npx wrangler secret put ADMIN_PASSWORD`
- 로컬 실행: `.dev.vars`에 `ADMIN_PASSWORD=...` 넣고 `npm run dev`
- 배포: `npm run deploy`, 테스트: `npm test`
