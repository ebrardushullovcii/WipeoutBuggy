const {chromium}=require('playwright-core'),serve=require('./server'),fs=require('fs'),path=require('path');
const exe=process.env.HOME+'/Library/Caches/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-mac-arm64/chrome-headless-shell';
(async()=>{const s=await serve();const b=await chromium.launch({executablePath:exe,args:['--use-angle=metal','--enable-gpu']});try{const p=await b.newPage();p.on('pageerror',e=>console.log(e.message));await p.goto(`http://127.0.0.1:${s.port}/screens/work/tools/sprites.html`);await p.waitForFunction('window.ready');
const n=await p.evaluate(()=>load('/water-tank/water-tank.glb'));console.log(n.length,n.slice(0,8).join('|'));
for(const st of [3])for(const [v,y,e] of [['wide',0,6]]){await p.evaluate(a=>{show(null);hide(`^HT_S(?!\\d*${a})\\d+_|Blink`)},st);await p.evaluate(a=>shot(1800,900,a[0],a[1],{box:[[-36,0,-10],[36,30,10]],fov:20}),[y,e]);const u=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/png'));fs.writeFileSync(path.resolve(__dirname,`../sprites/tank-${v}-${st}.png`),Buffer.from(u.split(',')[1],'base64'))}
}finally{await b.close();s.close()}})();
