"""Bygger alla modeller i Blender (modulen bpy) och skriver Raw/Models/*.glb och Content/Data/layout.json.
   pip install bpy ; python3 Tools/bygg_modeller.py
   Mått i meter. x åt höger, y bort från spelaren, z uppåt. Varje modell har sin nollpunkt i golvnivå eller på undersidan."""
import bpy, bmesh, math, json, os, random
from mathutils import Vector, Matrix
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); MAT=json.load(open(R+'/../3d/data/materials.json')); UT='/tmp/pop-modeller/'; os.makedirs(UT,exist_ok=True)
rnd=random.Random(74); pi=math.pi
def mat(n):
    if n not in MAT: raise KeyError(n)
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); h=MAT[n]['farg']; m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    if b: b.inputs['Base Color'].default_value=[(int(h[i:i+2],16)/255)**2.2 for i in(1,3,5)]+[1]; b.inputs['Roughness'].default_value=MAT[n]['rough']
    return m
class M:
    def __init__(s,namn): bpy.ops.wm.read_factory_settings(use_empty=True); s.namn=namn; s.o=[]
    def _in(s,bm,m,pos,rot,bev,seg=2,slat=False):
        if bev: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>.5],offset=bev,segments=seg,affect='EDGES',profile=.6,clamp_overlap=True)
        T=Matrix.Translation(pos)@(Matrix.Rotation(rot[2],4,'Z')@Matrix.Rotation(rot[1],4,'Y')@Matrix.Rotation(rot[0],4,'X'))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); rep=MAT[m]['rep']; uv=bm.loops.layers.uv.new('UVMap')
        off=(rnd.random(),rnd.random())
        for f in bm.faces:                       # lådprojektion i verklig skala; ådringen följer delens längsta sida
            n=f.normal; a=max(range(3),key=lambda i:abs(n[i])); f.smooth=slat
            d=[max(v.co[i] for v in bm.verts)-min(v.co[i] for v in bm.verts) for i in range(3)]; ax=[i for i in range(3) if i!=a]
            if d[ax[0]]>d[ax[1]]: ax=ax[::-1]
            for l in f.loops: l[uv].uv=(l.vert.co[ax[0]]*rep+off[0],l.vert.co[ax[1]]*rep+off[1])
        bm.transform(T); me=bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); me.materials.append(mat(m)); o=bpy.data.objects.new('m',me); bpy.context.collection.objects.link(o); s.o.append(o); return s
    def lada(s,m,x,y,z,b,d,h,bev=.006,rot=(0,0,0)):   # z = undersidan
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(b,d,h),verts=bm.verts); return s._in(bm,m,(x,y,z+h/2),rot,min(bev,min(b,d,h)*.35))
    def rulle(s,m,x,y,z,r,h,r2=None,rot=(0,0,0),bev=.003,seg=28,mitt=False):
        bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h); return s._in(bm,m,(x,y,z if mitt else z+h/2),rot,min(bev,h*.3,r*.3),2,True)
    def klot(s,m,x,y,z,r,skala=(1,1,1)):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=r); bmesh.ops.scale(bm,vec=skala,verts=bm.verts); return s._in(bm,m,(x,y,z),(0,0,0),0,1,True)
    def stang(s,m,a,b,r,seg=12):
        a,b=Vector(a),Vector(b); d=b-a; q=d.to_track_quat('Z','Y').to_euler(); return s.rulle(m,*((a+b)/2),r,d.length,rot=tuple(q),bev=0,seg=seg,mitt=True) if abs(q[2])<1e-6 else s._stang(m,a,b,r,seg)
    def _stang(s,m,a,b,r,seg):
        bm=bmesh.new(); d=b-a; bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=d.length); bm.transform(d.to_track_quat('Z','Y').to_matrix().to_4x4()); return s._in(bm,m,tuple((a+b)/2),(0,0,0),0,1,True)
    def skiva(s,m,punkter,tjock,pos=(0,0,0),rot=(0,0,0),bev=0):  # platt form i xz-planet, tjocklek i y
        bm=bmesh.new(); v=[bm.verts.new((px,-tjock/2,pz)) for px,pz in punkter]; f=bm.faces.new(v); e=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,tjock,0),verts=[g for g in e['geom'] if isinstance(g,bmesh.types.BMVert)]); return s._in(bm,m,pos,rot,bev)
    def spara(s):
        for o in s.o: o.select_set(True)
        bpy.context.view_layer.objects.active=s.o[0]; bpy.ops.object.join(); o=bpy.context.view_layer.objects.active; o.name=o.data.name=s.namn
        bpy.ops.export_scene.gltf(filepath=UT+s.namn+'.glb',export_format='GLB',export_yup=True,export_apply=True,export_materials='EXPORT',export_image_format='NONE',export_animations=False,export_normals=True,export_tangents=False)
        c=[Vector(v) for v in o.bound_box]; STORLEK[s.namn]=dict(min=[round(min(v[i] for v in c),3) for i in range(3)],max=[round(max(v[i] for v in c),3) for i in range(3)],trianglar=sum(len(p.vertices)-2 for p in o.data.polygons)); return s
