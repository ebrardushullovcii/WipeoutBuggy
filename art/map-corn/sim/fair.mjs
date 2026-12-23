// Whole simulated rounds on the corn field: who wins, and what happens to every surfer on foot. fair.sh starts it on four cores.
//   V='{"lanes":{"roam":{"lanes":true}}}' node fair.mjs <part> <parts> <rounds per way of playing and difficulty>
import fs from 'node:fs'; import {load} from './sim/load.mjs'; import {playRound} from './sim/players.mjs'; import {Round} from './sim/game.mjs';
const [part,parts,N]=process.argv.slice(2).map(Number), d=load(), V=JSON.parse(process.env.V), out=[];
let k=0; for (const [name,o] of Object.entries(V)) for (const difficulty of ['Medium','Hard']) for (const style of ['car','mixed','tower']) for (let s=0;s<N;s++) { if (k++%parts!==part) continue;
  const R={name,difficulty,style,stuck:0,seen:0,reach:0,walk:0,direct:0,most:0,time:0,lane:0,laneT:0,allT:0}; const step=Round.prototype.step, seen=new Map();
  Round.prototype.step=function(){ step.call(this); if (Math.round(this.t*4)%4) return; const t=this.map.tank;
    for (const e of this.enemies) { if (e.boss||e.fly||e.b.FirstTarget==='Car'||e.dead) continue; let m=seen.get(e); const q=Math.hypot(e.x-t.x,e.y-t.y); if(!m){m={x:e.x,y:e.y,x0:e.x,y0:e.y,w:0,still:0,q0:q,t0:this.t,free:0}; seen.set(e,m); R.seen++; continue;}
      const s=Math.hypot(e.x-m.x,e.y-m.y); R.allT++; if(e.lane) R.laneT++;
      const held=this.t<e.stopUntil+1||this.t<e.slowUntil||this.t<e.dragUntil||this.t<e.lureUntil||this.t<e.dizzyUntil||e.target||e.lure||e.hitAt||e.offRoad||this.t<e.aggroUntil||q<23;
      if (s<8&&!held) m.w+=s; if (held) {m.still=0;m.ax=e.x;m.ay=e.y;} else { if(m.ax===undefined||Math.hypot(e.x-m.ax,e.y-m.ay)>4){m.ax=e.x;m.ay=e.y;m.still=0;} else if(++m.still===12) {R.stuck++; (R.where??=[]).push([Math.round(e.x),Math.round(e.y),e.lane?1:0,e.free?1:0]);} }
      m.x=e.x;m.y=e.y; if(q<16&&!m.in){m.in=true;R.reach++;R.walk+=m.w;R.direct+=m.q0-14;R.most=Math.max(R.most,m.w/(m.q0-14));R.time+=this.t-m.t0;} } };
  const r=playRound(d,{map:process.env.MAP??'Corn',difficulty,style,seed:500+s*13,mode:'Normal',skill:.5,garage:'today',ready:'15',...o}); Round.prototype.step=step;
  Object.assign(R,{won:+!!r.won,over:r.over,wave:r.wave,min:r.minutes,tank:r.tank,car:r.stats.car,tower:r.stats.tower,onLane:r.stats.onLane??0,peak:Math.max(...r.stats.waves.map(w=>w.peak))}); R.where=R.where?.slice(0,6); out.push(R); }
fs.writeFileSync(`${process.env.OUT??'.'}/fair-${part}.json`,JSON.stringify(out));
