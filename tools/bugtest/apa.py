"""Testrobot: spelar slumpmässigt men upprepningsbart och kontrollerar reglerna i regler.js efter varje steg.
   python3 tools/bugtest/apa.py --version 2d --steg 400 --fro 1 [--bredd 1280 --hojd 720] [--stad kuststad] [--mobil] [--plantera NAMN]
   Kräver playwright, Chrome och en server för repots mapp (--url, standard http://127.0.0.1:8107/)."""
import argparse,random,time,json,os,sys,collections
from playwright.sync_api import sync_playwright
P=argparse.ArgumentParser(); A=P.add_argument
A('--version',default='2d'); A('--steg',type=int,default=300); A('--fro',type=int,default=1); A('--bredd',type=int,default=1280); A('--hojd',type=int,default=720); A('--stad',default=''); A('--mobil',action='store_true'); A('--url',default='http://127.0.0.1:8107/'); A('--three',default=''); A('--fart',type=float,default=12); A('--plantera',default=''); A('--fraga',default=''); A('--bilder',default=''); A('--motor',default='chrome',help='chrome, webkit (Safari) eller firefox'); A('--tid',type=int,default=100000,help='sluta efter så många sekunder'); A('--lugn',action='store_true',help='inga störningar, bara spel')
a=P.parse_args(); R=random.Random(a.fro); H=os.path.dirname(os.path.abspath(__file__)); REG=open(H+'/regler.js',encoding='utf-8').read(); D3=a.version=='3d'; PEK=a.version=='touch'
# Kända fel som stoppas in med flit. Hittar roboten dem inte är testet inte värt något.
PLANT={'summa':("**/js/engine/interview-engine.js*",lambda s:s.replace('baseValue + q1Bonus + q2Bonus','baseValue + q1Bonus + q2Bonus + (tier === 1 ? 1 : 0)')),
 'krasch':("**/js/ui/results-screen.js*",lambda s:s.replace("sleepBtn.addEventListener('click', () => {","sleepBtn.addEventListener('click', () => { if (opts.day === 2) opts.finns.inte;")),
 'fastna':("**/js/ui/interview-screen.js*",lambda s:s.replace("showQ2Options(archetype);","if (archetype !== 'silence') showQ2Options(archetype);")),
 'spara':("**/js/engine/game-state.js*",lambda s:s.replace("deficit: state.deficit,\n    playerName","deficit: state.deficit + (state.day === 3 ? 1 : 0),\n    playerName")),
 'tackt':("**/css/desk.css*",lambda s:s+"\n.desk-top-bar{height:100%!important;z-index:99!important;pointer-events:auto!important;position:absolute!important;inset:0!important}"),
 'skrap':("**/js/ui/interview-screen.js*",lambda s:s.replace("titleEl.textContent = npc.title","titleEl.textContent = npc.titel").replace("title.textContent = npc.title || npc.role || ''","title.textContent = `${npc.titel}`")),
 'dubbel':("**/js/engine/day-generator.js*",lambda s:s.replace("return shuffle(pool).slice(0, 8);","const x = shuffle(pool).slice(0, 8); if (day === 2) x[1] = x[0]; return x;")),
 '404':("**/js/ui/desk-screen.js*",lambda s:s.replace("export function render(","new Image().src = 'img/finns-inte.png';\nexport function render("))}
