// Unit checks for sourceT composition (mirrors scene.html; render.py also
// evaluates window.__remap in-page and cross-checks these values).
const SEGS=[
 {atMs:0,speed:1,durationMs:2000},{atMs:2000,speed:0.25,durationMs:4000},
 {atMs:6000,speed:0,durationMs:1000},{atMs:7000,speed:-1,durationMs:1000},
 {atMs:8000,speed:3,durationMs:3000},{atMs:11000,speed:1,durationMs:1000}];
function sourceT(tMs){let src=0,prev=0;
 for(const g of SEGS){if(tMs<=g.atMs)break;
  const end=Math.min(tMs,g.atMs+g.durationMs);
  if(end>Math.max(prev,g.atMs))src+=g.speed*(end-Math.max(prev,g.atMs));
  prev=Math.max(prev,g.atMs+g.durationMs);
  if(tMs<g.atMs+g.durationMs)break;}
 if(tMs>prev)src+=(tMs-prev);return Math.max(0,src);}
let pass=0,fail=0;const eq=(n,a,b)=>{if(Math.abs(a-b)<1e-9){pass++}else{fail++;console.log("FAIL",n,a,"!=",b)}};
// segment boundaries exact
eq("t0",sourceT(0),0);eq("live end",sourceT(2000),2000);
eq("slow mid",sourceT(4000),2500);eq("slow end",sourceT(6000),3000);
eq("freeze end",sourceT(7000),3000);eq("rewind end",sourceT(8000),2000);
eq("fast mid",sourceT(9500),6500);eq("catchup done",sourceT(11000),11000);
eq("live again",sourceT(12000),12000);
// delay: grows in slow/freeze/rewind, drains in fast, 0 at catch-up
eq("delay live",2000-sourceT(2000),0);eq("delay slow end",6000-sourceT(6000),3000);
eq("delay freeze end",7000-sourceT(7000),4000);eq("delay rewind end",8000-sourceT(8000),6000);
eq("delay cap",Math.max(...Array.from({length:12001},(_,t)=>t-sourceT(t))),6000);
eq("delay zero at 11000",11000-sourceT(11000),0);
// rewind never below 0; monotonic except rewind segment
let min=Infinity;for(let t=0;t<=12000;t+=10)min=Math.min(min,sourceT(t));
eq("source min >=0",min>=0?1:0,1);
let mono=true;for(let t=0;t<7000;t+=10)if(sourceT(t+10)<sourceT(t)-1e-9)mono=false;
for(let t=8000;t<12000;t+=10)if(sourceT(t+10)<sourceT(t)-1e-9)mono=false;
eq("monotonic outside rewind",mono?1:0,1);
console.log(`math checks: ${pass} passed, ${fail} failed`);
process.exit(fail?1:0);