STORLEK={}
def byt(b,d=None): return rnd.uniform(-b,b)

# ---------- Rummen ----------
def vagg_med_fonster(m,mt,x0,x1,y,h,f,tj=.12,list_=None):   # vägg i xz-planet med hål f=(x,z,b,h)
    a,b,fb,fh=f; m.lada(mt,(x0+a-fb/2)/2,y+tj/2,0,a-fb/2-x0,tj,h,0); m.lada(mt,(x1+a+fb/2)/2,y+tj/2,0,x1-a-fb/2,tj,h,0); m.lada(mt,a,y+tj/2,0,fb,tj,b-fh/2,0); m.lada(mt,a,y+tj/2,b+fh/2,fb,tj,h-b-fh/2,0)
def fonster(m,x,y,z,b,h,karm='emalj'):
    for sx in(-1,0,1): m.lada(karm,x+sx*(b/2-.025),y,z-h/2,.055 if sx else .035,.08,h)
    for sz in(-1,.35,1): m.lada(karm,x,y,z+sz*(h/2-.025)-.025,b,.08,.05)
    m.lada(karm,x,y-.07,z-h/2-.05,b+.14,.24,.035); m.lada('glas',x,y+.01,z-h/2,b-.04,.006,h-.04,0)
m=M('rum_redaktion'); B,D,H=3.1,4.3,2.75
m.lada('linoleum',0,1.4,-.1,2*B+.3,2*D-2.6,.1,0); m.lada('puts',0,1.4,H,2*B+.3,2*D-2.6,.1,0); vagg_med_fonster(m,'tapet',-B,B,D,H,(-1.35,1.62,1.75,1.25)); fonster(m,-1.35,D+.02,1.62,1.75,1.25)
for s in(-1,1): m.lada('tapet',s*(B+.06),1.4,0,.12,2*D-2.6,H,0); m.lada('tra_morkt',s*(B-.012),1.4,0,.024,2*D-2.6,.95,.004); m.lada('tra_morkt',s*(B-.03),1.4,.95,.06,2*D-2.6,.05)
m.lada('tapet',0,-1.6,0,2*B,.12,H,0)
for a,b in((-B,-2.3),(-.4,B)): m.lada('tra_morkt',(a+b)/2,D-.012,0,b-a,.024,.95,.004)
m.lada('tra_morkt',-1.35,D-.012,0,1.95,.024,.93,.004); m.lada('tra_morkt',0,D-.03,.95,2*B,.06,.05)
m.lada('tra_morkt',1.75,D-.03,0,1.02,.09,2.12); m.lada('glas_matt',1.75,D-.085,1.02,.7,.02,.86,0); m.lada('tra_morkt',1.75,D-.085,.15,.7,.03,.7); m.klot('massing',2.14,D-.12,1.0,.035)
for i in range(9): m.lada('emalj',-1.95+i*.15,D-.12,.14,.09,.11,.6,.03)   # element under fönstret
m.stang('emalj',(-2.05,D-.12,.2),(-.65,D-.12,.2),.018); m.spara()

m=M('rum_sagverk'); B,D,H=4,6.2,3.5
m.lada('plank_mork',0,2.2,-.1,2*B,9,.1,0); vagg_med_fonster(m,'plank_mork',-B,B,D,H,(1.7,1.95,1.5,1.0)); fonster(m,1.7,D+.02,1.95,1.5,1.0,'plank')
for s in(-1,1):
    m.lada('plank_mork',s*(B+.05),2.2,0,.1,9,H,0)
    for i in range(5): m.lada('plank',s*(B-.08),-1.4+i*1.85,0,.16,.16,H,.01)
