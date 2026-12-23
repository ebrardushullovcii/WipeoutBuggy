const {chromium}=require('playwright-core'),serve=require('./server');
const exe=require('./exe');
// node snap.js W H out url [out url ...]
(async()=>{const[,,W,H,...r]=process.argv;const s=await serve(),b=await chromium.launch({executablePath:exe});const jobs=[];for(let i=0;i<r.length;i+=2)jobs.push([r[i],r[i+1]]);
try{const N=+process.env.N||2;await Promise.all([...Array(N)].map(async()=>{while(jobs.length){const[o,u]=jobs.shift();const p=await b.newPage({viewport:{width:+W,height:+H}});p.on('pageerror',e=>console.log('ERR',u,e.message));p.on('console',m=>m.type()=='error'&&console.log('CON',u,m.text()));p.on('requestfailed',q=>console.log('FAIL',q.url()));
await p.goto(`http://127.0.0.1:${s.port}/screens/${u}`,{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(+process.env.WAIT||900);await p.screenshot({path:o});await p.close()}}))}finally{await b.close();s.close()}})().catch(e=>{console.error(e);process.exit(1)});
