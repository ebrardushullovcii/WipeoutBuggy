const http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'../../..');
const T={'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.svg':'image/svg+xml','.ttf':'font/ttf','.glb':'model/gltf-binary','.json':'application/json'};
module.exports=(port=0)=>new Promise(r=>{const s=http.createServer((q,a)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(root)||!fs.existsSync(f)||fs.statSync(f).isDirectory()){a.writeHead(404);return a.end()}a.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(a)});s.listen(port,'127.0.0.1',()=>r({port:s.address().port,close:()=>s.close()}))});
