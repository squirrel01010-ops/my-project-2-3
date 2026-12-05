// figs.py가 부르는 스크린샷 도구: node shot.cjs <폴더> <개수>  (폴더/figs.html의 #f0.. SVG를 f0.png.. 로 저장)
const path = require('path');
const { pathToFileURL } = require('url');
let chromium;
try {
  ({ chromium } = require('playwright'));
} catch (e) {
  console.error('Playwright가 필요합니다(README 참고)');
  process.exit(1);
}
(async () => {
  const [dir, n] = [process.argv[2], +process.argv[3]];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 420, height: 800 }, deviceScaleFactor: 2 });
  await p.goto(pathToFileURL(path.resolve(dir, 'figs.html')).href);
  for (let i = 0; i < n; i++) await p.locator('#f' + i).screenshot({ path: path.join(dir, `f${i}.png`) });
  await b.close();
})();
