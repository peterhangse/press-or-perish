// Mäter svårigheten med spelets egen kod: node tools/bugtest/balans.mjs [antal veckor per stad] ['{"prov":{"smastad":[1,1,1,1,1],...}}']
// Det andra argumentet lägger till poäng åt konkurrenten per dag, för att prova en ändring innan towns.json rörs.
// Tal per stad: klarade veckor, hur många av dem som varit nere på -6 eller sämre, veckor som fortfarande är öppna på fredagen, och vilken dag de andra förlorar.
import fs from 'node:fs'; const R=new URL('../../',import.meta.url).href,J=f=>JSON.parse(fs.readFileSync(new URL('data/'+f,R)));
const B=await import(R+'js/engine/balance.js'),I=await import(R+'js/engine/interview-engine.js'),D=await import(R+'js/engine/day-generator.js'),C=await import(R+'js/engine/competitor-ai.js');
B.setApproaches(J('approaches.json')); const S=J('stories.json'),T=J('towns.json'),AR=['friendly','direct','pressure','silence'],r=a=>a[Math.floor(Math.random()*a.length)],N=+process.argv[2]||3000;
const sp={'allt på måfå':[0,0,0],'bra tips, måfå svar':[1,0,0],'hälften rätt':[1,.33,.33],'medel (60 %)':[.8,.47,.47],'van (70 %)':[1,.6,.6],'skicklig (90 %)':[1,.87,.87],'perfekt':[1,1,1],'måfå tips, skicklig':[0,.87,.87],'fel öppning varje dag, bra följdfråga':[1,-1,1]};
const noll={smastad:[0,0,0,0,0],industristad:[0,0,0,0,0],kuststad:[0,0,0,0,0]},lagen=process.argv[3]?JSON.parse(process.argv[3]):{'spelet som det är':noll};
for(const [namn,ex] of Object.entries(lagen)){console.log('\n'+namn+'  '+JSON.stringify(ex));for(const [n,[tp,q1,q2]] of Object.entries(sp)){const ut=[];let hela=1;
 for(const t of T){const st=S.filter(s=>s.town===t.id);let ok=0,dod=[0,0,0,0,0,0],nara=0,lagst=[],fre=0,fk=0;for(let k=0;k<N;k++){let d=0,u=[],l=true,mi=0;for(let day=1;day<=5&&l;day++){if(day===5){fk++;if(d>-9&&d<=3)fre++}
  const L=D.generateDayLeads(day,st,u),s=Math.random()<tp?L.reduce((a,b)=>b.base_value>a.base_value?b:a):r(L);u.push(s.id);
  const p=(a,i)=>I.resolveInterview(s,a,i).points,v=a=>{const o=I.getQ2Options(s,a);return Math.max(...o.map(o=>p(a,o.index)))};
  const a=q1<0?(AR.find(a=>I.getApproach(s,a)==='wrong')||r(AR)):Math.random()<q1?AR.reduce((x,y)=>v(y)>v(x)?y:x):r(AR),o=I.getQ2Options(s,a);const i=(Math.random()<q2?o.reduce((x,y)=>p(a,y.index)>p(a,x.index)?y:x):r(o)).index,e=I.resolveInterview(s,a,i);
  if(e.perish){l=false;dod[day]++;break}
  d+=e.points-(C.generateCompetitorScore(day,t)+(ex[t.id][day-1]));mi=Math.min(mi,d);if(d<=-10){l=false;dod[day]++}}
  if(l){ok++;if(mi<=-6)nara++}lagst.push(mi)}
  hela*=ok/N;ut.push(`${String(Math.round(ok/N*100)).padStart(3)}% (nära ${String(ok?Math.round(nara/ok*100):0).padStart(2)}%, fre ${Math.round(fre/N*100)}, dör ${dod.slice(1).map(x=>Math.round(x/N*100)).join('/')})`)}
 console.log(n.padEnd(38),ut.join('  '),' HELA',(hela*100).toFixed(hela<.1?1:0)+'%')}}
