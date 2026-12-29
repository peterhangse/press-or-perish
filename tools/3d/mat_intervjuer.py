"""Mäter intervjun för alla storyer på upprätt mobil. python3 matt.py B H [stad]"""
import sys,os,json; pass
from playwright.sync_api import sync_playwright
W,H=int(sys.argv[1]),int(sys.argv[2]); G=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=G); x=b.new_context(viewport={'width':W,'height':H},has_touch=True,is_mobile=True); g=x.new_page(); g.set_default_timeout(900000); g.on('pageerror',lambda e:print('FEL',e))
    g.route('https://cdn.jsdelivr.net/**',lambda r:r.fulfill(path='node_modules/three/'+r.request.url.split('three@0.188.0/')[1],content_type='text/javascript')); g.route('**/platser/*.glb',lambda r:r.abort()); g.route('**/*.mp3',lambda r:r.abort())
    g.goto('http://127.0.0.1:8107/3d/'); g.wait_for_function("document.documentElement.classList.contains('i3d')")
    R=g.evaluate("""async()=>{
      const I=await import(document.querySelector('script[type=module]').src.replace(/main\\.js.*/,'ui/interview-screen.js')),S=await(await fetch('/data/stories.json')).json(),N=await(await fetch('/data/npcs.json')).json(); const ns=Array.isArray(N)?N:(N.npcs||Object.values(N));
      const o=window.setTimeout; window.setTimeout=(f,t,...a)=>o(f,Math.min(t||0,2),...a); const v=t=>new Promise(r=>o(r,t)), ut=[]; document.querySelectorAll('.screen').forEach(e=>e.classList.remove('active')); document.getElementById('screen-interview').classList.add('active'); document.getElementById('hud-bar').classList.add('visible'); document.body.dataset.skarm='x';
      const Q=s=>document.querySelector(s), kol=async(id,steg)=>{const d=Q('.interview-dialogue'),q=Q('.interview-questions').getBoundingClientRect(),c=Q('#game-canvas').getBoundingClientRect(),n=Q('.interview-notesheet'),h=Q('.npc-expression-hint'),l=d.lastElementChild,sk=c.width/Q('#game-canvas').offsetWidth; const rad=[...d.querySelectorAll('.dialogue-line.npc')].pop(); const dr=d.getBoundingClientRect(),rr=rad.getBoundingClientRect(); const lay=Q('.interview-layout'); await v(30); const hr=h.getBoundingClientRect(),nr=n.getBoundingClientRect(),visar=n.querySelector('.notesheet-item');
        ut.push({id,steg,under:Math.round((q.bottom-c.bottom)/sk),dold:Math.round((dr.top-rr.top)/sk),nere:Math.round((rr.bottom-dr.bottom)/sk),hint:Math.round((hr.bottom-dr.top)/sk),krock:!!visar&&hr.right>nr.left+4&&hr.top<nr.bottom,lapp:visar?n.scrollHeight-n.clientHeight:0,bild:Math.round((hr.top-c.top)/sk)})};
      for(const s of S){ (await import('/3d/js/rummet.js')).matta;I.start(s,ns.find(n=>n.id===s.npc_id)||{id:s.npc_id,name:s.npc_name},()=>{}); let k=0; while(!Q('.interview-questions .btn-paper')&&k++<400){await v(5);Q('.interview-dialogue')?.click()} Q('.interview-questions .btn-paper').click(); await v(8); await kol(s.id,'F1');
        const a=Object.keys(s.interview.branches).sort((a,b)=>s.interview.branches[b].q1_response.length-s.interview.branches[a].q1_response.length)[0], i=['friendly','direct','pressure','silence'].indexOf(a), kn=[...document.querySelectorAll('.question-btn')].find(e=>e.querySelector('.question-dot').classList.contains(a)); kn.click(); await v(10); k=0; while(!Q('.question-btn')&&k++<400){await v(5);Q('.interview-dialogue')?.click()} await v(8); await kol(s.id,'F2 '+a);
        const kk=[...document.querySelectorAll('.question-btn')]; kk[kk.length-1].click(); await v(10); k=0; while(!Q('.interview-questions .btn-paper')&&k++<400){await v(5);Q('.interview-dialogue')?.click()} await v(8); await kol(s.id,'SVAR');
      } return ut}""")
    b.close()
json.dump(R,open(f'/tmp/matt_{W}x{H}.json','w'))
for steg in ('F1','F2','SVAR'):
    A=[r for r in R if r['steg'].startswith(steg)]; n=len(A)
    print(steg,n,'under kanten',sum(r['under']>0 for r in A),'| svaret döljs >20:',sum(max(r['dold'],r['nere'])>20 for r in A),'värst',sorted(((max(r['dold'],r['nere']),r['id']) for r in A),reverse=True)[:4],'| ledtråd täckt',sum(r['hint']>1 for r in A),'krock lapp',sum(r['krock'] for r in A),'| lapp skärs',sum(r['lapp']>6 for r in A),max(r['lapp'] for r in A),'| ansikte min',min(r['bild'] for r in A))
