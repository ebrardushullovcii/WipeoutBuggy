const {chromium}=require('playwright-core'),serve=require('./server'),fs=require('fs'),path=require('path');
const exe=process.env.HOME+'/Library/Caches/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-mac-arm64/chrome-headless-shell';
const out=path.resolve(__dirname,'../sprites');fs.mkdirSync(out,{recursive:true});
const cannon=(f,p)=>{const a=new Set(['01','02','RT']);if(f>=2)a.add('F2');if(p>=2)a.add('P2');if(Math.max(f,p)<3){a.add('03');if(f)a.add(p?'FP':'F1');else if(p)a.add('P1')}if(f>=3){a.add('F3');a.add(f==6?'F6':'F35');if(f==4||f==5)a.add('F4');if(f>=5)a.add('F5');if(f==5)a.add('FW');if(p)a.add('PR')}if(p>=3){a.add('P3');a.add(p==6?'P6':'P35');if(p==4||p==5)a.add('P4');if(p>=4)a.add('PH');if(p==5)a.add('P5');if(p<5)a.add('PF');if(f)a.add(p==6?'FR6':'FR')}return[...a]};
const freezer=(b,e)=>{const a=new Set(['Core','Cap','Bill']);if(b>=1){a.add('B1');a.add('Gust')}if(b>=2)a.add('B2');if(b>=3){a.add('B3');a.add('Load')}if(b>=4)a.add('B4');if(b>=5){a.add('B5');a.delete('Gust')}if(b>=6){a.add('B6');['B3','Load','Cap'].forEach(x=>a.delete(x))}if(e>=1)a.add('E1');if(e>=2)a.add('E2');if(e>=3){a.add('E3');a.delete('Bill')}if(e>=4)a.add('E4');if(e>=5)a.add('E5');if(e>=6){a.add('E6');a.delete('E3')}return[...a]};
const which=process.argv[2];
(async()=>{const s=await serve();const b=await chromium.launch({executablePath:exe,args:['--use-angle=metal','--enable-gpu','--ignore-gpu-blocklist']});try{const p=await b.newPage({viewport:{width:900,height:900}});p.on('console',m=>console.log(m.text().slice(0,200)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:${s.port}/screens/work/tools/sprites.html`);await p.waitForFunction('window.ready');
const save=async(n)=>{const u=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/png'));fs.writeFileSync(path.join(out,n+'.png'),Buffer.from(u.split(',')[1],'base64'))};
const S=async(n,...a)=>{await p.evaluate(x=>shot(...x),a);await save(n)};
if(which=='towers'||which=='probe'){for(const [k,u,fn] of [['cannon','water-cannon-upgrades/water-cannon-upgrades.glb',cannon],['freezer','freezer/freezer.glb',freezer]]){const n=await p.evaluate(u=>load('/'+u),u);console.log(k,n.length,n.slice(0,40).join('|'));
 const list=which=='probe'?[[0,0],[6,0],[0,6]]:[[0,0],...[1,2,3,4,5,6].flatMap(i=>[[i,0],[0,i]]),[3,2],[2,3],[6,2],[2,6]];
 const box=k=='cannon'?[[-10.8,0,-9],[10.8,26,9]]:[[-8,0,-7],[8,24,7]];
 for(const [x,y] of list){await p.evaluate(a=>show(a),fn(x,y));await S(`${k}-${x}${y}`,k=='cannon'?760:640,860,k=='cannon'?-32:-28,8,{box,fov:16});await S(`${k}-${x}${y}-top`,k=='cannon'?760:640,860,k=='cannon'?-40:30,30,{box,fov:16})}}}
if(which=='crowd'){for(const [k,u] of [['surfer','surfers/surfer.glb'],['breaker','surfers/tower-breaker.glb']]){console.log(await p.evaluate(u=>load('/'+u),u));for(const y of [0,35,-35,145,180,215,180+70])await S(`${k}-${y}`,360,360,y,14,{sunx:-3})}
 for(const n of ['dart','float','tug']){const l=await p.evaluate(u=>load('/'+u),`rivals/${n}.glb`);console.log(n,l.join('|').slice(0,1500))}}
}finally{await b.close();s.close()}})().catch(e=>{console.error(e);process.exit(1)});