m.lada('plank_mork',0,-2.2,0,2*B,.1,H,0); m.lada('plank_mork',0,2.2,H,2*B,9,.08,0)
for i in range(5):
    y=-1.4+i*1.85; m.lada('plank',0,y,H-.3,2*B,.15,.22,.01)
    for s in(-1,1): m.stang('plank',(s*(B-.1),y,H-1.1),(s*(B-1.0),y,H-.25),.06,6)
for i in range(26): m.klot('span',rnd.uniform(-3.4,3.4),rnd.uniform(1.6,5.6),-.03,rnd.uniform(.1,.42),(1.3,1,.24))
m.spara()

m=M('rum_kafe'); B,D,H=2.6,3.4,2.6
m.lada('linoleum',0,1,-.1,2*B,5.2,.1,0); m.lada('puts',0,1,H,2*B,5.2,.1,0); vagg_med_fonster(m,'tapet',-B,B,D,H,(-.85,1.5,1.7,1.25)); fonster(m,-.85,D+.02,1.5,1.7,1.25)
for s in(-1,1): m.lada('tapet',s*(B+.05),1,0,.1,5.2,H,0); m.lada('tra_morkt',s*(B-.02),1,.86,.05,5.2,.05)
m.lada('tapet',0,-1.55,0,2*B,.1,H,0); m.lada('tra_morkt',0,D-.03,0,2*B,.05,.1)
for s in(-1,1):
    for i in range(5): m.lada('tyg_orange',-.85+s*(.78+i*.055),D-.12-(i%2)*.03,.72,.06,.05,1.55,.02)   # gardiner
m.stang('massing',(-2.05,D-.13,2.28),(.35,D-.13,2.28),.014); m.spara()

# Staden utanför fönstret, i tre lager
m=M('stad'); 
for lager,(y,hj,n) in enumerate(((0,1.5,9),(5,2.6,10),(11,3.6,12))):
    x=-9-lager*3
    for i in range(n):
        b=rnd.uniform(1.6,2.9); h=hj*rnd.uniform(.75,1.35); m.lada('siluett',x+b/2,y,-2,b,1.4,2+h,0); m.skiva('siluett',[(-b/2-.12,0),(b/2+.12,0),(0,b*.42)],1.4,(x+b/2,y,h))
        if rnd.random()<.6: m.lada('siluett',x+b*.72,y,h,.24,.3,b*.42+.15,0)
        for _ in range(rnd.randint(0,3)): m.lada('ljus_fonster',x+rnd.uniform(.3,b-.3),y-.71,rnd.uniform(.2,max(.3,h-.6)),.2,.02,.3,0)
        x+=b+rnd.uniform(-.1,.7)
m.lada('siluett',2.4,8,-2,1.5,1.5,7.2,0); m.rulle('siluett',2.4,8,5.2,1.05,4.2,.02,seg=4,rot=(0,0,pi/4),bev=0); m.lada('siluett',4.4,8,-2,3.4,1.8,4.6,0); m.spara()

# ---------- Möbler och saker ----------
def bord(namn,b,d,h,lador=0,skiva='tra_morkt'):
    m=M(namn); m.lada(skiva,0,0,h-.04,b,d,.04,.008)
    if lador:
        for s in(-1,1):
            x=s*(b/2-.24); m.lada(skiva,x,0,.06,.42,d-.08,h-.1); m.lada('svart',x,0,0,.36,d-.16,.06,0)
            for i in range(lador): z=.1+i*(h-.17)/lador; m.lada(skiva,x,-d/2+.032,z,.37,.03,(h-.2)/lador-.012); m.lada('massing',x,-d/2+.008,z+(h-.2)/lador/2-.01,.11,.018,.018,.004)
        m.lada(skiva,0,d/2-.06,.2,b-.8,.02,h-.24)
    else:
        for sx in(-1,1):
            for sy in(-1,1): m.lada(skiva,sx*(b/2-.06),sy*(d/2-.06),0,.055,.055,h-.04)
        m.lada(skiva,0,0,h-.11,b-.1,d-.1,.07)
    return m.spara()
