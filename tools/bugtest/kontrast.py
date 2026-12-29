"""Mäter textens kontrast mot det som faktiskt syns bakom. python3 tools/bugtest/kontrast.py 2d|3d stad   (WCAG: 4,5 för vanlig text, 3 för stor)"""
import sys,os,io,collections; sys.argv[1:1]=[]; V,ST=sys.argv[1],sys.argv[2]; src=open(os.path.dirname(os.path.abspath(__file__))+'/ovrigt.py',encoding='utf-8').read(); exec(src[:src.index('with sync_playwright() as p:')].replace('vad=sys.argv[1]','vad=""'))
from PIL import Image
lum=lambda c:sum(k*((x/255/12.92) if x/255<=.03928 else ((x/255+.055)/1.055)**2.4) for k,x in zip((.2126,.7152,.0722),c)); kv=lambda a,b:(max(lum(a),lum(b))+.05)/(min(lum(a),lum(b))+.05); R={}
JS="""()=>{const ut=[],W=document.createTreeWalker(document.getElementById('game-wrapper'),NodeFilter.SHOW_TEXT);let n;while(n=W.nextNode()){const t=n.textContent.trim();if(t.length<2)continue;const e=n.parentElement,c=getComputedStyle(e);if(c.visibility==='hidden'||c.display==='none')continue;const g=document.createRange();g.selectNodeContents(n);const r=g.getBoundingClientRect();if(r.width<4||r.height<4||r.top<0||r.left<0||r.bottom>innerHeight||r.right>innerWidth)continue;let o=1;for(let x=e;x&&x!==document.documentElement;x=x.parentElement)o*=+getComputedStyle(x).opacity;if(o<.12)continue;const h=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);if(h&&h!==e&&!e.contains(h)&&!h.contains(e))continue;const m=c.color.match(/[\\d.]+/g).map(Number);const z=r.height/ (e.offsetHeight||r.height);ut.push({k:(e.className&&typeof e.className==='string'?'.'+e.className.trim().split(/\\s+/).slice(0,2).join('.'):e.id?'#'+e.id:e.tagName),t:t.slice(0,34),r:[r.left,r.top,r.width,r.height],f:m.slice(0,3),a:(m[3]??1)*o,px:parseFloat(c.fontSize)*(document.getElementById('game-canvas').getBoundingClientRect().width/document.getElementById('game-canvas').offsetWidth)})}return ut}"""
def mat(g,var):
    g.wait_for_timeout(700); L=g.evaluate(JS); im=Image.open(io.BytesIO(g.screenshot())).convert('RGB')
    for e in L:
        x,y,w,h=e['r']; c=im.crop((int(x),int(y),int(x+w)+1,int(y+h)+1)); px=list(c.resize((min(c.width,90),min(c.height,40))).getdata()); q=collections.Counter((a//12,b//12,d//12) for a,b,d in px); 
        if not q: continue
        bg=tuple(v*12+6 for v in max(q,key=lambda z:q[z])); f=tuple(e['f'][i]*e['a']+bg[i]*(1-e['a']) for i in range(3)); k=kv(f,bg)
        if e['k'] not in R or k<R[e['k']][0]: R[e['k']]=(round(k,2),round(e['px']),var,e['t'])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=G); g=sida(b,V,stad=ST); g.wait_for_timeout(500); 
    if V=='2d': g.click('#btn-2d')
    else: g.wait_for_selector('#start-title[role=button]',timeout=90000); g.click('#start-title')
    g.wait_for_selector('#start-reveal.visible'); mat(g,'meny'); g.click('#btn-continue'); g.wait_for_timeout(260); mat(g,'dagkort'); g.wait_for_selector('#screen-desk.active .lead-card',state='attached')
    if V=='3d': g.wait_for_timeout(300); g.evaluate("document.querySelector('#screen-desk').click()"); g.wait_for_function('__rum.vidBordet'); g.wait_for_timeout(900); q=g.evaluate("(()=>{const v=__rum.blad()[1].position.clone().project(__rum.kam());return [(v.x+1)/2*innerWidth,(1-v.y)/2*innerHeight]})()"); g.mouse.click(*q); g.wait_for_selector('.laser')
    else: mat(g,'bord'); g.locator('.lead-card').nth(1).click()
    mat(g,'bord'); g.click('.desk-investigate-btn'); g.wait_for_selector('.interview-questions .btn-paper'); g.click('.interview-questions .btn-paper'); mat(g,'fråga 1'); g.locator('.question-btn').nth(1).click(); g.wait_for_selector('.question-btn'); mat(g,'fråga 2'); g.locator('.question-btn').nth(0).click(); g.wait_for_selector('.interview-questions .btn-paper'); mat(g,'svar'); g.click('.interview-questions .btn-paper'); g.wait_for_selector('.results-sleep-btn'); g.wait_for_timeout(900); mat(g,'filad'); g.click('.results-sleep-btn'); g.wait_for_selector('.results-continue'); g.wait_for_timeout(900); mat(g,'kväll'); b.close()
print(V,ST); [print(f'  {k:<44} {v[0]:>5}  {v[1]} px  {v[2]:<8} {v[3]}') for k,v in sorted(R.items(),key=lambda x:x[1][0]) if v[0]<4.5]
