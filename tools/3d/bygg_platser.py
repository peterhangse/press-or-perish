"""Bygger intervjuplatserna till 3D-versionen på webben: en glb per plats, med allt som står still i samma modell.
   python3 Tools/bygg_platser.py <utmapp>     Samma mått och koordinater som bygg_modeller.py (x höger, y bort, z upp, meter)."""
import sys,os
H=os.path.dirname(os.path.abspath(__file__)); UTM=sys.argv[1].rstrip('/')+'/' if len(sys.argv)>1 else H+'/../Raw/Platser/'; os.makedirs(UTM,exist_ok=True)
src=open(H+'/bygg_modeller.py',encoding='utf-8').read(); src=src[:src.index("m=M('rum_redaktion')")]; exec(compile(src.replace("__file__",repr(H+'/bygg_modeller.py')),'bas','exec'))
MAT.update(json.load(open(H+'/platser_material.json')))
UT=UTM; rnd=random.Random(1974); c,s_=math.cos,math.sin
def skal(m,vagg,golv,tak,B,D,Hh,f=None,panel=None,karm='emalj',y0=-1.7,ph=.9):
    d=D-y0; my=(D+y0)/2; m.lada(golv,0,my,-.1,2*B+.2,d+.2,.1,0); m.lada(tak,0,my,Hh,2*B+.2,d+.2,.08,0)
    if f: vagg_med_fonster(m,vagg,-B,B,D,Hh,f); fonster(m,f[0],D+.02,f[1],f[2],f[3],karm)
    else: m.lada(vagg,0,D+.05,0,2*B,.1,Hh,0)
    for t in(-1,1): m.lada(vagg,t*(B+.05),my,0,.1,d,Hh,0)
    if panel:
        for t in(-1,1): m.lada(panel,t*(B-.01),my,0,.02,d,ph,.003); m.lada(panel,t*(B-.025),my,ph,.05,d,.04)
        m.lada(panel,0,D-.012,0,2*B,.024,min(ph,(f[1]-f[3]/2-.06) if f else ph),.003)
    else: m.lada('tra_morkt',0,D-.02,0,2*B,.03,.1)
def stolrygg(m,t,x=0,y=1.75):
    m.lada(t,x,y,.72,.46,.05,.34,.02)
    for q in(-1,1): m.stang('tra_morkt',(x+q*.2,y+.03,0),(x+q*.2,y+.03,1.0),.016)
def bordt(m,mt,b,d,h,x=0,y=.75,ben=True):
    m.lada(mt,x,y,h-.04,b,d,.04,.01)
    if ben:
        for sx in(-1,1):
            for sy in(-1,1): m.lada(mt,x+sx*(b/2-.07),y+sy*(d/2-.07),0,.06,.06,h-.04)
        m.lada(mt,x,y,h-.13,b-.12,d-.12,.09)
def kopp(m,x,y,z,t='parm_ockra'): m.rulle('emalj',x,y,z,.05,.012,.072); m.rulle(t,x,y,z+.012,.028,.05,.042,bev=.003); m.rulle('kaffe',x,y,z+.06,.037,.003,bev=0)
def tel(m,x,y,z,t='bakelit'): m.lada(t,x,y,z,.2,.2,.06,.02); m.lada(t,x,y+.03,z+.05,.15,.12,.05,.025); m.rulle('emalj',x,y-.045,z+.07,.05,.012,rot=(.42,0,0),mitt=True); m.lada(t,x,y+.045,z+.115,.24,.045,.035,.015)
def parmar(m,x0,x1,y,z,h=.31,bev=.005):
    x=x0
    while x<x1-.07: b=rnd.choice((.05,.062,.075)); q=h*rnd.uniform(.82,1); m.lada(rnd.choice(('parm_rod','parm_bla','parm_gron','parm_ockra','svart','parm_gron')),x+b/2,y,z,b-.004,.23,q,bev); m.lada('papper',x+b/2,y-.117,z+q*.5,b*.6,.004,q*.24,0); x+=b
def papper(m,x,y,z,n=5,t='papper'):
    for i in range(n): m.lada(t,x+byt(.02),y+byt(.02),z+i*.003,.21,.297,.003,0,rot=(0,0,byt(.18)))
def kruka(m,x,y,z,r=.09):
    m.rulle('tegel',x,y,z,r*.75,.14,r)
    for i in range(16): a=rnd.uniform(0,6.28); q=rnd.uniform(.08,.2); m.skiva('blad',[(-.025,0),(0,q*.6),(0,q*1.3),(.025,q*.5)],.004,(x+c(a)*.03,y+s_(a)*.03,z+.12),(rnd.uniform(-.9,.9),rnd.uniform(-.6,.6),a))
def trad(m,x,y,h,r=.12):
    m.stang('bark',(x,y,-.2),(x+byt(.1),y,h*.55),r,8)
    def gren(p,ri,l,ra,n):
        q=p+ri*l; m._stang('bark',p,q,ra,5)
        if n: [gren(q,(ri+Vector((byt(.75),byt(.75),rnd.uniform(-.05,.5)))).normalized(),l*.7,ra*.62,n-1) for _ in range(3)]
    gren(Vector((x,y,h*.5)),Vector((byt(.2),byt(.2),1)).normalized(),h*.24,r*.7,3)
def hus(m,x,y,b,d,h,mt,tak='tak',z=0,ljusa=0,rot=0,vita=True):
    m.lada(mt,x,y,z,b,d,h,0); m.skiva(tak,[(-b/2-.2,-.02),(0,b*.38),(b/2+.2,-.02),(b/2+.2,.12),(0,b*.38+.16),(-b/2-.2,.12)],d+.3,(x,y,z+h)); m.skiva(mt,[(-b/2,0),(b/2,0),(0,b*.36)],d-.02,(x,y,z+h))
    if vita: [m.lada('emalj',x+t*(b/2),y-d/2,z,.12,.06,h,0) for t in(-1,1)]
    n=max(1,int(b/1.4))
    for i in range(n):
        fx=x-b/2+(i+.5)*b/n; m.lada('emalj',fx,y-d/2-.02,z+h*.42,.62,.05,.78,0); m.lada('ljus_fonster' if i<ljusa else 'ruta_mork',fx,y-d/2-.05,z+h*.42+.06,.5,.02,.66,0); m.lada('emalj',fx,y-d/2-.065,z+h*.42+.06,.035,.02,.66,0)
def lyktstolpe(m,x,y,h=3.2): m.rulle('jarn',x,y,0,.07,.3,.05); m.stang('jarn',(x,y,.2),(x,y,h),.035); m.stang('jarn',(x,y,h),(x-.45,y,h+.18),.025); m.rulle('plat_gron',x-.45,y,h+.02,.2,.14,.06); m.klot('ljus_varm',x-.45,y,h+.02,.07)