bord('skrivbord',2.05,.95,.76,3); bord('kafebord',1.1,.78,.74)
m=M('arbetsbank')
for i in range(4): m.lada('plank',0,-.33+i*.22,.69,1.9,.21,.05,.008,rot=(0,0,byt(.008)))
for s in(-1,1):
    for t in(-1,1): m.stang('plank',(s*.72,t*.36,0),(s*.66,t*.14,.69),.035,6)
    m.lada('plank',s*.67,0,.6,.09,.74,.09)
m.spara()
def stol(namn,tyg):
    m=M(namn); m.lada(tyg,0,0,.43,.46,.44,.07,.025); m.lada(tyg,0,.23,.62,.44,.06,.34,.025,rot=(-.12,0,0))
    for sx in(-1,1):
        for sy in(-1,1): m.stang('tra_morkt',(sx*.19,sy*.18,.44),(sx*.22,sy*.22,0),.017)
        m.stang('tra_morkt',(sx*.19,.21,.42),(sx*.19,.26,.94),.015)
    m.spara()
stol('stol','tyg_orange')
m=M('lar'); 
for i in range(5):
    m.lada('plank',0,-.25,.01+i*.098,.58,.02,.09,.003); m.lada('plank',0,.25,.01+i*.098,.58,.02,.09,.003)
    for s in(-1,1): m.lada('plank',s*.28,0,.01+i*.098,.02,.48,.09,.003)
for i in range(5): m.lada('plank',-.232+i*.116,0,.495,.11,.54,.02,.003)
m.spara()

m=M('skrivmaskin'); m.lada('plat_gron',0,0,.012,.36,.33,.05,.014); m.lada('plat_gron',0,.075,.055,.35,.17,.08,.022); m.lada('plat_gron',0,-.02,.05,.33,.1,.045,.015,rot=(.35,0,0))
for i in range(4):
    for j in range(11): m.rulle('bakelit',-.142+j*.0265+i*.006,-.145+i*.026,.055+i*.012,.0095,.012,bev=.002,seg=12)
m.lada('bakelit',0,-.166,.05,.17,.013,.012,.004); m.rulle('bakelit',0,.1,.152,.024,.35,rot=(0,pi/2,0),mitt=True)
for s in(-1,1): m.rulle('bakelit',s*.2,.1,.152,.02,.028,rot=(0,pi/2,0),mitt=True); m.klot('bakelit',s*.16,-.13,.018,.014)
m.stang('stal',(-.2,.1,.152),(-.235,.03,.2),.005); m.lada('papper',0,.118,.14,.21,.0015,.19,0,rot=(-.16,0,0)); m.stang('stal',(-.16,.125,.18),(.16,.125,.18),.004); m.rulle('jarn',-.07,.05,.128,.03,.014); m.rulle('jarn',.07,.05,.128,.03,.014); m.spara()

m=M('telefon'); m.lada('bakelit',0,0,0,.2,.2,.05,.02); m.lada('bakelit',0,.03,.045,.16,.13,.055,.025); m.rulle('emalj',0,-.045,.063,.052,.012,rot=(.42,0,0),mitt=True); m.rulle('bakelit',0,-.048,.071,.018,.008,rot=(.42,0,0),mitt=True)
for i in range(10):
    a=.9+i*.5; m.rulle('bakelit',.036*math.cos(a),-.047+.036*math.sin(a)*math.cos(.42),.07+.036*math.sin(a)*math.sin(.42),.0075,.004,rot=(.42,0,0),mitt=True,bev=0,seg=12)
m.lada('bakelit',0,.045,.118,.15,.03,.024,.01)
for s in(-1,1): m.klot('bakelit',s*.095,.045,.118,.032,(1,1,.8)); m.lada('bakelit',s*.05,.045,.09,.02,.05,.025,.006)
for i in range(16): a=i/15; m.klot('bakelit',-.11-.05*math.sin(a*pi),.045+.12*a,.03+.05*(1-a)+.008*math.sin(i*2.2),.007)
m.spara()

