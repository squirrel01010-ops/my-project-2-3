// figs.py가 부르는 스크린샷 도구: node shot.cjs <폴더> <개수>  (폴더/figs.html의 #f0.. SVG를 f0.png.. 로 저장)
const { chromium } = require('playwright');
(async () => {
  const [dir, n] = [process.argv[2], +process.argv[3]];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 420, height: 800 }, deviceScaleFactor: 2 });
  await p.goto('file://' + dir + '/figs.html');
  for (let i = 0; i < n; i++) await p.locator('#f' + i).screenshot({ path: `${dir}/f${i}.png` });
  await b.close();
})();
