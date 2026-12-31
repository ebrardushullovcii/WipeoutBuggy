// Drives a trip in the browser build without the robot, asks for prizes and answers cards by key, to find a reward screen that never comes.
// node chest.js <seed> <how many cards> <folder of the packed site>. Not finished: it steers at random, so it meets a chest only by luck.
const { chromium } = require('playwright'), http=require('http'), fs=require('fs');const [,,seed,N,dir]=process.argv,port=8300+ +seed;
const srv=http.createServer((q,r)=>{const f=dir+(q.url.split('?')[0]=='/'?'/index.html':q.url.split('?')[0]);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html':f.endsWith('.js')?'text/javascript':'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(port);
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:640,height:360}});p.on('pageerror',e=>console.log(seed,'ERR',e.stack.slice(0,1500)));p.on('console',m=>{if(m.type()==='error')console.log(seed,'LOG',m.text().slice(0,300))});
await p.goto(`http://127.0.0.1:${port}/?film&seed=${seed}`);await p.waitForFunction(()=>window.film,null,{timeout:90000});
let got=0,shots=0;for(let k=0;k<4000&&got<N;k++){const r=await p.evaluate(()=>{const f=film,w=window;w.cool=w.cool||0;try{for(let i=0;i<10;i++){const s=JSON.parse(f.trip.text());if(s.over)return{over:1,t:s.time};
if(s.deck){w.open=(w.open||0)+1;f.step(1/30,[0,0,0,0]);if(w.open===45){const q=s.cards+' '+s.deck.length+' all:'+!!s.all;return{deck:q,t:s.time}}if(w.open>50&&w.open%10===0)f.trip.key('Enter');if(w.open>400)return{stuckdeck:1,t:s.time};continue}
if(w.open){w.open=0}if(w.tm===s.time){w.same=(w.same||0)+1;if(w.same>90)return{frozen:JSON.stringify(s).slice(0,700),t:s.time}}else w.same=0;w.tm=s.time;
if(--w.cool<0){w.cool=240;f.trip.do(2,0)}
const h=f.trip.head()>>2;f.step(1/30,[1,w.st||0,0,0]);
const c=f.car.position,q=f.car.quaternion;const F=new f.THREE.Vector3(0,0,-1).applyQuaternion(q);w.F=F;let best=null,bd=1e9;const n=w.chests;
f.scene.traverse(o=>{});w.st=Math.sin(s.time*.7)*.6}}catch(e){return{err:e.stack.slice(0,1500)}}return null});
if(r){console.log(seed,JSON.stringify(r));if(r.deck){got++;if(!/LEVEL/i.test(r.deck)&&shots<3)await p.screenshot({path:`ch-${seed}-${shots++}.jpg`,type:'jpeg'})}if(r.err||r.over||r.frozen||r.stuckdeck){await p.screenshot({path:`ch-${seed}-end.jpg`,type:'jpeg'});break}}}
await b.close();srv.close();process.exit()})().catch(e=>{console.log(seed,String(e).slice(0,400));process.exit(1)})