m=M('skrivbordslampa'); m.rulle('plat_gron',0,0,0,.085,.02,.075); m.stang('massing',(0,0,.02),(0,.02,.26),.008); m.klot('massing',0,.02,.26,.014); m.stang('massing',(0,.02,.26),(.02,-.12,.42),.007); m.klot('massing',.02,-.12,.42,.014); m.rulle('plat_gron',.03,-.17,.365,.095,.1,.038,rot=(-.35,0,0)); m.klot('ljus_varm',.03,-.187,.383,.03); m.spara()
m=M('taklampa'); m.stang('bakelit',(0,0,0),(0,0,-.75),.004); m.rulle('plat_gron',0,0,-.95,.23,.17,.05,bev=.004); m.klot('ljus_varm',0,0,-.92,.045); m.spara()

m=M('arkivskap'); m.lada('plat_gron',0,0,0,.46,.6,1.32,.01)
for i in range(4): z=.04+i*.318; m.lada('plat_gron',0,-.305,z,.42,.025,.3,.008); m.lada('stal',0,-.325,z+.13,.13,.022,.018,.005); m.lada('papper',0,-.32,z+.2,.09,.006,.045,.001)
m.spara()
m=M('bokhylla'); W=1.15
for s in(-1,1): m.lada('tra_morkt',s*W/2,0,0,.03,.3,1.9)
for i in range(6): m.lada('tra_morkt',0,0,.02+i*.37,W,.3,.026)
m.lada('tra_morkt',0,.14,0,W,.015,1.88,0)
for i in range(5):
    x=-W/2+.04
    while x<W/2-.09:
        b=rnd.choice((.05,.062,.075)); h=rnd.uniform(.25,.315)
        if rnd.random()<.13: x+=rnd.uniform(.05,.16); continue
        m.lada(rnd.choice(('parm_rod','parm_bla','parm_gron','parm_ockra','svart','parm_gron')),x+b/2,-.02+byt(.01),.046+i*.37,b-.004,.23,h,.005,rot=(0,byt(.02),0)); m.lada('papper',x+b/2,-.137,.046+i*.37+h*.55,b*.6,.004,h*.22,0); x+=b
m.spara()
for namn,n in(('tidningshog',14),('pappershog',22)):
    m=M(namn); z=0
    for i in range(n): t=rnd.uniform(.004,.012) if n==14 else .003; b,d=(.29,.4) if n==14 else (.21,.297); m.lada('tidning' if n==14 else 'papper',byt(.012),byt(.012),z,b,d,t,.002,rot=(0,0,byt(.07))); z+=t
    if n==14: m.stang('kork',(-.16,0,z+.001),(.16,0,z+.001),.0025); m.stang('kork',(0,-.21,z+.001),(0,.21,z+.001),.0025)
    m.spara()
