"""Det roboten inte ser: tangentbord, minne, trasigt nät och läsbarhet.
   python3 tools/bugtest/ovrigt.py tangent|minne|nat|kontrast [--motor webkit]"""
import sys,time,io,os,json,collections
from playwright.sync_api import sync_playwright
vad=sys.argv[1]; motor='webkit' if '--motor' in sys.argv else 'chrome'; U='http://127.0.0.1:8107/'; T=os.environ.get('THREE','node_modules/three')+'/'; G=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--js-flags=--expose-gc']
def spar(stad='smastad',dag=1): return {'saveVersion':2,'savedAt':'x','day':dag,'deficit':0,'playerName':'Peter','runNumber':1,'dayHistory':[{'day':i,'storyId':'x','tier':2,'points':9,'competitorScore':9,'deficit':0} for i in range(1,dag)],'usedStoryIds':[],'usedBossQuotes':[],'usedBossNotes':[],'currentTown':stad,'townIndex':{'smastad':0,'industristad':1,'kuststad':2}[stad],'townHistory':[]}
FORT="(()=>{const f=window.setTimeout.bind(window);window.setTimeout=(g,t,...a)=>f(g,(t||0)/8,...a);addEventListener('DOMContentLoaded',()=>{const c=document.createElement('style');c.textContent='#dev-skip-btn{display:none!important}';document.head.append(c)})})()"
def sida(b,v,w=1280,h=720,block=(),fort=True,stad='smastad',dag=1):
    g=b.new_page(viewport={'width':w,'height':h}); g.set_default_timeout(40000); g.fel=[]; g.on('pageerror',lambda e:g.fel.append(str(e)[:160])); g.route('https://cdn.jsdelivr.net/**',lambda r:r.fulfill(path=T+r.request.url.split('three@0.188.0/')[1],content_type='text/javascript')); g.route('**/fonts.g*',lambda r:r.abort())
    for m in block: g.route(m,lambda r:r.fulfill(status=404,body=''))
    if fort: g.add_init_script(FORT)
    g.goto(U+('3d/' if v=='3d' else '')); g.evaluate("s=>localStorage.setItem('pop_save',JSON.stringify(s))",spar(stad,dag)); g.reload(); return g
def start(g,v):
    if v=='2d': g.click('#btn-2d')
    else: g.wait_for_selector('#start-title[role=button]',timeout=90000); g.click('#start-title')
    g.wait_for_selector('#start-reveal.visible'); g.click('#btn-continue')
def dag(g,v,i=0):
    g.wait_for_selector('#screen-desk.active .lead-card',state='attached'); g.wait_for_timeout(400)
    if g.locator('.flyin-backdrop').count(): g.locator('.flyin-backdrop').click(force=True)
    if v=='3d' and g.evaluate("document.documentElement.classList.contains('i3d')"):
        g.wait_for_timeout(300); g.evaluate("document.querySelector('#screen-desk').click()"); g.wait_for_function('__rum.vidBordet'); g.wait_for_timeout(900); q=g.evaluate(f"(()=>{{const v=__rum.blad()[{i}].position.clone().project(__rum.kam());return [(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight]}})()"); g.mouse.click(*q); g.wait_for_selector('.laser')
    else: g.locator('.lead-card').nth(i).click()
    g.wait_for_timeout(200); g.click('.desk-investigate-btn'); g.wait_for_selector('#screen-interview.active'); t=time.time()
    for _ in range(600):
        if g.locator('.question-btn').count(): g.locator('.question-btn').first.click()
        elif g.locator('.interview-questions .btn-paper').count():
            k=g.locator('.interview-questions .btn-paper'); s=k.inner_text(); k.click()
            if not s.startswith('Start'): break
        g.wait_for_timeout(80)
    g.wait_for_selector('.results-sleep-btn'); g.click('.results-sleep-btn'); g.wait_for_selector('.results-continue'); g.wait_for_timeout(500); g.click('.results-continue')
    g.wait_for_function("!document.querySelector('#screen-results.active')")
    if g.locator('#screen-transition.active').count(): g.evaluate("document.querySelector('#screen-transition').click()")
