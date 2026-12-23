// The headless browser on this machine. Set CHROME to use another one.
const fs=require('fs'),path=require('path'),os=require('os');
const base=process.platform=='win32'?path.join(os.homedir(),'AppData/Local/ms-playwright'):path.join(os.homedir(),'Library/Caches/ms-playwright');
const find=d=>{for(const f of fs.readdirSync(d)){if(/^chrome-headless-shell(\.exe)?$/.test(f)&&fs.statSync(path.join(d,f)).isFile())return path.join(d,f)}};
let e=process.env.CHROME;if(!e)for(const v of fs.readdirSync(base).filter(x=>/headless_shell/.test(x)).sort().reverse()){for(const s of fs.readdirSync(path.join(base,v),{withFileTypes:true}))if(s.isDirectory())e=e||find(path.join(base,v,s.name));if(e)break}
module.exports=e;