# 1. Köket hemma
m=M('kok'); skal(m,'tapet_kok','linoleum','puts',2.1,2.9,2.45,(-.7,1.55,1.15,.95),None,'emalj')
for t in(-1,1):
    for i in range(3): m.lada('tyg_gul',-.7+t*(.5+i*.06),2.78-(i%2)*.03,1.0,.065,.05,1.1,.02)
m.lada('tyg_gul',-.7,2.77,1.9,1.35,.05,.2,.02); kruka(m,-.95,2.8,1.09,.07); kruka(m,-.45,2.8,1.09,.06)
for i in range(6): x=-1.82+i*.62; m.lada('lack_orange' if x<1.0 else 'emalj',x,2.6,.08,.6,.56,.78,.01); m.lada('massing',x+.2,2.3,.68,.03,.03,.03)
m.lada('svart',0,2.62,0,4.0,.5,.08,0); m.lada('plat_ljus',-.3,2.58,.86,3.2,.62,.035,.004); m.lada('jarn',-.7,2.56,.885,.5,.38,.015,.004); m.stang('stal',(-.7,2.8,.9),(-.7,2.8,1.05),.014); m.stang('stal',(-.7,2.8,1.05),(-.7,2.64,1.02),.012)
m.lada('emalj',1.28,2.58,.86,.6,.6,.04,.006); m.lada('emalj',1.28,2.84,.9,.6,.05,.16,.01); m.lada('svart',1.28,2.29,.25,.46,.02,.3,.01)
for a,b in((-.14,-.13),(.14,-.13),(-.14,.13),(.14,.13)): m.rulle('jarn',1.28+a,2.56+b,.9,.09,.012)
m.rulle('lack_rod',1.14,2.69,.915,.09,.14,.07); m.stang('bakelit',(1.05,2.69,1.12),(1.23,2.69,1.12),.012)
for i in range(3): x=.35+i*.56; m.lada('lack_orange',x,2.74,1.5,.54,.3,.62,.01); m.lada('massing',x-.18,2.58,1.56,.025,.025,.025)
m.lada('emalj',1.86,2.2,0,.0+.45,.6,1.6,.03); m.lada('stal',1.62,1.95,1.0,.02,.03,.3,.005)
bordt(m,'furu',1.25,.8,.74); m.lada('duk_rutig',0,.75,.741,.9,.62,.004,.001)
for i in range(7): m.lada('lack_rod',-.42+i*.14,.75,.7455,.028,.62,.001,0)
for i in range(5): m.lada('lack_rod',0,.47+i*.14,.7457,.9,.028,.001,0)
kopp(m,-.24,.55,.746); kopp(m,.2,.93,.746,'parm_bla'); m.rulle('lack_rod',.42,.72,.746,.05,.22,.045); m.rulle('emalj',.42,.72,.966,.036,.05,.03); m.rulle('tyg_brun',-.36,.86,.746,.12,.05,.15)
for i in range(5): m.klot('furu',-.36+c(i*1.3)*.06,.86+s_(i*1.3)*.06,.81,.042,(1.2,1,.7))
stolrygg(m,'furu'); m.lada('tra_morkt',-1.3,2.83,1.35,.0+.3,.03,.4); m.lada('papper',-1.3,2.81,1.38,.26,.006,.34,0); m.lada('lack_rod',-1.3,2.805,1.62,.26,.006,.09,0)
m.rulle('tyg_orange',.15,.78,1.98,.25,.18,.12,bev=.004); m.klot('ljus_varm',.15,.78,2.02,.045); m.stang('bakelit',(.15,.78,2.16),(.15,.78,2.45),.005)
m.lada('tra_morkt',-1.55,2.62,.9,.34,.14,.2,.015); m.lada('tyg_brun',-1.6,2.545,.93,.2,.01,.14,0); m.rulle('massing',-1.45,2.545,1.0,.02,.02,rot=(pi/2,0,0),mitt=True); m.spara()

# 2. Kontoret
m=M('kontor'); skal(m,'puts_gron','linoleum','puts',2.3,3.0,2.6,(-.75,1.6,1.6,1.15),'panel_gra','emalj')
for i in range(17): m.lada('emalj',-.75,2.93,1.06+i*.066,1.56,.045,.004,0,rot=(-.5,0,0))
m.stang('emalj',(-1.5,2.92,1.05),(-1.5,2.92,2.2),.004); m.stang('emalj',(0,2.92,1.05),(0,2.92,2.2),.004)
for i in range(3):
    x=.62+i*.5; m.lada('plat_gra',x,2.68,0,.47,.6,1.32,.01)
    for j in range(4): z=.04+j*.318; m.lada('plat_gra',x,2.372,z,.42,.02,.3,.008); m.lada('stal',x,2.355,z+.13,.13,.02,.018,.005); m.lada('papper',x,2.36,z+.2,.09,.006,.045,.001)
parmar(m,.42,1.05,2.72,1.32); parmar(m,1.3,1.85,2.72,1.32); kruka(m,1.14,2.62,1.32)
m.lada('tra_morkt',.95,2.97,1.78,.44,.03,.54); m.lada('papper',.95,2.95,1.82,.36,.01,.46,0); m.lada('parm_bla',.95,2.943,1.84,.2,.006,.2,0); m.klot('hud',.95,2.943,2.1,.055,(1,.12,1.2))
m.lada('tra_morkt',0,.8,.72,1.95,.9,.04,.008); m.lada('tra_morkt',0,.38,.1,1.85,.03,.62)
for t in(-1,1): m.lada('tra_morkt',t*.75,.84,0,.42,.8,.72)
m.lada('parm_gron',0,.62,.76,.62,.42,.006,.002); papper(m,0,.6,.768,3); tel(m,.66,.82,.76); m.lada('bakelit',-.7,.85,.76,.3,.24,.02); m.lada('bakelit',-.7,.85,.84,.3,.24,.02); papper(m,-.7,.85,.78,8); papper(m,-.7,.85,.86,5)
for t in(-1,1): m.lada('bakelit',-.7+t*.145,.95,.76,.01,.02,.1,0)
m.rulle('jarn',.38,.98,.76,.07,.02)
for i in range(5): a=i*1.256; m.stang('tra_morkt',(.38+.05*c(a),.98+.05*s_(a),.78),(.38+.055*c(a),.98+.055*s_(a),.87),.01)
kopp(m,-.36,.98,.76,'parm_gron'); stolrygg(m,'tyg_brun'); m.lada('ljus_neon',0,1.5,2.53,1.3,.14,.03,0); m.lada('emalj',0,1.5,2.56,1.4,.24,.05)
m.lada('kork',-2.26,1.4,1.2,.02,1.1,.8,0)
for i in range(8): m.lada('papper',-2.245,1.0+rnd.uniform(0,.8),1.25+rnd.uniform(0,.5),.004,.18,.22,0,rot=(byt(.1),0,0))
m.spara()