with sync_playwright() as p:
    b=p.webkit.launch() if motor=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=G)
    if vad=='tangent':
        for v in('2d','3d'):
            g=sida(b,v); g.wait_for_timeout(9000 if v=='3d' else 1500); logg=[]; steg=0; nadde=set(); utan=collections.Counter()
            for n in range(700):
                s=g.evaluate("document.querySelector('.screen.active')?.id"); 
                if s: nadde.add(s)
                f=g.evaluate("(()=>{const e=document.activeElement;if(!e||e===document.body)return null;const c=getComputedStyle(e);return [e.id||e.className.toString().split(' ')[0],e.textContent.trim().slice(0,24),!!e.matches(':focus-visible')&&(c.outlineStyle!=='none'&&parseFloat(c.outlineWidth)>0||c.boxShadow!=='none')]})()")
                if s=='screen-results' and g.locator('.results-continue').count() and logg and 'KLAR' not in logg: logg.append('KLAR')
                if 'KLAR' in logg and s in('screen-desk',): break
                if f and not f[2]: utan[f[0]]+=1
                mal={'screen-start':('start-title','btn-2d','btn-continue'),'screen-desk':('lead-card','desk-investigate-btn','screen-desk'),'screen-interview':('btn-paper','question-btn'),'screen-results':('btn-paper',),'screen-transition':('screen-transition',),'screen-onboarding':('btn-paper',),'screen-gameover':('btn-paper',)}.get(s,())
                vald=g.evaluate("!!document.querySelector('.lead-card.selected')")
                if f and any(m in f[0] for m in mal) and not (s=='screen-desk' and vald and 'lead-card' in f[0] and n%3): g.keyboard.press('Enter'); logg.append(f'{s[7:]}:{f[1][:14] or f[0]}')
                else: g.keyboard.press('Tab')
                g.wait_for_timeout(70)
            print(v,'bara tangentbord:', 'hela dagen klar' if 'KLAR' in logg else 'KOM INTE IGENOM',n,'tryck | skärmar',sorted(x[7:] for x in nadde),'| fokus utan synlig ram:',dict(utan),'| fel',g.fel or 'inga'); print('   ',' > '.join(logg)[-400:]); g.close()
    if vad=='minne':
        g=sida(b,'3d',960,540); start(g,'3d'); I=lambda:g.evaluate("({...__rum.stat(),...__rum.minne?.(),dom:document.querySelectorAll('*').length,js:Math.round((performance.memory?.usedJSHeapSize||0)/1e6)})")
        for n in range(16):
            if n and n%5==0: g.evaluate("s=>localStorage.setItem('pop_save',JSON.stringify(s))",spar(['smastad','industristad','kuststad'][n//5%3])); g.goto(U+'3d/') if False else None
            try: dag(g,'3d',n%8)
            except Exception as e: print('stopp',str(e)[:120],g.evaluate("document.querySelector('.screen.active').id")); break
            print('efter dag',n+1,I(),flush=True)
            if g.locator('#screen-gameover.active,#screen-onboarding.active').count(): print('veckan slut'); break
        print('fel',g.fel or 'inga')
    if vad=='nat':
        for namn,bl in {'rösterna saknas':['**/rost_*.mp3'],'rummen saknas':['**/platser/*.glb'],'all musik och allt ljud saknas':['**/*.mp3','**/*.ogg','**/*.wav'],'texturer saknas':['**/texturer/*'],'three.js saknas':['https://cdn.jsdelivr.net/**'],'modellerna saknas':['**/allt2.glb'],'platsfilen saknas':['**/platser.json']}.items():
            g=sida(b,'3d',960,540,bl); t=time.time()
            if namn.startswith('three'):
                g.wait_for_timeout(2500); print(namn,': utväg visas',g.locator('#nodutgang').inner_text().replace('\n',' '),end=' '); g.click('#nodutgang a >> nth=0'); g.wait_for_selector('#btn-2d'); print('→',g.url); g.close(); continue
            try: start(g,'3d'); dag(g,'3d',2); g.wait_for_function("document.querySelector('.screen.active').id!=='screen-results'"); print(namn,': dagen gick att spela klart,',g.evaluate("document.documentElement.classList.contains('i3d')?'i 3D':'med 2D-utseende'"),f'{time.time()-t:.0f} s','fel',g.fel or 'inga',flush=True)
            except Exception as e: print(namn,': STOPP',str(e).split('\n')[0][:140],g.fel[:3],g.evaluate("document.querySelector('.screen.active')?.id"),flush=True)
            g.close()
    b.close()