m=M('mugg'); m.rulle('emalj',0,0,0,.038,.088,.042,bev=.004); m.rulle('kaffe',0,0,.0865,.036,.003,bev=0)
for i in range(9): a=-pi/2+pi*i/8; m.klot('emalj',.04+.027*math.cos(a),0,.045+.027*math.sin(a),.0065)
m.spara()
m=M('kaffekopp'); m.rulle('emalj',0,0,0,.05,.012,.072); m.rulle('parm_ockra',0,0,.012,.028,.05,.042,bev=.003); m.rulle('kaffe',0,0,.06,.037,.003,bev=0); m.lada('stal',.055,-.02,.013,.1,.014,.003,.001,rot=(0,0,.5)); m.spara()
m=M('askfat'); m.rulle('parm_ockra',0,0,0,.07,.028,.08); m.rulle('svart',0,0,.024,.062,.006,bev=0)
for a in(.4,1.9,4.2): m.stang('emalj',(.02*math.cos(a),.02*math.sin(a),.034),(.068*math.cos(a),.068*math.sin(a),.037),.0042); m.klot('jarn',.02*math.cos(a),.02*math.sin(a),.035,.005)
m.spara()
m=M('vaggklocka'); m.rulle('bakelit',0,0,0,.17,.05,rot=(pi/2,0,0),mitt=True,bev=.01); m.rulle('emalj',0,-.022,0,.148,.012,rot=(pi/2,0,0),mitt=True)
for i in range(12): a=i*pi/6; m.lada('svart',.125*math.sin(a),-.0295,.125*math.cos(a)-.012,.008 if i%3 else .014,.003,.024,0,rot=(0,a,0))
m.lada('svart',.028,-.031,-.0325+.022,.012,.003,.085,0,rot=(0,2.15,0)); m.lada('svart',.05,-.033,-.001,.008,.003,.12,0,rot=(0,pi/2,0)); m.rulle('massing',0,-.034,0,.009,.006,rot=(pi/2,0,0),mitt=True); m.spara()
m=M('anslagstavla'); m.lada('tra_morkt',0,0,0,1.3,.03,.85,.006); m.lada('kork',0,-.012,.03,1.24,.02,.79,0)
for i in range(13): b=rnd.uniform(.1,.24); m.lada(rnd.choice(('papper','papper','tidning')),rnd.uniform(-.48,.48),-.0245-i*.0006,rnd.uniform(.08,.52),b,.0015,b*rnd.uniform(.9,1.4),0,rot=(0,byt(.12),0))
for i in range(9): m.klot(rnd.choice(('plat_rod','massing')),rnd.uniform(-.5,.5),-.034,rnd.uniform(.2,.74),.008)
m.spara()
m=M('kladhangare'); m.rulle('tra_morkt',0,0,0,.2,.03,.17); m.stang('tra_morkt',(0,0,.03),(0,0,1.72),.02)
for i in range(5): a=i*2*pi/5; m.stang('tra_morkt',(0,0,1.58),(.16*math.cos(a),.16*math.sin(a),1.74),.01); m.klot('tra_morkt',.16*math.cos(a),.16*math.sin(a),1.75,.016)
m.lada('tyg_brun',.05,-.17,.62,.42,.13,1.02,.05); m.lada('tyg_brun',-.17,-.15,.74,.11,.11,.82,.04); m.lada('tyg_brun',.27,-.15,.74,.11,.11,.82,.04); m.rulle('parm_gron',-.1,.13,1.74,.14,.02); m.rulle('parm_gron',-.1,.13,1.76,.085,.1,.075); m.spara()

# Sågverket
m=M('sagbank'); m.lada('plat_rod',0,0,.72,2.6,.95,.09,.01); m.lada('jarn',0,0,.05,1.0,.7,.67)
for sx in(-1,1):
    for sy in(-1,1): m.lada('plat_rod',sx*1.2,sy*.4,0,.09,.09,.72)
n=44; r0,r1=.36,.4; p=[]
for i in range(n): a=2*pi*i/n; p+=[(r0*math.cos(a),r0*math.sin(a)),(r1*math.cos(a+.09),r1*math.sin(a+.09))]
m.skiva('stal',p,.006,(0,0,.86)); m.rulle('jarn',0,0,.86,.06,.05,rot=(pi/2,0,0),mitt=True); m.lada('stal',0,.24,.81,2.4,.03,.08); m.lada('jarn',.5,.0,.81,.05,.05,.42); m.stang('jarn',(.5,.025,1.2),(.36,.025,1.24),.012)   # tomt fäste där klingskyddet satt
m.lada('plank',-.85,.02,.81,1.1,.2,.05); m.rulle('plat_gron',.95,-.52,.45,.11,.03,rot=(pi/2,0,0),mitt=True); m.rulle('plat_rod',.95,-.55,.45,.035,.04,rot=(pi/2,0,0),mitt=True); m.spara()
m=M('plankhog')
for j in range(7):
    for i in range(5): m.lada('plank',-.44+i*.22+byt(.01),byt(.05),.05+j*.066,.2,2.7+byt(.12),.045,.005)
    if j%2==0:
        for t in(-1,0,1): m.lada('plank_mork',0,t*1.0,.03+j*.066-.003,1.1,.05,.022,.002)
m.spara()
m=M('stockar')
for j,nn in enumerate((5,4,3)):
    for i in range(nn): r=rnd.uniform(.14,.18); m.rulle('plank_mork',(i-(nn-1)/2)*.35,byt(.1),.17+j*.3,r,3.0,r*.93,rot=(pi/2,0,0),mitt=True,bev=.01,seg=18); m.rulle('plank',(i-(nn-1)/2)*.35,-1.52,.17+j*.3,r*.9,.03,rot=(pi/2,0,0),mitt=True,seg=18,bev=.004)
