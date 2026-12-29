"""Ljus, kamera och vilken story som hör till vilken plats. python3 Tools/platser_layout.py <press-or-perish>"""
import json,sys
W=sys.argv[1].rstrip('/')+'/'
P=lambda x,y,z,f,l,r=6,s=False:dict(typ='punkt',x=x,y=y,z=z,farg=f,lumen=l,radie=r,**({'skugga':True} if s else {}))
Y=lambda x,y,z,mot,f,l:dict(typ='yta',x=x,y=y,z=z,mot=mot,farg=f,lumen=l)
SOL=lambda x,y,z,f,i,mot=(0,1.6,.6):dict(typ='sol',x=x,y=y,z=z,mot=list(mot),farg=f,lumen=i,skugga=True)
FYLL=P(.35,-.2,1.6,'#c8b090',120,4)
def plats(ljud,ljus,omg,kam=None,regn=False,z=.7,y=1.4,x=0,dimma=None,himmel=None,utsikt=None):
    i,n=kam or ([[-.1,-.44,1.44],[x,y-.02,1.0]],[[-1.0,-1.0,1.6],[.2,1.9,1.05]])
    d=dict(ljud=ljud,regn=regn,person=dict(x=x,y=y,z=z,rot=0),kamera=dict(intervju=i,in_=n),ljus=ljus,omgivning=omg)
    if dimma: d['dimma']=dimma
    if himmel: d['himmel']=himmel
    if utsikt: d['utsikt']=utsikt
    return d
A=dict(
 kok=plats('regn',[P(.15,.6,1.88,'#ffc080',520,5,True),P(1.0,2.0,2.1,'#ffc890',260,4),FYLL,Y(-.7,2.8,1.6,[.1,.8,.8],'#b8cce0',2400)],['#a8b4c0','#b08a58',.6],regn=-3.4),
 kontor=plats('tyst',[P(0,1.5,2.3,'#e4f0e4',760,6,True),FYLL,Y(-.75,2.9,1.6,[.2,1.0,.8],'#c0d0e0',1900)],['#b8c4c4','#8a8468',.62],regn=-3.6),
 skola=plats('tyst',[Y(-3.1,1.0,1.9,[.2,1.4,.8],'#d8e2ea',5200),P(.6,1.2,2.6,'#ffe0b0',620,7,True),FYLL],['#c4ccc8','#a08858',.7]),
 kyrka=plats('tyst',[Y(-3.4,1.6,3.0,[.3,1.5,.8],'#c8d6e8',5600),P(.4,2.6,3.0,'#ffcf90',1100,9,True),P(0,5.4,2.2,'#ffc070',900,6),FYLL],['#b8c4d4','#8a8070',.85],kam=([[-.15,-.72,1.42],[0,1.42,1.2]],[[-1.3,-1.4,2.2],[.3,4.5,1.6]]),z=.76,y=1.42),
 fabrik=plats('sagverk',[P(-.4,5.6,1.7,'#ff8030',2600,11),P(.5,1.0,2.6,'#ffd8a0',1000,7,True),P(-1.6,-.2,1.7,'#8098b8',260,5),P(3,4,4.4,'#a8c0d8',700,9)],['#7a8494','#6a4a34',.5]),
 hamn=plats('hav',[SOL(-3.5,-1.5,5,'#dfe6ee',1.7),P(2.45,3.5,3.0,'#ffc070',700,6),P(.4,-.3,1.7,'#e8c8a0',150,4)],['#aebccb','#5a6068',1.05],kam=([[.12,-.46,1.46],[0,1.42,1.04]],[[-1.4,-1.2,1.9],[.6,5,1.1]]),dimma=['#a9b7c3',9,52],himmel=['#7f93a8','#b9c5cd'],z=.74),
 gard=plats('vind',[SOL(4,-1.5,4.2,'#ffdcaa',2.5),P(-.5,-.4,1.7,'#e8d0a8',130,4)],['#b8c4d0','#7a6a40',1.05],kam=([[.1,-.42,1.5],[0,1.44,1.08]],[[1.5,-1.0,1.9],[-1,6,1.1]]),dimma=['#c4c6be',12,60],himmel=['#8ea3b8','#d9cdb4'],z=.74,y=1.46,utsikt=[0,30,-1]),
 krog=plats('regn',[P(0,1.0,1.75,'#ffb45c',300,5,True),P(-1.1,1.1,1.7,'#ffb45c',300,4),P(1.1,1.1,1.7,'#ffb45c',300,4),P(.3,-.2,1.6,'#c89868',130,4)],['#6a6460','#6a4428',.5],z=.74),
 vakt=plats('hav',[Y(0,2.6,1.6,[0,.6,.8],'#b4c8dc',4600),P(0,1.0,1.9,'#ffc880',420,5,True),P(.5,-.2,1.6,'#d0b890',150,4)],['#a4b6c8','#7a7464',.7],regn=-3.2,dimma=['#93a4b4',14,95],himmel=['#66798e','#a9b6c0']),
 butik=plats('tyst',[P(0,1.5,2.4,'#f4f0dc',900,6,True),FYLL,P(-1.4,1.4,2.3,'#f4f0dc',320,5)],['#c8c8b8','#a08c60',.7],z=.74),
 klinik=plats('tyst',[P(0,1.4,2.3,'#e8f4f4',820,6,True),FYLL,Y(-1.0,2.8,1.6,[.2,1.0,.8],'#c4d6e6',2000)],['#c8d4d6','#a0a494',.72],regn=-3.4),
 gata=plats('regn',[SOL(-2.5,-1.5,6,'#c4d2e2',.6),P(1.3,3.0,2.9,'#ffb050',2600,9),P(-3.05,8.9,2.9,'#ffb050',1100,8),P(.3,-.3,1.8,'#dcc8b0',520,5),P(-1.6,2.6,.7,'#ffd8a0',240,4)],['#3c4a66','#2c2a34',.62],kam=([[.1,-.46,1.48],[0,1.42,1.06]],[[1.2,-1.2,1.9],[-.6,5,1.2]]),regn=-.4,dimma=['#1c2433',6,34],himmel=['#101624','#2a3446'],z=.74),
 bibliotek=plats('tyst',[P(0,1.6,2.5,'#ffd49a',820,7,True),P(-.98,.76,1.05,'#ffc070',130,2.5),FYLL,Y(0,4.4,1.8,[0,1.2,.8],'#b8c8da',2600)],['#a8b0b4','#8a7048',.55],regn=-5.0),
 ishall=plats('tyst',[P(0,2.5,5.2,'#dcecf4',3600,12,True),P(-5,8,5.4,'#dcecf4',2200,14),P(5,8,5.4,'#dcecf4',2200,14),P(.3,-.3,1.7,'#e0c8a0',170,4)],['#b4c8d6','#a8bcc8',.8],dimma=['#8fa4b2',10,44],himmel=['#5a6a76','#8fa4b2'],z=.74))