# 3. Skolan
m=M('skola'); skal(m,'puts_gul','golv','puts',3.3,3.7,3.0,None,'panel_gron',ph=1.0)
m.lada('furu',0,3.64,.95,3.0,.05,1.3); m.lada('griffel',0,3.61,1.0,2.88,.02,1.2,0); m.lada('furu',0,3.55,.93,2.9,.12,.03)
for r,(x0,n) in enumerate(((-1.25,9),(-1.25,6),(-1.25,8),(.35,5))):
    x=x0; z=1.95-(r%3)*.24
    for i in range(n): b=rnd.uniform(.06,.17); m.lada('krita',x+b/2,3.597,z+byt(.006),b,.003,rnd.uniform(.03,.07),0,rot=(0,byt(.05),0)); x+=b+.035
for i in range(3): m.rulle('krita',-.4+i*.3,3.53,.965,.008,.07,rot=(0,pi/2,0),mitt=True)
m.lada('emalj',2.35,3.62,1.15,1.05,.02,1.15,0); m.rulle('tra_morkt',2.35,3.6,2.32,.025,1.15,rot=(0,pi/2,0),mitt=True)
m.skiva('parm_gron',[(-.2,0),(.05,.05),(.12,.3),(.22,.55),(.12,.95),(-.05,1.0),(-.14,.6),(-.05,.35)],.006,(2.3,3.6,1.2)); m.skiva('parm_ockra',[(.24,.2),(.42,.3),(.4,.75),(.26,.6)],.006,(2.3,3.6,1.2)); m.skiva('parm_bla',[(-.42,.0),(-.26,.1),(-.22,.5),(-.4,.7)],.006,(2.3,3.6,1.2))
for i in range(14): m.lada(('lack_rod','lack_bla','lack_gul','parm_gron')[i%4],-2.2+i*.26,3.66,2.42,.2,.02,.24,.004)
for yy in(.2,1.9): m.lada('ljus_dag',-3.24,yy,1.05,.02,1.25,1.5,0); [m.lada('emalj',-3.21,yy+q*.62,1.0,.06,.06,1.6) for q in(-1,0,1)]; [m.lada('emalj',-3.21,yy,z,.06,1.3,.06) for z in(1.0,1.75,2.52)]
m.lada('furu',0,.78,.72,1.55,.78,.04,.008); m.lada('furu',0,.42,.12,1.45,.03,.6)
for t in(-1,1): m.lada('furu',t*.68,.8,0,.1,.7,.72)
m.rulle('tra_morkt',.52,.85,.76,.09,.03,.05); m.klot('lack_bla',.52,.85,.95,.14); m.stang('massing',(.52,.85,.79),(.52,.85,1.12),.008); [m.klot('parm_gron',.52+c(a)*.115,.85+s_(a)*.115,.95+byt(.06),.05,(1,1,.9)) for a in(3.6,4.4,5.4,2.4)]
for i,t in enumerate(('parm_rod','parm_bla','parm_gron')): m.lada(t,-.52,.85,.76+i*.032,.24,.18,.03,.004,rot=(0,0,byt(.2)))
m.klot('lack_rod',-.52,.84,.89,.038); papper(m,-.05,.62,.76,4); stolrygg(m,'furu')
for x,y in((-2.0,2.4),(2.0,2.3)): m.lada('furu',x,y,.66,1.0,.42,.03,.006); [m.stang('stal',(x+t*.42,y,0),(x+t*.42,y,.66),.016) for t in(-1,1)]
m.spara()

# 4. Kyrkan
m=M('kyrka'); B=3.6
m.lada('sten',0,3,-.1,2*B,10,.1,0); m.lada('puts_vit',0,7.05,0,2*B,.1,5.4,0); m.lada('puts_vit',0,3,5.4,2*B,10,.1,0)
for t in(-1,1):
    m.lada('puts_vit',t*(B+.05),3,0,.1,10,5.4,0)
    for yy in(1.6,4.6): 
        m.lada('ljus_dag',t*(B-.01),yy,1.7,.03,.9,1.9,0); m.rulle('ljus_dag',t*(B-.01),yy,3.6,.45,.03,rot=(0,pi/2,0),mitt=True,bev=0); [m.lada('jarn',t*(B-.035),yy+q*.3,1.7,.02,.02,2.2,0) for q in(-1,0,1)]; [m.lada('jarn',t*(B-.035),yy,z,.02,.9,.02,0) for z in(2.2,2.7,3.2)]
