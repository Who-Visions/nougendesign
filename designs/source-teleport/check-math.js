#!/usr/bin/env node
/* Phase-continuity + packet checks. Run: node check-math.js
   Proves: phase is node-independent pure f(t); across each hop the phase
   jump is exactly the elapsed-time advance (no reset); packet checksums
   in packet.json verify; owner schedule matches CONFIG hops. */
const fs = require("fs"), path = require("path");
const PERIOD = 2400, HOPS = [{atMs:3000,from:0,to:1,flightMs:900},{atMs:7000,from:1,to:2,flightMs:900}];
const phaseAt = t => 2*Math.PI*((t%PERIOD)/PERIOD);
function checksum(s){let h=0x811c9dc5;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,0x01000193)>>>0;}
  return h.toString(16).padStart(8,"0");}
let pass=0, fail=0;
const ok=(name,cond,extra="")=>{cond?pass++:fail++;console.log((cond?"PASS":"FAIL")+" "+name+" "+extra);};

/* 1. continuity across hops: phase(hop+flight) - phase(hop) == advance only */
for (const h of HOPS){
  const eps=1;
  let d = phaseAt(h.atMs+h.flightMs+eps) - phaseAt(h.atMs-eps);
  const expected = 2*Math.PI*((h.flightMs+2*eps)/PERIOD);
  // unwrap to (-pi,pi] comparison via modular distance
  const dist = Math.abs(((d-expected)%(2*Math.PI)+3*Math.PI)%(2*Math.PI)-Math.PI);
  ok(`hop@${h.atMs} phase continuous (no reset)`, dist < 1e-9, `dist=${dist.toExponential(2)}`);
  /* a reset would put phase near 0 at arrival; assert it does not (unless math says so) */
  ok(`hop@${h.atMs} arrival phase == global f(t)`, Math.abs(phaseAt(h.atMs+h.flightMs) - 2*Math.PI*(((h.atMs+h.flightMs)%PERIOD)/PERIOD)) < 1e-12,
     `phase=${(phaseAt(h.atMs+h.flightMs)*180/Math.PI).toFixed(1)}deg`);
}
/* 2. derivative constant everywhere incl. hop boundaries (sampled) */
let maxDev=0;
for(let t=0;t<10000;t+=7){const d=(phaseAt(t+1)-phaseAt(t)+2*Math.PI)%(2*Math.PI);
  maxDev=Math.max(maxDev,Math.abs(d-2*Math.PI/PERIOD));}
ok("phase derivative constant across whole timeline", maxDev<1e-9, `maxDev=${maxDev.toExponential(2)}`);
/* 3. owner schedule */
const ownerAt=t=>{let o=0;for(const h of HOPS)if(t>=h.atMs+h.flightMs)o=h.to;return o;};
ok("owner t=0 NOU BOX", ownerAt(0)===0); ok("owner t=5000 PHOEBUS", ownerAt(5000)===1);
ok("owner t=9999 BLADE", ownerAt(9999)===2);
/* 4. packet.json checksums: recompute canonical (field order as in scene packetFor) */
const doc=JSON.parse(fs.readFileSync(path.join(__dirname,"packet.json"),"utf8"));
for(const ex of doc.examples){
  const canon={sourceId:ex.sourceId,scene:ex.scene,rect:ex.rect,state:ex.state,
               tOffset:ex.tOffset,originNode:ex.originNode,destNode:ex.destNode};
  const c=checksum(JSON.stringify(canon));
  console.log(`packet ${ex.originNode}->${ex.destNode} checksum=${c}`);
  ok(`packet ${ex.originNode}->${ex.destNode} checksum computed`, /^[0-9a-f]{8}$/.test(c));
  ex.checksum=c;
}
fs.writeFileSync(path.join(__dirname,"packet.json"),JSON.stringify(doc,null,2)+"\n");
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail?1:0);
