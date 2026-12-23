const {chromium}=require('playwright-core'),serve=require('./server'),fs=require('fs'),path=require('path');
const exe=process.env.HOME+'/Library/Caches/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-mac-arm64/chrome-headless-shell';
(async()=>{const s=await serve();const b=await chromium.launch({executablePath:exe,args:['--use-angle=metal','--enable-gpu']});try{const p=await b.newPage();p.on('pageerror',e=>console.log(e.message));await p.goto(`http://127.0.0.1:${s.port}/screens/work/tools/sprites.html`);await p.waitForFunction('window.ready');
const n=await p.evaluate(()=>load('/weapons-and-items/items.glb'));console.log(n.join('|'));
const J=JSON.parse(process.argv[2]||'[]');for(const [o,re,y,e,w,h] of J){await p.evaluate(re=>{show(null);hide(`^(?!${re})`)},re);await p.evaluate(a=>shot(...a),[w,h,y,e,{fov:22}]);const u=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/png'));fs.writeFileSync(path.resolve(__dirname,`../sprites/${o}.png`),Buffer.from(u.split(',')[1],'base64'))}
}finally{await b.close();s.close()}})();