båge=[(-.75,0),(.75,0),(.75,1.7)]+[(.75*c(a*pi/12),1.7+.75*s_(a*pi/12)) for a in range(1,12)]+[(-.75,1.7)]; m.skiva('ljus_dag',båge,.03,(0,6.97,1.75)); m.lada('jarn',0,6.94,1.75,.04,.03,2.42,0); [m.lada('jarn',0,6.94,z,1.5,.03,.03,0) for z in(2.35,2.95,3.45)]
for i,t in enumerate(('glas_rod','glas_bla','glas_gul','glas_bla','glas_rod','glas_gul')): m.lada(t,(-.38,.38)[i%2],6.945,1.85+(i//2)*.6,.62,.02,.46,0)
m.lada('sten',0,5.9,0,4.2,2.0,.16); m.lada('puts_vit',0,6.3,.16,1.9,.7,.86); m.lada('tyg_vit',0,6.28,1.02,2.0,.78,.03); m.lada('lack_rod',0,5.9,.5,.5,.02,.52,0)
m.lada('massing',0,6.3,1.05,.05,.05,.62,.006); m.lada('massing',0,6.3,1.42,.34,.05,.05,.006)
for t in(-1,1): m.rulle('massing',t*.6,6.25,1.05,.06,.04); m.stang('massing',(t*.6,6.25,1.05),(t*.6,6.25,1.24),.014); m.rulle('emalj',t*.6,6.25,1.24,.022,.2); m.klot('ljus_varm',t*.6,6.25,1.47,.022,(1,1,1.7))
for y in(.72,1.86,2.9,3.9):   # bänkar; den första är den man lutar sig mot
    for x0,x1 in(((-2.6,2.6),) if y<2 else ((-3.3,-.6),(.6,3.3))):
        b=x1-x0; mx=(x0+x1)/2; m.lada('panel_gron',mx,y,.12,b,.05,.72,.006); m.lada('tra_morkt',mx,y-.03,.84,b,.14,.035,.008)
        for q in range(int(b/.8)+1): m.lada('tra_morkt',x0+q*b/int(b/.8),y-.028,.12,.05,.01,.7,.002)
        if y>1.5: m.lada('panel_gron',mx,y-.3,.42,b,.42,.04)
for i in range(4): m.lada(('lack_rod','parm_bla','svart','lack_rod')[i],(-.6,-.38,.4,1.1)[i],.69,.876,.12,.17,.035,.005,rot=(0,0,byt(.3)))
m.rulle('massing',0,3.6,3.1,.5,.03,.5,bev=.004); m.stang('massing',(0,3.6,3.1),(0,3.6,5.4),.012); m.klot('massing',0,3.6,3.0,.12)
for i in range(8): a=i*pi/4; m.rulle('emalj',.48*c(a),3.6+.48*s_(a),3.13,.018,.12); m.klot('ljus_varm',.48*c(a),3.6+.48*s_(a),3.28,.022,(1,1,1.6))
m.spara()

# 5. Fabriken
m=M('fabrik'); B,D=5.2,9.0
m.lada('betong',0,3.6,-.1,2*B,11,.1,0); m.lada('tegel',0,D,0,2*B,.12,6,0); [m.lada('tegel',t*B,3.6,0,.12,11,6,0) for t in(-1,1)]; m.lada('plat_gra',0,3.6,6,2*B,11,.1,0)
for y in(2.6,5.4,8.2):
    for t in(-1,1): m.lada('jarn',t*3.9,y,0,.1,.32,6,0); m.lada('jarn',t*3.9-.08,y,0,.03,.4,6,0); m.lada('jarn',t*3.9+.08,y,0,.03,.4,6,0)
    m.lada('jarn',0,y,4.9,8,.16,.4,0); [m.stang('jarn',(-3.9+i*.98,y,4.9 if i%2 else 5.6),(-2.92+i*.98,y,5.6 if i%2 else 4.9),.04,6) for i in range(8)]
for x,z,r,t in((-3.3,3.9,.16,'plat_gron'),(-2.9,4.25,.1,'lack_gul'),(3.4,3.6,.2,'plat_gra'),(2.9,4.3,.08,'plat_rod')): m.stang(t,(x,-1,z),(x,D,z),r,14)
m.lada('tegel',-.4,7.5,0,3.4,2.0,3.3,.02); m.lada('jarn',-.4,6.46,.7,1.9,.12,1.5,.02); m.lada('ljus_glod',-.4,6.38,.85,1.5,.04,1.05,0); m.lada('jarn',-.4,6.34,1.9,1.9,.14,.16,.01); m.rulle('tegel',-.4,7.6,3.3,.7,2.7,.5)
for i in range(6): m.lada('ljus_glod',-1.2+i*.32,6.0-i*.05,.02,.24,.5+byt(.2),.05,.01)
m.lada('plat_rod',2.5,5.6,0,1.3,1.6,1.5,.03); m.rulle('stal',2.5,4.72,1.0,.42,.1,rot=(pi/2,0,0),mitt=True); m.rulle('jarn',2.5,4.64,1.0,.09,.12,rot=(pi/2,0,0),mitt=True); m.lada('plat_gron',-3.0,4.4,0,1.0,1.1,1.9,.03); [m.rulle('emalj',-3.2+i*.32,3.83,1.4,.1,.03,rot=(pi/2,0,0),mitt=True) for i in range(2)]; m.lada('lack_gul',-3.0,3.84,.8,.6,.02,.3,0)
m.lada('lack_gul',0,4.2,5.1,7.6,.35,.35,.01); m.stang('jarn',(1.2,4.2,5.1),(1.2,4.2,3.3),.02); m.rulle('jarn',1.2,4.2,3.1,.09,.24); 
bordt(m,'plat_gra',1.7,.75,.75); m.lada('jarn',.55,.86,.75,.26,.2,.16,.02); m.stang('stal',(.55,.7,.86),(.55,.98,.86),.02)
m.klot('lack_gul',-.55,.85,.77,.14,(1,1.2,.95)); m.lada('lack_gul',-.55,.72,.79,.2,.12,.015,.006); m.lada('stal',.1,.93,.75,.26,.16,.12,.02); m.rulle('plat_rod',-.22,.96,.75,.045,.24); m.rulle('emalj',-.22,.96,.99,.036,.05); kopp(m,.2,.62,.75,'plat_gron')
for i in range(3): m.stang('stal',(-.35+i*.06,.55,.76),(-.28+i*.07,.72,.76),.009)
m.lada('lack_gul',2.0,8.9,3.4,1.6,.03,.55,.01); [m.lada('svart',1.45+i*.28,8.87,3.6,.16,.01,.16,0) for i in range(5)]; m.spara()

# 6. Kajen
m=M('hamn'); m.lada('sten',0,1.6,-.4,14,6.4,.4,0); [m.lada('sten',-6.6+i*1.1,4.72,-.02,1.06,.3,.1,.02) for i in range(13)]
for y in range(-1,5): m.lada('jarn',0,y*1.0,-.002,14,.02,.004,0)
for x in(-2.4,2.0): m.rulle('jarn',x,4.3,0,.14,.35,.1); m.rulle('jarn',x,4.3,.35,.17,.08,.17)
# fiskebåten
bx,by=.9,7.6; sk=[(-3,.1),(-2.7,-1.1),(2.6,-1.1),(3.5,.75),(2.9,.62),(1.2,.3),(-2.9,.25)]; m.skiva('batbla',sk,2.0,(bx,by,.1),bev=.05); m.skiva('emalj',[(-3,.2),(-2.9,.32),(1.2,.38),(2.9,.7),(3.5,.84),(3.5,.72),(1.2,.27),(-2.9,.22)],2.06,(bx,by,.1)); m.lada('furu',bx-.3,by,.32,5.0,1.7,.05,0)
m.lada('emalj',bx-1.3,by,.35,1.5,1.3,1.45,.03); m.lada('lack_rod',bx-1.3,by,1.8,1.7,1.5,.08,.02); [m.lada('ruta_mork',bx-1.75+i*.45,by-.66,1.1,.34,.02,.42,0) for i in range(3)]; m.lada('ljus_fonster',bx-1.3,by-.665,1.1,.34,.02,.42,0)
m.stang('furu',(bx+.6,by,.3),(bx+.6,by,4.1),.06); m.stang('furu',(bx+.6,by,1.4),(bx+2.6,by,3.0),.035); [m.stang('jarn',(bx+.6,by,4.05),(bx+q,by,.6),.008,5) for q in(3.2,-2.7)]; m.rulle('lack_rod',bx+.2,by-.5,.38,.2,.26); m.klot('lack_orange',bx-2.2,by-1.02,.2,.17); m.klot('lack_orange',bx+1.6,by-1.02,.15,.17)
hus(m,-6.4,7.4,4.6,5,2.7,'falurod',ljusa=1); hus(m,-10.8,9.5,3.4,5,2.4,'falurod'); m.lada('sten',-8,9.5,-1.2,9,9,1.2,0)
for x,y in((8.5,24),(14,30)): [m.lada('siluett',x+q,y,-1,.35,.35,9,0) for q in(-1.2,1.2)]; m.lada('siluett',x-1.2,y,8,8,.5,.45,0); m.lada('siluett',x,y,8,3,.7,1.1,0); m.stang('siluett',(x-3.8,y,8),(x-3.8,y,4.5),.05,4)
m.lada('siluett',-2,40,-1,70,2,2.6,0); [m.lada('siluett',-20+i*3.7+byt(1),38,-1,2.2,2,rnd.uniform(3,4.6),0) for i in range(11)]
lyktstolpe(m,2.9,3.6)
for i,(x,z,t) in enumerate(((-.42,0,'furu'),(.42,0,'lack_bla'),(-.38,.36,'lack_bla'),(.4,.36,'furu'))):   # fisklådor att luta sig mot
    m.lada(t,x,.78,z+.02,.76,.52,.04); [m.lada(t,x,.78+q*.25,z+.02,.76,.03,.33,.005) for q in(-1,1)]; [m.lada(t,x+q*.365,.78,z+.02,.03,.5,.33,.005) for q in(-1,1)]
for i in range(26): m.klot('fisk',rnd.uniform(.12,.68),rnd.uniform(.6,.96),.66+rnd.uniform(0,.05),.05,(2.2,.6,.45))
for i in range(60): a=rnd.uniform(0,6.28); m.stang('nat',(-.68+rnd.uniform(0,.6),.58+rnd.uniform(0,.4),.7+rnd.uniform(0,.06)),(-.68+rnd.uniform(0,.6),.58+rnd.uniform(0,.4),.7+rnd.uniform(0,.06)),.004,4)
for i in range(4): m.klot('lack_orange',-.6+i*.14,.62+byt(.06),.76,.035)
for i in range(3): m.rulle('furu',-2.9+i*.7,2.9+byt(.3),0,.27,.8,.27); [m.rulle('jarn',-2.9+i*.7,2.9,z,.275,.03) for z in(.2,.6)]
m.spara()

# 7. Gården
m=M('gard'); m.lada('gras',0,14,-.3,60,36,.3,0); m.lada('grus',.6,8,-.01,2.2,24,.02,0,rot=(0,0,.1))
hus(m,-4.6,11,6.2,7,3.0,'falurod'); m.lada('emalj',-4.6,7.46,0,2.1,.05,2.3,0); m.lada('falurod',-4.6,7.42,.08,1.9,.05,2.14,0); m.stang('emalj',(-5.5,7.38,.15),(-3.7,7.38,2.15),.05,4); m.stang('emalj',(-3.7,7.38,.15),(-5.5,7.38,2.15),.05,4)
hus(m,5.4,14,5.2,5,2.6,'puts_gul',ljusa=2); m.lada('tegel',4.6,14,4.2,.5,.5,.9,0)
for x,y,h in((2.5,10,4.6),(8.6,9,5.2),(-9.5,8,5.5)): trad(m,x,y,h)
for i in range(46): x=-28+i*1.25+byt(.4); h=rnd.uniform(3.4,6.2); m.rulle('skog',x,29+byt(1.5),-.2,1.25,h,.02,seg=7,bev=0)
for i in range(9): x=-4.4+i*1.1; m.lada('furu_gra',x,.92,0,.1,.09,1.02,.01)
for z in(.38,.78): m.lada('furu_gra',0,.86,z,9.6,.035,.13,.01,rot=(0,byt(.006),0))
for x,y,r in((-1.3,2.3,.3),(-1.9,2.7,.22),(1.5,2.6,.46)):
    for i in range(10): a=i*pi/5; m.klot('pumpa',x+c(a)*r*.42,y+s_(a)*r*.42,r*.72,r*.66,(.72,.72,1.05))
    m.stang('bark',(x,y,r*1.3),(x+.04,y,r*1.62),.03,6)
for x,y in((3.2,6.0),(3.9,6.5)): m.rulle('ho',x,y,.62,.62,1.1,rot=(pi/2,0,.3),mitt=True,seg=24)
m.rulle('jarn',1.9,1.6,0,.15,.32,.18); m.stang('furu_gra',(-1.0,1.3,0),(-1.16,1.05,1.25),.018); m.lada('jarn',-.98,1.33,0,.2,.03,.26,.01); m.spara()

# 8. Krogen
m=M('krog'); skal(m,'panel_gron','golv','plank_mork',2.5,2.75,2.5,None,None)
m.lada('tra_morkt',0,2.6,0,4.2,.3,.95); 
for z in(1.0,1.42,1.84): m.lada('tra_morkt',0,2.6,z,3.6,.26,.03)
for t in(-1,0,1): m.lada('tra_morkt',t*1.8 if t else 0,2.6,1.0,.05,.27,1.25)
m.lada('spegel',0,2.73,1.05,3.55,.01,1.1,0)
for z in(1.03,1.45,1.87):
    x=-1.68
    while x<1.7:
        r=rnd.uniform(.03,.043); h=rnd.uniform(.17,.24); t=rnd.choice(('flask_gron','flask_brun','flask_gron','flask_vit','parm_rod'))
        if abs(x)>.06: m.rulle(t,x,2.58,z,r,h,r,seg=14); m.rulle(t,x,2.58,z+h,r*.95,.04,.013,seg=12,bev=0); m.rulle(t,x,2.58,z+h+.04,.013,.05,seg=10,bev=0); m.rulle('papper',x,2.58,z+h*.3,r+.0015,h*.38,seg=14,bev=0)
        x+=r*2+rnd.uniform(.012,.05)
m.lada('tra_morkt',0,.76,.0,4.8,.5,.74); m.lada('tra_morkt',0,.74,.74,5.0,.66,.05,.015); m.stang('massing',(-2.4,.36,.2),(2.4,.36,.2),.022); [m.lada('panel_gron',-2.1+i*.7,.5,.12,.56,.02,.5,.01) for i in range(7)]
for x in(.62,.76): m.lada('massing',x,.92,.79,.05,.05,.3,.01); m.lada('bakelit',x,.87,1.09,.03,.03,.13,.01)
m.lada('massing',.69,.88,.98,.3,.05,.05,.01); m.lada('jarn',.69,.72,.79,.36,.2,.01,.003)
for x,y in((-.35,.66),(.3,.64)): m.rulle('ol',x,y,.79,.036,.13,.04); m.rulle('emalj',x,y,.92,.041,.025,.041)
m.rulle('parm_ockra',-.62,.8,.79,.07,.028,.08); m.lada('tyg_vit',-.12,.95,.79,.3,.18,.012,.004,rot=(0,0,.3))
for x in(-1.1,0,1.1): m.stang('massing',(x,1.1,2.5),(x,1.1,1.98),.008); m.rulle('flask_gron',x,1.1,1.84,.17,.14,.06,bev=.004); m.klot('ljus_varm',x,1.1,1.86,.04)
m.lada('tra_morkt',-2.44,1.5,1.2,.03,.7,.5); m.lada('parm_ockra',-2.42,1.5,1.24,.01,.62,.42,0); m.rulle('svart',2.42,1.6,1.55,.24,.04,rot=(0,pi/2,0),mitt=True); m.rulle('parm_ockra',2.395,1.6,1.55,.17,.02,rot=(0,pi/2,0),mitt=True); m.rulle('lack_rod',2.38,1.6,1.55,.06,.02,rot=(0,pi/2,0),mitt=True); m.spara()

# 9. Vaktrummet vid havet
m=M('vakt'); B,D=2.4,2.7; m.lada('golv',0,.5,-.1,5,4.6,.1,0); m.lada('plank_vit',0,.5,2.45,5,4.6,.08,0); [m.lada('plank_vit',t*B,.5,0,.1,4.6,2.45,0) for t in(-1,1)]; m.lada('plank_vit',0,D,0,4.8,.1,.98,0); m.lada('plank_vit',0,D,2.12,4.8,.1,.35,0)
for x in(-2.35,-.8,.8,2.35): m.lada('emalj',x,D-.02,.95,.09,.14,1.2)
m.lada('emalj',0,D-.06,.95,4.8,.26,.04); m.lada('emalj',0,D-.02,2.1,4.8,.12,.06); m.lada('glas',0,D,.98,4.7,.006,1.12,0)
m.lada('siluett',0,60,-7,130,2,7.6,0); m.skiva('siluett',[(-5,0),(-3.6,1.1),(-.8,1.8),(2.2,1.3),(5,0)],3,(-8.2,40,0.4)); m.rulle('emalj',-8.6,40,2,.75,5.2,.5); m.rulle('lack_rod',-8.6,40,3.6,.67,1.1,.61); m.rulle('jarn',-8.6,40,7.2,.75,.12); m.rulle('ljus_varm',-8.6,40,7.3,.42,.75,.42); m.rulle('lack_rod',-8.6,40,8.05,.62,.55,.04)
bordt(m,'tra_morkt',1.8,.85,.75); m.lada('sjokort',0,.72,.752,.95,.62,.003,0); m.skiva('parm_ockra',[(-.45,-.3),(-.1,-.3),(-.2,-.05),(-.33,.08),(-.45,.02)],.004,(0,.72,.762),rot=(-pi/2,0,0)); [m.stang('lack_rod',(-.2+i*.16,.6+i*.05,.765),(-.08+i*.16,.65+i*.04,.765),.0025,4) for i in range(3)]
m.stang('massing',(.18,.62,.77),(.28,.8,.78),.004); m.stang('massing',(.18,.62,.77),(.34,.72,.78),.004); m.lada('furu',-.2,.98,.756,.5,.05,.008,.001,rot=(0,0,.12))
m.lada('plat_gra',.72,1.0,.75,.36,.26,.34,.015); [m.rulle('ljus_radio',.63+i*.17,.865,1.0,.055,.01,rot=(pi/2,0,0),mitt=True) for i in range(2)]; [m.rulle('bakelit',.6+i*.08,.86,.85,.02,.03,rot=(pi/2,0,0),mitt=True) for i in range(4)]; m.lada('bakelit',.45,.8,.75,.07,.11,.05,.02)
for t in(-1,1): m.rulle('bakelit',-.66+t*.05,.78,.79,.036,.2,.044,rot=(pi/2,0,.25),mitt=True)
kopp(m,-.42,.98,.75,'lack_bla'); stolrygg(m,'tyg_brun',y=1.72); m.rulle('massing',1.62,D-.09,1.65,.13,.05,rot=(pi/2,0,0),mitt=True); m.rulle('emalj',1.62,D-.12,1.65,.11,.01,rot=(pi/2,0,0),mitt=True); m.stang('svart',(1.62,D-.13,1.65),(1.69,D-.13,1.72),.004)
m.lada('lack_gul',-2.33,1.7,1.0,.06,.5,.9,.03); m.stang('massing',(0,1.0,2.45),(0,1.0,2.12),.008); m.rulle('massing',0,1.0,1.98,.14,.14,.05); m.klot('ljus_varm',0,1.0,1.99,.045); m.spara()

# 10. Butiken
m=M('butik'); skal(m,'puts_gul','linoleum','puts',2.6,2.9,2.7,None,None)
for k in range(4):
    z=.42+k*.46; m.lada('emalj',0,2.7,z,5.0,.36,.03)
    x=-2.4
    while x<2.35:
        t=rnd.choice(('lack_rod','lack_gul','lack_bla','parm_gron','emalj','lack_orange','parm_ockra')); n=rnd.randint(2,5)
        if rnd.random()<.5: r=rnd.uniform(.038,.055); h=rnd.uniform(.11,.2); [ (m.rulle(t,x+r+i*r*2.05,2.62,z+.03,r,h,seg=14), m.rulle('emalj',x+r+i*r*2.05,2.62,z+.03+h*.35,r+.0015,h*.3,seg=14,bev=0)) for i in range(n)]; x+=n*r*2.05+.05
        else: b=rnd.uniform(.08,.14); h=rnd.uniform(.16,.3); [ (m.lada(t,x+b/2+i*b*1.03,2.62,z+.03,b,.12,h,.003), m.lada('papper',x+b/2+i*b*1.03,2.558,z+.03+h*.45,b*.7,.004,h*.25,0)) for i in range(n)]; x+=n*b*1.03+.05
for t in(-1,0,1): m.lada('emalj',t*2.45,2.7,0,.05,.36,2.3)
m.lada('lack_rod',0,2.52,2.28,5.0,.04,.3,.01); [m.lada('emalj',-1.1+i*.24,2.49,2.35,.15,.01,.16,0) for i in range(10)]
m.lada('emalj',0,.8,0,3.6,.6,.72,.01); m.lada('lack_bla',0,.49,.1,3.6,.02,.16,0); m.lada('plat_ljus',0,.78,.72,3.7,.7,.04,.008)
m.lada('plat_gron',.72,.88,.76,.4,.36,.2,.04); m.lada('plat_gron',.72,.98,.94,.36,.16,.16,.03); m.lada('ljus_radio',.72,.895,1.0,.2,.01,.06,0); [m.rulle('emalj',.6+(i%4)*.08,.72,.955-(i//4)*.03,.014,.02,seg=10) for i in range(8)]
m.lada('emalj',-.68,.86,.76,.26,.26,.1,.02); m.rulle('stal',-.68,.86,.88,.17,.02,.19); m.rulle('emalj',-.68,.98,1.05,.13,.05,rot=(pi/2,0,0),mitt=True); m.lada('lack_rod',-.66,.952,1.05,.008,.004,.09,0,rot=(0,.6,0)); papper(m,.12,.72,.76,3); 
for i in range(9): m.klot('lack_rod' if i%3 else 'blad',-1.35+(i%3)*.09,.68+(i//3)*.09,.81,.045)
m.lada('furu',-1.26,.77,.76,.36,.34,.06,.005)
for x in(-1.2,1.2): m.lada('ljus_neon',x,1.5,2.63,1.0,.12,.03,0)
m.spara()

# 11. Sjukrummet
m=M('klinik'); skal(m,'puts_vit','linoleum','puts_vit',2.3,2.9,2.6,(-1.0,1.6,1.1,1.2),'kakel','emalj',ph=1.25)
for i in range(19): m.lada('fog',-2.28+i*.25,2.873,0,.006,.004,.98 if -1.65<-2.28+i*.25<-.35 else 1.25,0)
for z in(.25,.5,.75,1.0): m.lada('fog',0,2.873,z,4.6,.004,.006,0)
m.lada('emalj',.75,2.72,.75,.9,.32,1.25,.02); m.lada('glas_matt',.75,2.55,.82,.8,.01,1.1,0); m.lada('emalj',.75,2.545,.8,.04,.02,1.15,0)
for z in(.9,1.25,1.6): [m.rulle(rnd.choice(('flask_brun','flask_vit','lack_bla','flask_gron')),.42+i*.09,2.66,z,.03,rnd.uniform(.1,.17),seg=12) for i in range(8)]
m.lada('emalj',1.72,2.85,1.25,.5,.02,.8,0)
for r,(n,q) in enumerate(((1,.13),(2,.09),(3,.065),(4,.045),(5,.032))):
    for i in range(n): x=1.72+(i-(n-1)/2)*q*1.35; z=1.86-sum((.16,.125,.1,.08,.07)[:r]); m.lada('svart',x-q*.35,2.835,z,q*.2,.004,q,0); [m.lada('svart',x,2.835,z+k*q*.4,q*.75,.004,q*.2,0) for k in range(3)]
m.stang('stal',(-2.2,1.9,2.1),(-.9,1.9,2.1),.012); [m.lada('tyg_ljusgron',-2.1+i*.09,1.9+(i%2)*.035,.35,.1,.04,1.75,.02) for i in range(11)]
bordt(m,'emalj',1.5,.75,.75); papper(m,-.05,.62,.752,4); tel(m,.58,.82,.75,'emalj'); m.lada('lack_rod',-.52,.8,.75,.26,.19,.05,.01); m.lada('papper',-.52,.8,.802,.16,.12,.002,0); m.rulle('stal',.25,.95,.75,.06,.11); [m.stang('stal',(.25,.95,.8),(.25+byt(.05),.95+byt(.04),.95),.005) for _ in range(4)]
for i in range(20): a=i/19*pi; m.klot('bakelit',-.28+.09*c(a*2),.92+.05*s_(a*2.6),.757,.008)
stolrygg(m,'emalj'); m.lada('lack_rod',-.05,2.86,2.0,.08,.02,.28,0); m.lada('lack_rod',-.05,2.86,2.1,.28,.02,.08,0); m.lada('ljus_neon',0,1.4,2.55,1.3,.14,.03,0); m.spara()

# 12. Gatan i kvällsregn
m=M('gata'); m.lada('asfalt',0,8,-.1,18,24,.1,0)
for y in range(-2,20): 
    for x in range(-9,9): m.lada('gatsten',x*.52+.26*(y%2),2.1+y*.5,-.03,.5,.48,.035+byt(.006),.012) if -3<x*.52<3.2 and y<11 else None
for x,b,h,t,l in((-6.2,4.2,5.2,'tegel',2),(-6.4,4.6,6.3,'puts_gul',1),(6.3,4.4,5.8,'puts_gron',2),(6.2,4.2,5.0,'tegel',1)):
    y=5.4 if (t=='tegel')==(x<0) else 10.6; m.lada(t,x,y,0,b,5.0,h,0); m.lada('tak',x,y,h,b+.4,5.4,.35,.02); q=-1 if x>0 else 1; fx=x+q*(b/2)
    for r in range(3):
        for i in range(3): z=.9+r*1.6; m.lada('emalj',fx,y-1.6+i*1.6,z,.06,.85,1.1,0) if z+1<h else None; m.lada('ljus_fonster' if (i+r)%3==l%3 else 'ruta_mork',fx+q*.03,y-1.6+i*1.6,z+.06,.03,.72,.98,0) if z+1<h else None
m.lada('tegel',0,17,0,9,3,5.5,0); [m.lada('ljus_fonster' if i in(1,6) else 'ruta_mork',-3+(i%4)*2,15.45,1.2+(i//4)*1.9,.8,.05,1.1,0) for i in range(8)]; m.skiva('tak',[(-4.8,0),(4.8,0),(0,2.6)],3.2,(0,17,5.5)); m.rulle('tegel',5.6,24,0,1.1,13,.75)
lyktstolpe(m,1.75,3.1,3.0); lyktstolpe(m,-2.6,9.0,3.0)
# en parkerad bil
kx,ky=-1.75,4.6; pr=[(-2.1,.3),(2.1,.3),(2.15,.75),(1.15,.9),(.65,1.36),(-.85,1.38),(-1.5,.92),(-2.12,.85)]
m.skiva('lack_bla',pr,1.55,(kx,ky,0),(0,0,1.25),.05); m.skiva('ruta_mork',[(-1.3,.95),(-.8,1.3),(.58,1.29),(.98,.95)],1.57,(kx,ky,0),(0,0,1.25))
for a in(-1.25,1.25):
    for t in(-1,1): px,py=a,t*.74; X=kx+px*c(1.25)-py*s_(1.25); Y=ky+px*s_(1.25)+py*c(1.25); m.rulle('svart',X,Y,.31,.31,.17,rot=(pi/2,0,1.25),mitt=True); m.rulle('stal',X,Y,.31,.17,.19,rot=(pi/2,0,1.25),mitt=True)
for t in(-1,1): px,py=-2.12,t*.55; m.klot('ljus_varm',kx+px*c(1.25)-py*s_(1.25),ky+px*s_(1.25)+py*c(1.25),.66,.075)
for i in range(9): m.lada('sten',-2.4+i*.6,.85,0,.58,.34,.36,.03,rot=(0,0,byt(.02))); m.lada('sten',-2.1+i*.6,.85,.36,.58,.32,.32,.03,rot=(0,0,byt(.02)))
m.lada('sten',0,.85,.68,5.6,.46,.08,.02); m.lada('tidning',-.5,.8,.76,.29,.2,.02,.003,rot=(0,0,.3)); kopp(m,.42,.84,.76,'emalj')
m.rulle('plat_gron',2.5,3.9,0,.27,.85); m.rulle('plat_gron',2.5,3.9,.85,.29,.07,.24); m.spara()

# 13. Biblioteket
m=M('bibliotek'); skal(m,'puts_gul','golv','puts',2.9,4.6,3.0,(0,1.75,1.3,1.5),None,'tra_morkt')
def hyllrad(x0,x1,y,n=6,djup=.28):
    for t in(x0,x1): m.lada('tra_morkt',t,y,0,.04,djup+.02,2.35)
    m.lada('tra_morkt',(x0+x1)/2,y+djup/2,0,x1-x0,.02,2.35,0)
    for i in range(n+1): m.lada('tra_morkt',(x0+x1)/2,y,.03+i*.37,x1-x0,djup,.03)
    for i in range(n): parmar(m,x0+.03,x1-.03-rnd.choice((0,.1,.22)),y-.02,.06+i*.37,.3,0)
hyllrad(-2.85,-.8,4.4); hyllrad(.8,2.85,4.4)
for x in(-2.1,2.1): hyllrad(x-.62,x+.62,2.9)
m.lada('emalj',2.1,2.74,2.42,.7,.02,.16,.004); m.lada('emalj',-2.1,2.74,2.42,.7,.02,.16,.004); [m.lada('svart',x-.18+i*.12,2.725,2.47,.07,.004,.06,0) for x in(-2.1,2.1) for i in range(4)]
m.lada('tra_morkt',0,.78,.1,2.3,.6,.62,.01); m.lada('tra_morkt',0,.76,.72,2.45,.75,.045,.01)
for i,t in enumerate(('parm_rod','parm_bla','parm_ockra','parm_gron','parm_rod')): m.lada(t,-.68,.8,.768+i*.036,.17,.24,.033,.004,rot=(0,0,byt(.16)))
m.lada('furu',.62,.86,.766,.42,.24,.13,.01); [m.lada('papper',.62,.77+i*.012,.79,.36,.004,.13,0) for i in range(14)]
m.lada('parm_rod',-.02,.62,.767,.2,.27,.03,.004); m.lada('bakelit',.26,.62,.767,.11,.08,.05,.01); m.rulle('massing',-.98,.86,.766,.08,.02); m.stang('massing',(-.98,.86,.78),(-.98,.86,1.12),.01); m.rulle('flask_gron',-.98,.82,1.1,.13,.09,.07,rot=(-.2,0,0)); m.klot('ljus_varm',-.98,.8,1.11,.032)
stolrygg(m,'tyg_brun',y=1.72); kruka(m,.45,4.42,1.02,.09); m.spara()

# 14. Ishallen
m=M('ishall'); m.lada('is',0,12,-.06,24,24,.06,0); m.lada('betong',0,-.6,-.02,24,2.6,.1,0); m.lada('plat_gra',0,26,0,30,.2,8,0); [m.lada('plank_mork',t*13,12,0,.2,30,8,0) for t in(-1,1)]; m.lada('plank_mork',0,12,8,30,30,.2,0)
for y in(4,9,14,19): 
    m.lada('furu_gra',0,y,6.6,26,.3,.5,0)
    for x in(-6,0,6): m.lada('ljus_neon',x,y+1.5,6.3,1.6,.2,.06,0); m.lada('jarn',x,y+1.5,6.37,1.8,.4,.1,0); m.stang('jarn',(x,y+1.5,6.4),(x,y+1.5,8),.02,4)
for y in(.8,24): m.lada('emalj',0,y,.05,24,.09,.68,.01); m.lada('lack_rod',0,y,.72,24,.12,.05,.01); m.lada('lack_gul',0,y-.05,.05,24,.02,.14,0)
[m.lada('emalj',t*12,12,.05,.09,24,.9,0) for t in(-1,1)]; m.lada('lack_rod',0,13,.0,24,.3,.006,0); [m.lada('lack_bla',0,y,.0,24,.3,.006,0) for y in(8,18)]; m.rulle('lack_bla',0,13,.0,2.0,.005,seg=48,bev=0); m.rulle('is',0,13,.002,1.88,.006,seg=48,bev=0)
for t in(-1,1): m.stang('lack_rod',(t*.9,21,0),(t*.9,21,1.2),.04)
m.stang('lack_rod',(-.9,21,1.2),(.9,21,1.2),.04); [m.stang('emalj',(-.9+i*.2,21.1,1.2),(-.9+i*.2,21.8,0),.006,4) for i in range(10)]
for r in range(4): m.lada('furu',0,24.6+r*.45,.7+r*.5,22,.4,.06,0); m.lada('betong',0,24.6+r*.45,0,22,.45,.7+r*.5,0)
m.lada('svart',0,25.85,4.2,3.6,.1,1.5,.02); m.lada('ljus_radio',-1,25.78,4.6,.5,.02,.7,0); m.lada('ljus_radio',1,25.78,4.6,.5,.02,.7,0); [m.lada(('lack_rod','lack_gul','lack_bla')[i%3],-9+i*3.6,25.86,3.2,2.4,.04,.8,0) for i in (0,1,4,5)]
m.lada('plank',.62,.72,.772,.05,.9,.03,.005,rot=(0,0,.9)); m.lada('plank',.27,.98,.772,.09,.3,.03,.005,rot=(0,0,1.7)); m.rulle('svart',-.3,.79,.772,.038,.025); m.lada('bakelit',-.62,.8,.77,.2,.12,.05,.02); kopp(m,-.45,.79,.77,'lack_bla')
m.spara()
print(json.dumps({k:v['trianglar'] for k,v in STORLEK.items()}))