m.spara()
m=M('varningslapp'); m.lada('papper',0,0,0,.24,.002,.1,0,rot=(0,.12,.0)); m.lada('plat_rod',-.1,-.002,.04,.05,.002,.02,0,rot=(0,.6,0)); m.lada('plat_rod',.1,-.002,.03,.05,.002,.02,0,rot=(0,-.4,0)); m.spara()
m=M('termos'); m.rulle('plat_rod',0,0,0,.045,.24,bev=.008); m.rulle('emalj',0,0,.24,.038,.06,.034); m.spara()
m=M('duk'); m.lada('tyg_vit',0,0,0,.72,.72,.004,.001,rot=(0,0,pi/4)); m.spara()
m=M('tavla'); m.lada('tra_morkt',0,0,0,.62,.03,.46); m.lada('skarm',0,-.012,.04,.54,.02,.38,0); m.lada('siluett',.05,-.0235,.06,.3,.002,.1,0); m.lada('parm_ockra',-.12,-.0235,.25,.09,.002,.09,0); m.spara()
m=M('kloss'); m.lada('emalj',0,0,-.5,1,1,1,.045); m.spara()       # grundkloss till figurerna
m=M('papper_ark'); bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=6,y_segments=8,size=.5)
uv=bm.loops.layers.uv.new('UVMap')
for f in bm.faces:
    for l in f.loops: l[uv].uv=(l.vert.co.x+.5,l.vert.co.y+.5)
for v in bm.verts: v.co.z=.035*(abs(v.co.x)*2)**3*(abs(v.co.y)*2)**2
me=bpy.data.meshes.new('p'); bm.to_mesh(me); me.materials.append(mat('papper')); o=bpy.data.objects.new('p',me); bpy.context.collection.objects.link(o); m.o.append(o); m.spara()

