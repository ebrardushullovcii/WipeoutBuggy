// Plays through the prototypes and reports anything broken.
// node play.js                    everything
// node play.js play               only the play-throughs
// node play.js audit drive build  only the text and layout audit of these pages. Run parts side by side to finish sooner
const {chromium} = require('playwright-core'), path = require('path'), fs = require('fs');
const exe=require('./exe');
const root = require('url').pathToFileURL(path.resolve(__dirname, '../..')).href;
const bad = [], ok = [];
const check = (n, v, extra = '') => (v ? ok : bad).push(n + (v ? '' : ' ' + extra));
(async () => {
  const b = await chromium.launch({executablePath: exe});
  const open = async (u, vp = {width: 1920, height: 1128}) => {
    const p = await b.newPage({viewport: vp});
    p.on('pageerror', e => bad.push(u + ' JS: ' + e.message));
    p.on('requestfailed', r => { if (!/ERR_ABORTED/.test(r.failure().errorText)) bad.push(u + ' missing ' + r.url()); });
    await p.goto(root + '/' + u); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300); return p;
  };
  const ev = (p, s) => p.evaluate(s);
  // a page with a fake gamepad: buttons and sticks are set from the test and survive jumps to other screens
  const padPage = async (u) => {
    const p = await b.newPage({viewport: {width: 1280, height: 768}}); p.on('pageerror', e => bad.push('pad ' + u + ' JS ' + e.message));
    await p.addInitScript(() => { window.__b = Array(16).fill(false); window.__a = [0, 0, 0, 0]; navigator.getGamepads = () => [{connected: true, buttons: window.__b.map(x => ({pressed: x, value: +x})), axes: window.__a}]; });
    await p.goto(root + '/' + u); await p.waitForTimeout(350);
    const ID = {A: 0, B: 1, X: 2, Y: 3, LB: 4, RB: 5, View: 8, Menu: 9, U: 12, D: 13, L: 14, R: 15};
    p.tap = async (...ks) => { for (const k of ks) { const i = ID[k]; await p.evaluate(async i => { const f = () => new Promise(r => requestAnimationFrame(r)); await f(); __b[i] = true; await f(); await f(); __b[i] = false; await f(); await f(); }, i).catch(() => {}); await p.waitForTimeout(40); } };
    p.at = async (re, n) => { await p.waitForURL(re, {timeout: 5000}).then(() => ok.push(n), () => bad.push(n + ' but is at ' + p.url())); await p.waitForTimeout(350); };
    return p;
  };
  const focused = p => p.evaluate(() => cur && (cur.dataset.m || cur.dataset.act || cur.dataset.k || cur.dataset.t || cur.dataset.row || cur.className));
  const jobs = [
    async () => { // the title with mouse and keyboard
      const p = await open('title.html');
      check('title: Play has the duck', await focused(p) === 'play', await focused(p));
      await p.keyboard.press('h'); await p.waitForTimeout(120); check('title: honk', await ev(p, "!!$('.hon')"));
      await p.keyboard.press('Escape'); await p.waitForTimeout(150); check('title: Esc asks first, Stay selected', await ev(p, "state==='quit'") && await focused(p) === 'back');
      await p.keyboard.press('Escape'); await p.waitForTimeout(150); check('title: Esc closes the question', await ev(p, "state==='back'"));
      await p.click('[data-m=credits]'); await p.waitForTimeout(150); check('title: credits show the icon license', await ev(p, "/CC BY 3.0, recolored and outlined/.test(stage.textContent)"));
      await p.click('[data-m=back]'); await p.waitForTimeout(150); check('title: back lands on Credits', await focused(p) === 'credits', await focused(p)); await p.close();
    },
    async () => { // whole round trip with nothing but a gamepad
      const p = await padPage('title.html?waves=5'); await p.tap('A'); await p.at(/prep\.html/, 'pad: title to start'); await p.tap('A'); await p.at(/drive\.html/, 'pad: start to driving');
      check('pad: prompts stay gamepad', await ev(p, "device==='pad'"));
      await p.tap('Menu'); await p.at(/pause\.html.*#round/, 'pad: Menu pauses'); await p.tap('Y'); await p.at(/build\.html/, 'pad: Y goes from the menu to building');
      await p.tap('Menu'); await p.at(/pause\.html.*#build/, 'pad: Menu opens the menu over building'); check('pad: first plank is Keep building', /Keep building/.test(await ev(p, 'cur.textContent')));
      await p.tap('B'); await p.at(/build\.html/, 'pad: B returns to building'); await p.tap('B'); await p.at(/drive\.html/, 'pad: B returns to driving');
      await p.waitForFunction("state==='late'", null, {timeout: 5000}).then(() => ok.push('countdown ends in driving'), () => bad.push('countdown does not end'));
      await p.tap('Menu'); await p.at(/pause/, 'pad: pause again'); await p.tap('D', 'D', 'D', 'D', 'A'); check('pad: leave asks first', await ev(p, "state==='leave'"), await ev(p, 'state'));
      await p.tap('R', 'A'); await p.at(/title/, 'pad: leave goes to the title'); await p.close();
    },
    async () => { // settings with nothing but a gamepad
      const p = await padPage('settings.html?from=title#comfort'); const S = k => ev(p, `SET.${k}`);
      await p.tap('L', 'L'); check('settings pad: left lowers a slider', await S('shake') === 40, String(await S('shake')));
      await ev(p, '__b[15]=true'); await p.waitForFunction('SET.shake>=100', null, {timeout: 8000}).catch(() => {}); await p.waitForTimeout(400); await ev(p, '__b[15]=false'); check('settings pad: holding keeps going and stops at the end', await S('shake') === 100, String(await S('shake')));
      await p.tap('D', 'A'); check('settings pad: A flips a switch', await S('level') === 1); await p.tap('U', 'U'); check('settings pad: up reaches the tabs', await ev(p, "!!cur.dataset.tab"), await focused(p));
      await p.tap('RB', 'RB'); check('settings pad: RB changes tab', await ev(p, "state==='buttons'")); await p.tap('R', 'A'); check('settings pad: asks for a button', await ev(p, "state==='listen'"), await ev(p, 'state'));
      await p.tap('B'); await p.waitForTimeout(100); check('settings pad: B is an answer, not Back', await ev(p, "state==='swap'"), await ev(p, 'state')); await p.tap('R', 'A'); await p.waitForTimeout(100);
      check('settings pad: buttons swapped', await ev(p, "SET.keys.boostb[1]==='B'&&SET.keys.drift[1]==='A'"), JSON.stringify(await ev(p, 'SET.keys')));
      await p.tap('A'); await p.waitForTimeout(100); await p.tap('Menu'); await p.waitForTimeout(100); check('settings pad: Menu cannot be taken', await ev(p, "state==='listen'")); await p.waitForFunction("state==='buttons'", null, {timeout: 7000}).then(() => ok.push('settings pad: waiting ends by itself'), () => bad.push('listen never ends'));
      await p.tap('RB'); await p.waitForTimeout(80); await p.tap('D', 'R'); await p.waitForTimeout(100); check('settings pad: resolution asks', await ev(p, "state==='keep'&&SET.res===2"), await ev(p, 'state+SET.res')); await p.tap('B'); await p.waitForTimeout(100); check('settings pad: No brings the old one back', await S('res') === 1);
      await p.tap('X'); await p.waitForTimeout(80); check('settings pad: X asks before a reset', await ev(p, "state==='reset'")); await p.tap('B'); await p.tap('B'); await p.at(/title\.html/, 'settings pad: B goes back to the title'); await p.close();
    },
    async () => { // settings with mouse and keyboard, and what they do elsewhere
      const p = await open('settings.html?from=round#comfort'); const b1 = await p.locator('[data-row=fx] .sl').boundingBox(); await p.mouse.click(b1.x + 3, b1.y + 9); await p.waitForTimeout(80); check('settings mouse: click on a slider', await ev(p, 'SET.fx===30'), String(await ev(p, 'SET.fx')));
      await p.mouse.move(b1.x + 5, b1.y + 9); await p.mouse.down(); await p.mouse.move(b1.x + b1.width, b1.y + 9, {steps: 5}); await p.mouse.up(); check('settings mouse: drag a slider', await ev(p, 'SET.fx===100'), String(await ev(p, 'SET.fx')));
      await p.click('[data-row=danger] [data-d="1"]'); check('settings mouse: arrow steps once', await ev(p, 'SET.danger===1'), String(await ev(p, 'SET.danger'))); await p.click('[data-row=calm] [data-d="1"]'); await p.click('[data-row=count] [data-d="-1"]'); await ev(p, 'SET.hud=120;save()');
      await ev(p, "go('buttons')"); await p.waitForTimeout(80); await p.keyboard.press('Enter'); await p.waitForTimeout(80); await p.keyboard.press('q'); await p.waitForTimeout(80); check('settings keys: new key, Q does not switch tabs', await ev(p, "SET.keys.boostb[0]==='Q'&&state==='buttons'"));
      await Promise.all([p.waitForURL(/pause.*#round/), p.keyboard.press('Escape')]); await p.waitForTimeout(250); await Promise.all([p.waitForURL(/drive/), p.keyboard.press('Escape')]); await p.waitForTimeout(500);
      check('settings: no countdown when it is off', await ev(p, "!$('.rc')&&state==='late'"), await ev(p, 'state')); check('settings: danger color reaches the arrows', await ev(p, "stage.innerHTML.includes('#FF4FA8')")); check('settings: calm mode is on', await ev(p, "document.body.classList.contains('calm')"));
      const hits = [];
      for (const [w, h] of [[1280, 768], [1920, 1128], [2560, 1488]]) for (const pg of ['drive.html#late', 'drive.html?waves=5#normal', 'race.html#race']) { // the biggest HUD must never touch itself
        await p.setViewportSize({width: w, height: h}); await p.goto(root + '/' + pg); await p.waitForTimeout(250);
        const r = await ev(p, `(()=>{const q=$$('.wave,.pos,.tank,.trk,.mini,.pts,.me,.slots,.item,.hudbl .prompt',stage).map(e=>[e.className,e.getBoundingClientRect()]),o=[];for(let i=0;i<q.length;i++)for(let j=i+1;j<q.length;j++){const[a,b]=[q[i][1],q[j][1]];if(a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom)o.push(q[i][0]+' x '+q[j][0])}return o})()`); r.forEach(x => hits.push(`${pg} ${w}: ${x}`)); }
      check('settings: the biggest HUD never touches itself', !hits.length, hits.join('; ')); await p.close();
    },
    async () => { // pause details
      const p = await open('pause.html#round'); await p.keyboard.press('ArrowRight'); await p.waitForTimeout(150); const a = await ev(p, "$('.dt h3').textContent"); await p.keyboard.press('ArrowRight'); await p.waitForTimeout(150);
      check('pause: tiles explain themselves', a !== await ev(p, "$('.dt h3').textContent"), a); await ev(p, "go('restart')"); await p.waitForTimeout(150); await p.keyboard.press('ArrowUp'); check('pause: duck cannot leave the question', await ev(p, "!!cur.closest('[data-modal]')"));
      await p.keyboard.press('Escape'); await p.waitForTimeout(150); check('pause: No goes back to Start over', await focused(p) === 'restart');
      await Promise.all([p.waitForURL(/drive.*#resume/), p.keyboard.press('Escape')]); ok.push('pause: Esc plays on'); await p.close();
      const q = await open('build.html#up'); await q.keyboard.press('Escape'); await q.waitForTimeout(150); check('build: Esc first closes the board', await ev(q, 'g.sel===null')); await Promise.all([q.waitForURL(/pause.*#build/), q.keyboard.press('Escape')]); ok.push('build: Esc then opens the menu'); await q.close();
      const r = await open('race.html#race'); await Promise.all([r.waitForURL(/pause.*#race/), r.keyboard.press('Escape')]); await r.waitForTimeout(300); check('race: no building in the race menu', await ev(r, "!$('[data-m=build]')")); await Promise.all([r.waitForURL(/race.*#resume/), r.keyboard.press('Enter')]); ok.push('race: menu plays on'); await r.close();
    },
    async () => { // build, buy to tier 6 with the keyboard only
      const p = await open('build.html#map');
      await p.keyboard.press('Enter'); await p.waitForTimeout(150);
      check('square opens tower choice', await ev(p, 'g.pad===3'), String(await ev(p, 'g.pad')));
      await p.keyboard.press('Enter'); await p.waitForTimeout(300);
      check('tower built and paid', await ev(p, 'g.built[3]==="cannon"&&g.xp===275'), JSON.stringify(await ev(p, '[g.built,g.xp]')));
      await ev(p, "go('up')"); await p.waitForTimeout(200);
      check('buy card shows what is lost', await ev(p, "$('.obar.lose b').textContent==='−56'"));
      await p.click('[data-act=buy]'); await p.waitForTimeout(300);
      check('paying empties the tower bar', await ev(p, "g.tw.cannon.own===0&&$('.obar.have b').textContent==='0 / 150'"), await ev(p, "$('.obar.have b')?.textContent"));
      check('bought tier 3', await ev(p, 'g.tw.cannon.a===3&&g.xp===120'), JSON.stringify(await ev(p, '[g.tw.cannon,g.xp]')));
      check('other path closes', await ev(p, "$$('.tape').length===1"));
      await p.click('[data-act=buy]'); await p.waitForTimeout(500);
      check('cannot overspend', await ev(p, 'g.tw.cannon.a===3&&g.xp===120'));
      await ev(p, 'g.xp=20000;draw()');
      for (let i = 0; i < 3; i++) { await p.click('[data-act=buy]'); await p.waitForTimeout(900); }
      check('tier 6 moment', await ev(p, "!!$('.t6')&&g.tw.cannon.a===6"), JSON.stringify(await ev(p, 'g.tw.cannon')));
      await p.keyboard.press('Enter'); await p.waitForTimeout(200);
      check('tier 6 closes', await ev(p, "!$('.t6')"));
      await ev(p, "go('free')"); await p.waitForTimeout(200); await p.click('[data-act=free]',{force:true}); await p.waitForTimeout(200);
      check('free upgrade costs nothing', await ev(p, 'g.xp===340&&g.tw.livewire.a===1&&g.tw.livewire.own===0'));
      await ev(p, "go('broken')"); await p.waitForTimeout(200); await p.click('[data-act=fix]'); await p.waitForTimeout(200);
      check('tower fixed', await ev(p, '!g.tw.freezer.ko&&g.xp===325'));
      await p.keyboard.press('Escape'); await p.waitForTimeout(200); check('Esc closes board', await ev(p, 'g.sel===null'));
      await p.close();
    },
    async () => { // driving
      const p = await open('drive.html#ready');
      await p.keyboard.press('Enter'); await p.waitForTimeout(400); check('Enter starts the wave', await ev(p, "state==='start'"));
      await ev(p, "go('late')"); await p.waitForFunction('d.left<412', null, {timeout: 8000}).catch(() => {}); check('enemy count moves', await ev(p, 'd.left<412'));
      const v = await ev(p, 'd.boost'); await p.keyboard.down('Shift'); await p.waitForTimeout(500); const v2 = await ev(p, 'd.boost'); await p.keyboard.up('Shift'); check('boost drains', v2 < v, v + ' ' + v2);
      await p.keyboard.press('t'); await p.waitForTimeout(120); check('trick shows', await ev(p, "!!$('.call')"));
      await Promise.all([p.waitForURL(/build/), p.keyboard.press('b')]); ok.push('B opens building'); await p.close();
    },
    async () => { // loot
      const p = await open('loot.html#super'); await p.waitForTimeout(700); await p.keyboard.press('1'); await p.waitForFunction("state==='merge'",null,{timeout:5000}).catch(()=>{});
      check('completing pick makes super weapon', await ev(p, "state==='merge'"), await ev(p, 'state'));
      const q = await open('loot.html#first'); await q.waitForTimeout(700); await q.keyboard.press('ArrowRight'); await q.keyboard.press('Enter');
      await q.waitForURL(/drive/, {timeout: 6000}); ok.push('loot returns to driving'); await p.close(); await q.close();
    },
    async () => { // race
      const p = await open('race.html#race'); await p.keyboard.press('e'); await p.waitForTimeout(700); check('item used, place gained', await ev(p, 'd.pos===4&&d.pts===12'), JSON.stringify(await ev(p, '[d.pos,d.pts]')));
      await ev(p, "go('count')"); await p.waitForTimeout(4000); check('countdown leads to race', await ev(p, "state==='race'")); await p.close();
    },
    async () => { // before a round
      const p = await open('prep.html#map'); await p.keyboard.press('Enter'); await p.waitForTimeout(200); check('Enter on map goes on', await ev(p, "scr==='ride'"), await ev(p, 'scr'));
      await p.keyboard.press('ArrowRight'); await p.keyboard.press('Enter'); await p.waitForTimeout(150); check('second driver picked', await ev(p, 'g.dr===1'));
      await p.keyboard.press('ArrowRight'); await p.keyboard.press('Enter'); await p.waitForTimeout(150); check('locked driver stays locked', await ev(p, 'g.dr===1'));
      await p.click('[data-next]'); await p.waitForTimeout(200); await p.click('[data-tw=gusto]'); check('tower removed', await ev(p, 'g.tw.length===3'));
      await p.click('[data-start]'); await p.waitForTimeout(200); check('cannot start with 3', /prep/.test(p.url())); await p.click('[data-tw=gusto]');
      await ev(p, "go('garage')"); await p.click('[data-pt="0"]'); check('part upgraded', await ev(p, 'g.parts[0]===7&&g.pts===60'), JSON.stringify(await ev(p, '[g.parts,g.pts]'))); await p.close();
    },
    async () => { // the 5-wave version, from Start to the end of the round
      const p = await open('prep.html?waves=5#map');
      check('5: no tabs, points or locked maps', await ev(p, "!$('.steps')&&!$('.wal')&&!$('.mp')"));
      await Promise.all([p.waitForURL(/drive\.html\?waves=5#ready/), p.keyboard.press('Enter')]); await p.waitForTimeout(300); ok.push('5: Enter starts and the version stays on');
      check('5: sign counts to 5', await ev(p, "$('.wave small').textContent==='/5'"));
      await p.keyboard.press('l'); await p.waitForTimeout(150); check('5: no loot', /drive/.test(p.url()));
      await Promise.all([p.waitForURL(/build\.html\?waves=5/), p.keyboard.press('b')]); await p.waitForTimeout(300);
      check('5: two tower cards', await ev(p, "$$('.tc').length===2&&$$('.tag').length===2"));
      await ev(p, "go('up')"); await p.waitForTimeout(150); await p.click('[data-act=buy]'); await p.waitForTimeout(200);
      check('5: upgrade empties the bar', await ev(p, 'g.xp===55&&g.tw.cannon.own===0&&g.tw.cannon.a===2'), JSON.stringify(await ev(p, '[g.xp,g.tw.cannon]')));
      await p.close();
      const q = await open('result.html?waves=5#win'); check('5: no race or endless', await ev(q, "!/Redwater|Endless/.test(stage.textContent)")); await q.close();
    },
    async () => { // simulated gamepad
      const p = await b.newPage({viewport: {width: 1920, height: 1128}}); p.on('pageerror', e => bad.push('pad JS ' + e.message));
      await p.addInitScript(() => { window.__b = Array(16).fill(false); navigator.getGamepads = () => [{buttons: window.__b.map(x => ({pressed: x})), axes: [0, 0]}]; });
      await p.goto(root + '/prep.html#map'); await p.waitForTimeout(300);
      const tap = async i => { await p.evaluate(async i => { const f = () => new Promise(r => requestAnimationFrame(r)); await f(); __b[i] = true; await f(); await f(); __b[i] = false; await f(); await f(); }, i); await p.waitForTimeout(70); }; // frames, not milliseconds: right on a slow machine too
      await tap(5); check('pad: RB switches tab', await ev(p, "scr==='ride'"), await ev(p, 'scr'));
      check('pad: prompts switch', await ev(p, "$('.k').textContent==='LB'"), await ev(p, "$('.k').textContent"));
      await p.waitForTimeout(200); await tap(15); await p.waitForTimeout(150); await tap(0); await p.waitForTimeout(150); check('pad: picks driver', await ev(p, 'g.dr===1')); await p.close();
    }];
  const audit = async (pg, states, vp, five) => { // text size, clipped text, things off screen
    const p = await open(`${pg}.html?${five ? 'waves=5&' : ''}shot#${states[0]}`, vp);
    for (const s of states) {
      await ev(p, `go('${s}')`); await p.waitForTimeout(1300);
      const r = await ev(p, `(()=>{const o=[],R=stage.getBoundingClientRect();for(const e of $$('*',stage)){if(!e.offsetParent||e.closest('.world,svg,.conf'))continue;const own=[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim());if(!own)continue;const f=parseFloat(getComputedStyle(e).fontSize)*S,b=e.getBoundingClientRect();const t=e.textContent.trim().slice(0,30);if(f<(innerHeight<800?14.5:19))o.push('small '+f.toFixed(1)+' '+t);if(b.right>R.right+2||b.left<R.left-2||b.bottom>R.bottom+2||b.top<R.top-2)o.push('off screen '+t);if(e.scrollWidth>e.clientWidth+3&&getComputedStyle(e).display!='inline')o.push('overflow '+e.className+' '+e.scrollWidth+'>'+e.clientWidth+' '+t)}return [...new Set(o)]})()`);
      r.forEach(x => bad.push(`${pg}${five ? ' 5 waves' : ''}#${s} ${vp.height}: ${x}`));
    }
    await p.close();
  };
  const mode = process.argv[2], only = process.argv.slice(3), want = k => !only.length || only.includes(k);
  if (mode === 'audit') jobs.length = 0;
  if (mode !== 'play') {
  const A = {settings: ['comfort', 'calm', 'driving', 'buttons', 'listen', 'swap', 'picture', 'keep', 'sound', 'reset'], title: ['back', 'first', 'quit', 'credits'], pause: ['round', 'build', 'restart', 'leave', 'pad', 'race', 'racerestart', 'raceleave'], drive: ['normal', 'ready', 'start', 'late', 'critical', 'boss', 'giant', 'trick', 'weapon', 'repair'], build: ['map', 'place', 'poor', 'up', 'near', 'empty', 'free', 'upoor', 'locked', 'broken'], loot: ['first', 'super', 'effects', 'full'], race: ['race', 'hit', 'swarm', 'last', 'won', 'lost'], prep: ['map', 'locked', 'ride', 'longname', 'car', 'towers', 'three', 'garage', 'broke'], result: ['win', 'endless', 'burst', 'wreck']};
  for (const k in A) if (want(k)) for (const vp of [{width: 1920, height: 1080}, {width: 1280, height: 720}]) jobs.push(() => audit(k, A[k], vp));
  const A5 = {title: ['first'], pause: ['round', 'build', 'restart', 'leave'], prep: ['map'], drive: ['normal', 'ready', 'start', 'late', 'rush', 'critical', 'trick', 'weapon', 'repair'], build: ['map', 'place', 'poor', 'up', 'near', 'empty', 'free', 'upoor', 'broken'], result: ['win', 'burst', 'wreck']};
  for (const k in A5) if (want(k)) for (const vp of [{width: 1920, height: 1080}, {width: 1280, height: 720}]) jobs.push(() => audit(k, A5[k], vp, true));
  }
  try {
    await Promise.all([0, 1, 2].map(async () => { while (jobs.length) { const j = jobs.shift(); try { await j(); } catch (e) { bad.push('CRASH ' + e.message.split('\n')[0]); } } }));
  } finally { await b.close(); }
  console.log('PASSED', ok.length, '\n' + ok.join('\n')); console.log('\nPROBLEMS', bad.length, '\n' + bad.join('\n'));
})();
