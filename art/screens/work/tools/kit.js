// Exports every [data-x] piece of kit.html as a transparent PNG at 2x into screens/unreal
const {chromium} = require('playwright-core'), serve = require('./server'), fs = require('fs'), path = require('path');
const exe=require('./exe');
const out = path.resolve(__dirname, '../../unreal');
fs.mkdirSync(out, {recursive: true});
(async () => {
  const s = await serve(), b = await chromium.launch({executablePath: exe});
  try {
    const p = await b.newPage({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 2});
    p.on('pageerror', e => console.log('ERR', e.message));
    await p.goto(`http://127.0.0.1:${s.port}/screens/kit.html?x`);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(400);
    for (const e of await p.$$('[data-x]')) await e.screenshot({path: path.join(out, await e.getAttribute('data-x') + '.png'), omitBackground: true});
  } finally { await b.close(); s.close(); }
})();