SNABB="""(()=>{const f=window.setTimeout.bind(window);window.setTimeout=(g,t,...a)=>f(g,(t||0)/FART,...a);addEventListener('unhandledrejection',e=>console.error('OHANTERAT LÖFTE '+(e.reason?.stack||e.reason)));document.addEventListener('DOMContentLoaded',()=>{const c=document.createElement('style');c.textContent='*,*::before,*::after{animation-duration:.01s!important;animation-delay:0s!important;transition-duration:.01s!important}#dev-skip-btn{display:none!important}';document.head.append(c)})})()""".replace('FART',str(a.fart))
G=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']; brott=collections.OrderedDict(); logg=[]; raknat=collections.Counter(); t00=time.time()
def notera(x):
    if x not in brott: brott[x]=(len(logg),logg[-6:])
    raknat[x]+=1
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=G) if a.motor=='chrome' else getattr(p,a.motor).launch(firefox_user_prefs={'webgl.force-enabled':True,'media.autoplay.default':0}) if a.motor=='firefox' else p.webkit.launch(); x=b.new_context(viewport={'width':a.bredd,'height':a.hojd},has_touch=a.mobil,is_mobile=a.mobil); g=x.new_page(); g.set_default_timeout(20000)
    g.on('pageerror',lambda e:notera('krasch: '+str(e)[:200])); g.on('response',lambda r:notera(f'nätfel: {r.status} {r.url}') if r.status>=400 else None); g.on('console',lambda m:notera('konsol: '+m.text[:200]) if m.type=='error' and 'Failed to load' not in m.text else None); g.on('dialog',lambda d:(notera('dialog: '+d.message),d.dismiss()))
    if a.three: g.route('https://cdn.jsdelivr.net/**',lambda r:r.fulfill(path=a.three+'/'+r.request.url.split('three@0.188.0/')[1],content_type='text/javascript'))
    g.route('**/fonts.g*',lambda r:r.abort())
    if a.plantera:
        m,andra=PLANT[a.plantera]
        def byt(r):
            s=r.fetch(); t=s.text(); n=andra(t); assert n!=t,'plantering tog inte: '+a.plantera; r.fulfill(response=s,body=n)
        g.route(m,byt)
    g.add_init_script(SNABB); g.add_init_script("addEventListener('DOMContentLoaded',()=>{"+REG+"})"); U=a.url+('3d/' if D3 else '?kiosk=20' if PEK else '')+a.fraga; g.goto(U)
    if a.stad:
        i={'smastad':0,'industristad':1,'kuststad':2}[a.stad]; g.evaluate("s=>localStorage.setItem('pop_save',JSON.stringify(s))",{'saveVersion':2,'savedAt':'x','day':1,'deficit':0,'playerName':'Peter','runNumber':1,'dayHistory':[],'usedStoryIds':[],'usedBossQuotes':[],'usedBossNotes':[],'currentTown':a.stad,'townIndex':i,'townHistory':[]}); g.reload()
    def klick(js,namn): logg.append(namn); return g.evaluate(js)
    stilla=0; forr=''; skarmar=collections.Counter(); slut=collections.Counter(); dag=None
    for n in range(a.steg):
        if time.time()-t00>a.tid: break
        try:
            g.wait_for_timeout(R.choice([30,60,120,250]))
            if not g.evaluate('!!window.__regler&&!!document.querySelector(".screen.active")'): g.wait_for_timeout(500); continue
            k=g.evaluate('__regler.kolla()'); skarmar[k['skarm']]+=1
            # ett fel ska stå kvar en stund för att räknas, annars är det bara en övergång
            if k['fel']:
                g.wait_for_timeout(350); k2=g.evaluate('__regler.kolla()')
                for f in k['fel']:
                    if f in k2['fel']:
                        ny=f'{k["skarm"]} · {f}' not in brott; notera(f'{k["skarm"]} · {f}')
                        if ny and a.bilder: g.screenshot(path=f'{a.bilder}_{len(brott):02d}.png')
            nu=g.evaluate("(()=>{const s=document.querySelector('.screen.active');return s.id+s.innerText.length+document.querySelectorAll('.screen.active *').length+document.getElementById('hud-bar').innerText})()"); stilla=stilla+1 if nu==forr else 0; forr=nu
            if stilla>=45: notera(f'fastnat: {k["skarm"]} har inte ändrats på {stilla} steg'); print('    LÄGE',g.evaluate("(()=>{const s=document.querySelector('.screen.active'),i=document.querySelector('input'),b=document.querySelector('.onboarding-continue'),m=innerWidth/2;return JSON.stringify({klass:s.className,vid:window.__rum?.vidBordet,blad:window.__rum?.blad?.().map(x=>{const v=x.position.clone().project(__rum.kam());return [Math.round((v.x+1)/2*innerWidth),Math.round((1-v.y)/2*innerHeight)]}).slice(0,3),mitt:document.elementFromPoint(m,innerHeight*.5)?.className,panel:document.querySelector('.achievements-panel')?.className,falt:i&&[i.id,i.value],knapp:b&&[b.disabled,b.style.pointerEvents],inmatning:document.activeElement.id})})()")); print('    LOGG',' > '.join(map(str,logg[-60:-40])));  stilla=0; g.screenshot(path=f'{a.bilder or "/tmp/apa"}_fast{len(logg)}.png'); logg.append('ladda om'); g.reload(); continue
            r=R.random()
            if not a.lugn and r<.10:
                h=R.choice(['tangent','tangent','storlek','dubbel','punkt','ljud','prest','omladda'])
                if h=='tangent': t=R.choice(['Enter','Escape',' ','Tab','ArrowRight','ArrowLeft']); logg.append('tangent '+t); g.keyboard.press(t)
                elif h=='storlek' and not a.mobil: w=R.choice([(1024,600),(1280,720),(1920,1080),(1366,768),(800,600)]); logg.append(f'storlek {w}'); g.set_viewport_size({'width':w[0],'height':w[1]})
                elif h=='punkt': q=(R.randrange(a.bredd),R.randrange(a.hojd)); logg.append(f'klick {q}'); (g.touchscreen.tap if a.mobil else g.mouse.click)(*q)
                elif h=='ljud': klick("document.querySelector('.mute-btn')?.click()",'ljud')
                elif h=='prest': klick("document.querySelector('.achievements-btn')?.click()",'prestationer')
                elif h=='omladda' and R.random()<.35:
                    f=g.evaluate("localStorage.getItem('pop_save')"); logg.append('ladda om'); g.reload(); g.wait_for_timeout(300)
                    if f!=g.evaluate("localStorage.getItem('pop_save')"): notera('sparfilen ändrades av en omladdning')
                elif h=='dubbel': klick("(()=>{const k=__regler.knappar().filter(e=>e.closest('.screen.active')&&!e.matches('a'));if(!k.length)return;const e=k[Math.floor(k.length/2)];e.click();e.click()})()",'dubbelklick')
                continue
            v=g.evaluate("""([d3,r1,r2])=>{const Q=s=>document.querySelector(s),K=__regler.knappar(),akt=Q('.screen.active');
              const panel=Q('.achievements-panel.open .ach-close-btn,.achievements-panel.open .achievements-close,.achievements-close,.highscore-close,.highscore-overlay button'); if(panel){panel.click();return 'stäng panel'}
              const inp=[...document.querySelectorAll('#diploma-name,.name-prompt-input')].find(e=>__regler.syns(e)); if(inp&&!inp.value.trim()){inp.value=['Peter','Åsa-Britt','X','<b>Q</b>'][Math.floor(r1*4)];inp.dispatchEvent(new Event('input',{bubbles:true}));return 'namn '+inp.value}
              const val=Q(`.version-card[data-version="${d3?'3d':'2d'}"]`); if(val){if(r1<.2){Q('.version-back').click();return 'ångra valet'} val.click();return 'välj version'}
              const bak=Q('.flyin-backdrop'); if(bak){bak.click();return 'stäng lapp'}
              const pek=document.documentElement.classList.contains('pek'); if(pek){const v=Q('.vila-knapp');if(v&&r1<.7){v.click();return 'är kvar'} const t=[...document.querySelectorAll('.tangent:not(:disabled)')];if(t.length){const e=r2<.25&&!Q('.klar').disabled?Q('.klar'):t[Math.floor(r1*t.length)];e.click();return 'tangent '+e.textContent} if(akt.id==='screen-desk'&&!akt.classList.contains('vid-bordet')&&document.querySelector('.lead-card')&&!Q('.flyin-backdrop')){akt.click();return 'ner till bordet'}}
              if(akt.id==='screen-desk'){const inv=Q('.desk-investigate-btn'); const kort=[...document.querySelectorAll('.lead-card')]; if(!kort.length)return 'vänta'; if(d3&&!pek){ if(!window.__rum.vidBordet){akt.click();return 'ner till bordet'} if(!akt.classList.contains('laser')){return ['papper',Math.floor(r1*kort.length)]} if(r2<.35){const b=[...document.querySelectorAll('.las-rad button')].filter(e=>!e.disabled);b[Math.floor(r1*b.length)]?.click();return 'bläddra'} inv.click();return 'undersök'}
                if(r2<.6||!Q('.lead-card.selected')){kort[Math.floor(r1*kort.length)].click();return 'välj tips'} inv.click();return 'undersök'}
              let k=K.filter(e=>(akt.contains(e)||e.closest('[class*=overlay],[class*=prompt]'))&&!e.matches('a,.mute-btn,.achievements-btn,.boss-note-close')); if(akt.id==='screen-start'&&k.length>1&&r2<.75){const c=Q('#btn-continue');if(c&&__regler.syns(c)){c.click();return 'fortsätt'}} if(akt.id==='screen-start'&&r2>.97){const l=K.find(e=>e.matches('#start-switch,#btn-3d'));} 
              if(!k.length){ if(akt.id==='screen-interview'&&d3)Q('.interview-dialogue')?.click(); return 'vänta'} const e=k[Math.floor(r1*k.length)]; const t=(e.textContent||e.id).trim().slice(0,28); e.click(); return 'klick '+__regler.namn(e)+' '+t}""",[D3,R.random(),R.random()])
            if isinstance(v,list):
                q=g.evaluate(f"(()=>{{const b=__rum.blad()[{v[1]}];if(!b)return null;const v=b.position.clone().project(__rum.kam());return [(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight]}})()"); logg.append(f'papper {v[1]}')
                if q: (g.touchscreen.tap if a.mobil else g.mouse.click)(*q)
            else: logg.append(v)
            if k['skarm']=='screen-gameover' and v.startswith('klick'): slut[g.evaluate("document.querySelector('.gameover-title')?.textContent")or'?']+=1
        except Exception as e:
            s=str(e).split('\n')[0]
            if 'context was destroyed' in s or 'navigation' in s: g.wait_for_timeout(400); continue
            notera('roboten: '+s[:160]); g.wait_for_timeout(500)
    dom=g.evaluate('document.querySelectorAll("*").length'); minne=g.evaluate("window.__rum?.stat?.()") if D3 else None; b.close()
print(f'{a.motor} {a.version} {a.bredd}x{a.hojd} {"mobil" if a.mobil else ""} {a.stad or "nytt spel"} frö {a.fro} {("PLANTERAT "+a.plantera) if a.plantera else ""}: {n+1} steg {time.time()-t00:.0f} s · skärmar {dict(skarmar)} · DOM {dom} {minne or ""}')
for f,(n,l) in brott.items(): print(f'  [{raknat[f]}×] {f}\n        steg {n}: {" > ".join(map(str,l))[-230:]}')
if not brott: print('  inga brott')