F='kok land_deal:gard hundutställning:kafe kyrkklockorna:gard stöld_på_ica:butik vägbygget:kontor skolmaten:skola branden_i_ladan:gard nya_parkeringen:kontor ishallen:ishall döda_katten:kontor biblioteksnedläggning:bibliotek fackets_julbasar:fabrik vattenläckan:gata jättepumpan:gard strömavbrottet:kontor kyrkkören:kyrka trafikolyckan:gata kommunens_julfest:kontor hemlösa_hunden:gard fabriksnedläggning:fabrik skolstrejken:skola giftutsläpp:klinik prästskandalen:kyrka smuggelsprit:krog stöld_kommunförråd:kontor dopingskandal:gard vargjakten:redaktion äldreboende_svält:klinik illegal_soptipp:gard flyktingmottagning:gard telefonavlyssning:gata bostadsbubblan:kafe lärarbrist:skola mill_accident:sagverk'
G=dict(
 smastad=F,
 industristad='kok fabrikslunchen:kafe hamnkatten:hamn rostiga_racket:fabrik fabriksvagen:kontor fiskeklubben:gard idrottsplanen:gata veterandagen:gata strejkhotet:fabrik kontorsfesten:kontor nattskiftet:fabrik fackavgiften:kafe skolgarden:gard loneforhandlingen:kontor brandovningen:fabrik bygglovet:kontor julbonusen:kontor asbestlarmet:fabrik hamnutbyggnaden:gard kemikaliedumpen:gata varvsarbetarna:hamn staldammen:gard invandrarbaracken:gata giftigt_grundvatten:gard fackforradaren:krog bostadsbranden:gata skolmaten_skandalen:skola forsakringsfusket:klinik direktorsvillan:kontor dubbelagenten:krog hamnens_hemlighet:hamn bergstroms_konto:kontor dodsolyckan:fabrik kommunvalet:kontor svarta_listan:krog',
 kuststad='kok trasiga_naten:hamn hamnkattkolonin:hamn forsvunna_loggboken:gata farja_forsenad:hamn strandsatta_resenarerna:krog fyren_som_slocknat:vakt fiskauktionen:hamn avloppsroret:butik strejkhotet:hamn forsvunna_sjomannen:kyrka smugglingsrutten:krog forsakringsfusket:kontor vaderstationen:vakt fiskfabriken:fabrik tonaret_pa_daack:hamn havsbiologen:klinik tullkontrollanten:kontor rederiets_reskontra:gata sekreterarens_varning:kafe notchefen:hamn hamnlotsens_hemlighet:vakt flyktingens_vittnesmal:kyrka skroten:hamn kommunradet:gata fyrmastaren:vakt pastorns_vittnesmal:kyrka hamnmastaren:vakt kustbevakningens_rapport:gata fiskarens_brev:hamn doktorns_journal:klinik rivalen:hamn pensionatets_gastbok:kafe apotekets_recept:butik lindstroms_ode:hamn kassaboken:gata forsakringshandlingarna:kontor skeppsmekanikerns_ritningar:fabrik')
S=json.load(open(W+'data/stories.json')); K={}; n={}
for t,r in G.items():
    r=r.split(); M=dict(q.rsplit(':',1) for q in r[1:]); I={s['id'] for s in S if s['town']==t}; assert not set(M)-I,set(M)-I
    K[t]={i:M.get(i,r[0]) for i in sorted(I)}
    for v in K[t].values(): n.setdefault(t,{}); n[t][v]=n[t].get(v,0)+1
json.dump(dict(platser=A,story=K),open(W+'3d/data/platser.json','w'),ensure_ascii=False,indent=1); print(n)
m=json.load(open(W+'3d/data/materials.json')); import os; m.update(json.load(open(os.path.dirname(os.path.abspath(__file__))+'/platser_material.json'))); json.dump(m,open(W+'3d/data/materials.json','w'),ensure_ascii=False)