# ---------- Var allt står ----------
S=lambda namn,x,y,z=0,rot=0,skala=1:dict(modell=namn,x=x,y=y,z=z,rot=rot,skala=skala)
layout=dict(rum=dict(
 redaktion=dict(ljud='redaktion',regn=True,delar=[S('rum_redaktion',0,0),S('stad',-1.6,17,-1.7),S('skrivbord',0,.72),S('skrivmaskin',-.74,.84,.76,14),S('telefon',.78,.95,.76,-18),S('skrivbordslampa',.66,.6,.76,-120),S('mugg',.87,.68,.76,40),S('askfat',-.72,.45,.76),S('pappershog',-.86,1.08,.76,8),
   S('skrivbord',.35,2.75,0,180),S('stol',.35,3.38,0,0),S('pappershog',-.32,2.75,.76,-12),S('telefon',1.05,2.8,.76,160),S('tidningshog',.9,2.45,.76,20),S('mugg',-.02,2.52,.76,200),S('taklampa',.35,2.3,3.05),
   S('arkivskap',-2.78,2.1,0,90),S('arkivskap',-2.78,2.6,0,90),S('tidningshog',-2.75,2.1,1.32,80),S('bokhylla',2.9,2.4,0,-90),S('bokhylla',2.9,1.2,0,-90),S('kladhangare',-2.6,3.85),S('vaggklocka',.62,4.27,2.15),S('anslagstavla',-3.07,.9,1.15,90),S('tidningshog',2.45,3.75,0,12),S('tidningshog',2.42,3.72,.13,-20)],
   person=dict(x=.35,y=3.22,z=.72,rot=0),
   kamera=dict(titel=[[-1.15,-.75,1.75],[.25,2.6,1.05]],bord=[[0,-.02,1.62],[0,.66,.76]],upp=[[0,-.08,1.36],[.3,3.2,1.26]],kvall=[[0,.02,1.5],[0,.66,.76]]),
   papper=dict(x=-.03,y=.655,z=.765,dx=.232,dy=.292,b=.21,h=.28)),
 sagverk=dict(ljud='sagverk',regn=False,delar=[S('rum_sagverk',0,0),S('stad',3,22,-1.5),S('arbetsbank',0,.78),S('lar',0,1.5,0,4),S('lar',-1.4,1.8,0,30),S('sagbank',-1.35,3.7,0,12),S('varningslapp',-.85,3.05,1.02,12),S('plankhog',2.75,3.2,0,4),S('plankhog',2.7,3.25,.52,-3),S('stockar',-2.95,1.2,0,3),S('taklampa',.1,1.0,3.2),S('termos',.62,.9,.74),S('mugg',.46,.72,.74,20),S('tidningshog',-.7,.85,.74,30)],
   person=dict(x=0,y=1.4,z=.70,rot=0),kamera=dict(intervju=[[.12,-.42,1.46],[0,1.4,1.02]],in_=[[.9,-1.6,1.7],[-.4,2.6,1.1]])),
 kafe=dict(ljud='regn',regn=True,delar=[S('rum_kafe',0,0),S('stad',0,17,-1.8),S('kafebord',0,.75),S('duk',0,.75,.741),S('stol',0,1.52),S('kaffekopp',.2,.92,.746,30),S('kaffekopp',-.22,.55,.746,200),S('askfat',.3,.62,.746),S('taklampa',0,.95,3.0),S('kafebord',1.75,2.5,0,90),S('stol',1.75,3.1),S('stol',1.75,1.9,0,180),S('kladhangare',-2.1,2.7),S('tavla',1.45,3.36,1.35),S('vaggklocka',.68,3.37,1.95),S('bokhylla',2.42,1.0,0,-90)],
   person=dict(x=0,y=1.36,z=.70,rot=0),kamera=dict(intervju=[[-.1,-.44,1.44],[0,1.36,1.0]],in_=[[-1.2,-1.1,1.6],[.2,1.8,1.05]]))),
 # Ljus. styrka i lumen, färg i hex. tid: när ljuset är tänt (allt är tänt om inget anges)
 ljus=dict(
  redaktion=[dict(typ='spot',x=.52,y=.80,z=1.18,mot=[.05,.68,.76],farg='#ffcf8a',lumen=95,vinkel=68,skugga=True),dict(typ='punkt',x=.35,y=2.3,z=2.08,farg='#ffc27a',lumen=950,radie=7,skugga=True),dict(typ='punkt',x=-.6,y=.9,z=1.75,farg='#c8b090',lumen=130,radie=5),dict(typ='yta',x=-1.35,y=4.15,z=1.62,mot=[-.6,1.2,.6],b=1.7,h=1.2,farg='#9fb8d8',lumen=2600,tid='morgon'),dict(typ='yta',x=-1.35,y=4.15,z=1.62,mot=[-.6,1.2,.6],b=1.7,h=1.2,farg='#2c3a58',lumen=350,tid='kvall')],
  sagverk=[dict(typ='punkt',x=.1,y=1.0,z=2.22,farg='#ffb868',lumen=1050,radie=7,skugga=True),dict(typ='punkt',x=.5,y=0,z=1.6,farg='#c8a880',lumen=130,radie=4),dict(typ='yta',x=1.7,y=6.05,z=1.95,mot=[-.3,2.0,.3],b=1.5,h=1.0,farg='#b4c8e0',lumen=9000),dict(typ='punkt',x=-3.2,y=4.8,z=2.8,farg='#7088b0',lumen=900,radie=8)],
  kafe=[dict(typ='punkt',x=0,y=.95,z=2.02,farg='#ffbf74',lumen=850,radie=6,skugga=True),dict(typ='punkt',x=.4,y=-.1,z=1.6,farg='#c8b090',lumen=120,radie=4),dict(typ='yta',x=-.85,y=3.25,z=1.5,mot=[.2,.6,.8],b=1.65,h=1.2,farg='#a8bcd4',lumen=2600)]),
 omgivning=dict(redaktion=dict(morgon=['#9fb2c8','#c8b89a',.55],kvall=['#3a4668','#4a3828',.42]),sagverk=dict(morgon=['#a8b8cc','#7a6a54',.5]),kafe=dict(morgon=['#a4b4c8','#a88c60',.55])),
 chefer=dict(smastad='gunnar_ek',industristad='birgit_stahl',kuststad='ragnar_sjoberg'),
 plats=dict(mill_accident='sagverk',_annars='kafe'),modeller=STORLEK)
saknas={d['modell'] for r in layout['rum'].values() for d in r['delar']}-set(STORLEK); assert not saknas,saknas
json.dump(layout,open(R+'/Content/Data/layout.json','w'),indent=1,ensure_ascii=False)
print(len(STORLEK),'modeller,',sum(v['trianglar'] for v in STORLEK.values()),'trianglar')
