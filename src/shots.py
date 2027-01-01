"""usage: python shots.py OUT W H SPP (still|anim) shot[:frac,frac] ..."""
import sys,time,wave,struct; sys.path.insert(0,__file__.rsplit('/',1)[0])
from lib import *; from timeline import *
import numpy as np
T0={s:a for s,a,b in SHOTS}; T1={s:b for s,a,b in SHOTS}
def env(line):
    import soundfile as sf
    a,sr=sf.read(f'{ROOT}/assets/vo/{line}.wav'); n=sr//FPS; e=np.array([np.sqrt((a[i:i+n]**2).mean()) for i in range(0,len(a),n)]); e=e/np.percentile(e,92); return e
_e={}
def talk(line,T):
    if line not in _e: _e[line]=env(line)
    i=(T-VO[line])*FPS; e=_e[line]
    return float(min(1,e[int(i)]))*.95 if 0<=i<len(e) else 0
def ss(x,a=0,b=1): x=max(0,min(1,(x-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
def blink(t,at=.5): return 1 if abs(t-at)<.05 else 0
def w(c,**k): return mat(c,.9,kind='knit',**k)
TYPE=lambda t:dict(R=(40+2*math.sin(t*30),2,52+4*math.sin(t*27),8),L=(40+2*math.sin(t*25+1),2,52+4*math.sin(t*33),8))
def town_():
    H=town(); c=Cam(); cars=[car((1.7,9,0),0,'#c8452f'),car((-1.7,2,0),180,'#3f7fb8'),car((1.7,30,0),0,'#e0b040')]
    P=[Char((3.95,2.5,.1),0,shirt=w('#e0a03c'),hair='#1d1512',style='curly',skin='#8a5636'),Char((-4.1,5,.1),0,shirt=w('#b8484a'),hair='#6b3a1e',style='long'),Char((-4.9,-1.5,.1),180,shirt=w('#4a6f9a'),style='cap'),Char((4.7,8,.1),180,shirt=w('#5a8a5a'),hair='#8a5a2c',style='quiff')]
    W=Char((-1.5,-.6,0),65,shirt=w('#d8833a'),hair='#3a2418',style='quiff',collar='#f2f2f2')
    def u(t,T,k):
        for (r,b,wh),d,y in zip(cars,(-1,1,-1),(17,9,30)):
            r.location.y=y+d*t*4.5; 
            for q in wh: q.rotation_euler.x=-t*12
        N=P.pop() if 0 else None
        W.root.location.x=-1.5+1.1*t; W.walk(t,1.6); W.arms['L'][0].rotation_euler.x=D(-160); W.arms['L'][1].rotation_euler.x=D(-20+25*math.sin(t*14)); W.neck.rotation_euler.z=D(-50); W.face('happy',.5)
        for p,d,y in zip(P,(-1,-1,1,1),(3.2,6,-.5,8)): p.root.location.y=y+d*t*1.3; p.walk(t+y,1.5); p.face('happy')
        e=ss(k)+0; c.look(lerp((.9,-8.5,6.8),(.6,-5.5,3.4),e),lerp((0,16,3.4),(0,16,2.9),e),32)
    return u
def desk():
    room(False); G=gary((0,.35,0)); lp=Laptop((0,-.8,1.145),180); c=Cam()
    def u(t,T,k):
        gl=t>.9; G.pose(**(TYPE(t) if not gl else TYPE(0)),head=(9-5*gl,3*math.sin(t*2),0),**sit()); G.face('happy' if not gl else 'worried',blink=blink(t,.35),look=(0,-.5))
        if gl: lp.show('glitch1','#ff40ff' if int(T*FPS)%2 else '#40ffff',16)
        e=ss(k); c.look(lerp((1.25,-3.3,2.35),(.85,-2.85,2.15),e),(0,.2,1.72),40,shake=.03*gl,time=T)
    return u
def screen():
    g=room(False); G=gary((0,.35,0)); lp=Laptop((0,-.8,1.145),180); c=Cam()
    def u(t,T,k):
        on=t>.5; G.pose(**TYPE(0),head=(6,0,0),**sit())
        if on: fl=.75+.25*math.cos((t-.5)*16); lp.show('closed','#ff1a1a',26*fl,1.0+.5*fl); g['key'].data.energy=30; g['ceil'].data.energy=45
        else: lp.show('glitch%d'%(1+int(t*12)%3),['#ff40ff','#40ffff','#ffffff'][int(t*12)%3],14)
        e=ss(t,.3,.75); c.look(lerp((.8,1.35,2.75),(0.0,.02,1.72),e),lerp((.05,-.9,1.45),(0,-1.05,1.47),e),lerp((35,),(35,),e)[0],shake=.05*max(0,1-abs(t-.55)*6),time=T)
    return u
def wait():
    g=room(False); g['key'].data.energy=35; g['ceil'].data.energy=50; G=gary((0,.35,0)); lp=Laptop((0,-.8,1.145),180); lp.show('closed','#ff1a1a',30); c=Cam(); rl=light('AREA',(0,-.9,1.5),16,'#ff2a20',.8,target=(0,.3,1.9)); rl.visible_camera=False
    def u(t,T,k):
        fl=.7+.3*math.cos(t*16); rl.data.energy=20*fl; o=talk('g1',T); z=ss(t,.3,.42)
        G.pose(R=(50,10,70),L=(50,10,70),head=(-4-8*z,2*math.sin(t*60)*z,0),**sit()); G.face('shock',o)
        c.look(lerp((.2,-1.75,2.0),(.1,-1.25,1.95),z),(0,.2,1.92),38,roll=4*z,shake=.05*z,time=T)
    return u
def jump():
    g=room(False); G=gary((0,.35,0)); lp=Laptop((0,-.8,1.145),180); lp.show('closed','#ff1a1a',26); c=Cam(); g['key'].data.energy=70
    M=g['mug']; cf=mat('#3a1c0a',.08); dr=[ball((.07,.07,.07),(0,0,-9),cf,seg=10) for _ in range(16)]; rn=random.Random(2); V=[(rn.uniform(-.4,1.4),rn.uniform(-1.6,.2),rn.uniform(.8,2.6)) for _ in dr]; pud=cyl(.5,.012,(1.25,-1.5,-.5),cf,bev=0)
    def u(t,T,k):
        j=ss(t,0,.22); up=.55*math.sin(min(1,t/.5)*math.pi); s=sit(); 
        G.pose(R=(60+70*j,30*j,40),L=(60+70*j,30*j,40),head=(-8*j,0,6*math.sin(t*20)*j),hipz=s['hipz']+up,legR=(88*(1-j),86*(1-j)),legL=(88*(1-j),86*(1-j))); G.root.location.y=.35-.0*j; G.face('shock',.9 if t<.7 else .4)
        g['chair'].rotation_euler.x=D(-75*ss(t,.1,.5)); g['chair'].location.y=.35+.9*ss(t,.1,.5)
        q=max(0,t-.15); x,y,z=.82+.9*q,-.72-1.5*q,1.145+1.2*q-5.2*q*q; z=max(.1,z); 
        if z<=.1: q=.6
        M.location=(.82+.9*q,-.72-1.5*q,z); M.rotation_euler=(D(300*min(q,.6)),D(-160*min(q,.6)),0)
        for o,v in zip(dr,V): tt=max(0,t-.2); o.location=(.9+v[0]*tt,-.9+v[1]*tt,1.3+v[2]*tt-5*tt*tt) if tt>0 else (0,0,-9)
        pw=ss(t,.7,1.1); pud.scale=(max(.01,pw),max(.01,pw),1); pud.location.z=.035 if t>.68 else -.5
        c.look(lerp((1.6,-4.2,2.5),(1.7,-4.25,2.0),k),lerp((.15,.2,1.9),(.35,-.2,1.3),ss(t,.3,.9)),27,shake=.1*max(0,1-abs(t-.72)*4),time=T)
    return u
def paper():
    town(); c=Cam(); P=Char((4.4,1.6,.1),0,shirt=w('#c9a04a'),hair='#9a9a9a',style='quiff',glasses=True,skin='#eab68c',beard=True); pm=mat('#efeadc',.8); tx=mat('#55524a',.8); n=empty((4.4,1.02,1.55))
    for k in(-1,1):
        h=empty((0,0,0),n,(0,0,k*10)); box((.48,.012,.62),(k*.24,0,0),pm,.002,h)
        text('TOWN',.15,(k*.24,-.012,.21),tx,h)
        for i in range(5): box((.4,.004,.025),(k*.24,-.009,.08-i*.075),tx,0,h)
    def u(t,T,k):
        q=max(0,t-.18); P.pose(R=(75-40*ss(t,.15,.35),0+35*ss(t,.15,.3),35,-10),L=(75-40*ss(t,.15,.35),35*ss(t,.15,.3),35,-10),head=(-6,0,0)); P.face('shock' if t>.12 else 'neutral',.85 if t>.2 else 0)
        n.location=(4.4,1.02-.3*q,max(.2,1.5-4.4*q*q)); n.rotation_euler=(D(-200*q),D(50*q),0); c.look((4.05,-1.5,2.0),(4.35,1.6,1.65),36,roll=-3*k)
    return u
def scream():
    H=town(); H[1][1].rotation_euler.z=D(-100); c=Cam(); P=Char((8,3.5,.1),-90,shirt=w('#b04a78'),hair='#7a3a1c',style='long',skin='#eab68c')
    def u(t,T,k):
        P.root.location=(8.3-3.6*t,3.5-.5*t,.2-.1*ss(t,.2,.4)); P.walk(t,3.2,48); a=14*math.sin(t*50); P.pose(R=(165+a,18,8),L=(165-a,18,8),head=(-10,0,a*.4),legR=(40*math.sin(t*22),max(0,math.cos(t*22))*60),legL=(-40*math.sin(t*22),max(0,-math.cos(t*22))*60),hipz=.85+.06*abs(math.cos(t*22))); P.face('shock',1)
        c.look((3.0+.2*k,2.9,1.7),(7.2-1.2*k,3.35,1.85),33,shake=.05,time=T,roll=3)
    return u
def car_():
    town(); r,b,wh=car((1.7,12,0),0,'#e0b040'); c=Cam(); sm=mat('#e8e8ea',1); pf=[ball((1,1,1),(0,0,-9),sm,seg=14) for _ in range(14)]; rn=random.Random(4); pp=[(rn.choice((-1,1)),rn.uniform(-.3,.3),rn.uniform(.1,.6),rn.uniform(.3,.9)) for _ in pf]
    def u(t,T,k):
        e=1-(1-min(1,t/.6))**2.2; y=12-9.4*e; r.location=(1.7-.9*e,y,0); r.rotation_euler.z=D(-16*ss(t,.15,.6)); b.rotation_euler.x=D(7*ss(t,.1,.3)*(1-ss(t,.55,.75))); b.location.z=-.05*ss(t,.1,.3)
        for o,(sx,dy,at,s) in zip(pf,pp): q=max(0,t-at); z=s*min(1,q*4); o.scale=(max(z,.01),)*3; o.location=(1.3+sx*1.0,12-9.4*(1-(1-min(1,at/.6))**2.2)+1.3+dy+q,.15+z*.4+q*.6) if q>0 else (0,0,-9)
        c.look((.1,-2.0,.95),(1.0,4.0,1.1),30,shake=.07*ss(t,.1,.3),time=T)
    return u
def mic(p): a=p.arms['R'][1]; cyl(.05,.3,(0,-.1,-.42),mat('#15161a',.5),a,rot=(60,0,0)); ball((.15,.15,.15),(0,-.26,-.5),mat('#33363d',.7),a); box((.17,.17,.11),(0,-.16,-.45),mat('#c8202a',.4),.02,a,rot=(60,0,0))
def rep():
    town(); r=reporter((3.9,1.0,.1)); mic(r); c=Cam(); P=[Char((1.0,9,0),0,shirt=w('#b8484a'),style='long',hair='#3a2418'),Char((-1.5,7,0),30,shirt=w('#4a6f9a'),style='curly'),Char((2.4,13,0),-20,shirt=w('#e0a03c'),style='cap')]; pc=car((-1.9,13,0),20,'#3f7fb8')
    def u(t,T,k):
        o=talk('r1',T); r.pose(R=(62,-4,92,24),L=(40+18*math.sin(t*9),24,60),head=(-3+5*math.sin(t*8),4*math.sin(t*5),0),lean=6); r.face('angry' if t<.0 else 'shock',o)
        for i,p in enumerate(P): p.root.location.y=(9,7,13)[i]-t*3.2; a=12*math.sin(t*40+i); p.walk(t+i*.2,2.8,45); p.arms['R'][0].rotation_euler.x=D(-165+a); p.arms['L'][0].rotation_euler.x=D(-165-a); p.face('shock',1)
        z=ss(t,0,.18); c.look(lerp((3.1,-3.4,2.2),(3.35,-1.9,2.15),z),(3.8,1.0,1.95),36,roll=-3+2*k,shake=.03,time=T)
    return u
def heli_():
    town(); h,ro,tr=heli((0,20,8)); c=Cam(); P=[Char((x,y,0),yw,shirt=w(cc),style=st,hair=hh) for x,y,yw,cc,st,hh in((-1.2,4,10,'#b8484a','long','#3a2418'),(1.4,7,-15,'#4a6f9a','curly','#17100d'),(.2,11,0,'#e0a03c','cap','#3a2418'),(-2.4,9,30,'#7a5aa0','quiff','#8a5a2c'))]; car((2.4,13,0),35,'#c8452f')
    def u(t,T,k):
        h.location=(1.3-2.4*k+.1*math.sin(t*5),15-4*k,7.0-.5*k+.12*math.sin(t*7)); h.rotation_euler=(D(6),D(-8+4*math.sin(t*3)),D(72-34*k)); ro.rotation_euler.z=t*47; tr.rotation_euler.x=t*53
        for i,p in enumerate(P): p.root.location.y=(5,8,12,10)[i]-t*2.6; a=12*math.sin(t*40+i); p.walk(t+i*.2,2.8,45); p.arms['R'][0].rotation_euler.x=D(-165+a); p.arms['L'][0].rotation_euler.x=D(-165-a); p.face('shock',1)
        c.look((0,-4.2,1.5),(0,10,lerp((5.0,),(4.6,),k)[0]),30,shake=.05,time=T)
    return u
def gotta():
    room(False); G=gary((.1,.3,0)); lp=Laptop((0,-.85,1.145),180); lp.show('closed','#ff3a30',7); c=Cam()
    def u(t,T,k):
        o=talk('g2',T); a=8*math.sin(t*22); z=ss(t,.25,.6); G.pose(R=(150+a*.4-60*z,20-8*z,105-40*z,30*(1-z)),L=(150-a*.4-60*z,20-8*z,105-40*z,30*(1-z)),head=(-5,7*math.sin(t*9),0),twist=5*math.sin(t*5)); G.face('shock',o)
        e=ss(k); c.look(lerp((.45,-2.9,2.1),(.25,-2.1,2.15),e),(.08,.3,1.88),37,shake=.02,time=T)
    return u
def held(F,w=.95): return Laptop((0,-.72,.42),180,parent=F.hips,w=w,angle=101)
HOLD=dict(R=(36,-4,62,6),L=(36,-4,62,6))
def door():
    g=room(False); F=friend((-1.5,3.6,0),0); lp=held(F); lp.show('site_000','#2f8cff',12); G=gary((1.0,.5,0),155); c=Cam(); bl=light('AREA',(-1.5,4.2,2.4),110,'#5a86ff',1.2,target=(-1.4,1.5,1)); bl.visible_camera=False
    def u(t,T,k):
        g['door'].rotation_euler.z=D(112*(1-(1-min(1,max(0,t-.12)/.13))**2)-6*math.exp(-max(0,t-.25)*8)*abs(math.sin(t*30))*(t>.25)); m=ss(t,.18,1.25); F.root.location=(-1.5+.75*m,4.0-2.9*m,0); F.root.rotation_euler.z=D(14*m); F.walk(t,2.9,40); s=t*18.2; F.pose(**HOLD,lean=8,legR=(-38*math.sin(s),max(0,math.cos(s))*50),legL=(38*math.sin(s),max(0,-math.cos(s))*50),hipz=.82+.05*abs(math.cos(s))); F.face('excited',max(.5,talk('f1',T)))
        G.pose(R=(20+30*ss(t,.15,.3),14,40),L=(20+30*ss(t,.15,.3),14,40),head=(0,-12+10*math.sin(min(t,.3)*9),0)); G.face('shock',.6); c.look(lerp((.35,-3.0,2.3),(.2,-2.5,2.15),k),(-.35,2.0,1.6),30,shake=.09*max(0,1-abs(t-.27)*6),time=T)
    return u
def found():
    room(False); F=friend((-.5,.7,0),8); lp=held(F); lp.show('site_000','#2f8cff',16); c=Cam()
    def u(t,T,k):
        o=talk('f1',T); F.pose(**HOLD,head=(-3+4*math.sin(t*13),5*math.sin(t*6),0),hipz=.82+.03*abs(math.sin(t*9)),lean=3); F.face('excited',o,blink=blink(t,.2)); c.look(lerp((-.1,-2.35,2.2),(-.2,-1.75,2.15),ss(k)),(-.48,.7,1.82),38)
    return u
def reveal():
    g=room(False); F=friend((-.45,.7,0),4); lp=held(F,1.1); c=Cam(); bl=light('AREA',(-.3,-1.3,1.6),0,'#1f7dff',1.5); bl.rotation_euler=(D(90),0,0); bl.visible_camera=False; b2=light('POINT',(0,-2.6,2.9),0,'#2f8cff',.5)
    def u(t,T,k):
        m=ss(t,.05,.42); lp.root.rotation_euler.z=D(180-180*m); lp.root.location=(0,-.72-.16*math.sin(m*math.pi)-.2*m,.42-.3*m); F.pose(R=(36+6*m,-4,62-20*m,6),L=(36+6*m,-4,62-20*m,6),head=(4*m,0,3*math.sin(t*6))); b=ss(t,.42,.5); pu=b*(1+1.2*math.exp(-max(0,t-.5)*4)); lp.show('site_000','#2f8cff',14+30*pu,SCR*(.8+.3*pu))
        bl.data.energy=45*pu; b2.data.energy=90*pu
        for q in('key','ceil'): g[q].data.energy=(38,62)[q=='ceil']*(1-.75*b)
        F.face('excited',.6 if t>.4 else .2); e=ss(t,.4,1.5); c.look(lerp((-.1,-2.7,1.95),(-.35,-1.75,1.72),e),lerp((-.45,.5,1.6),(-.42,.2,1.55),e),36,shake=.12*max(0,1-abs(t-.52)*3.5),time=T)
    return u
def blue(g):
    for q in('key','ceil'): g[q].data.energy*=.3
    for p,e in(((0,-2.2,1.5),75),((-2.4,-1.5,2.6),35)): x=light('AREA',p,e,'#1f7dff',1.5,target=(0,.6,1.7)); x.visible_camera=False
def pep():
    g=room(False); blue(g); F=friend((-.45,.7,0),4); G=gary((.62,.95,0),-12); c=Cam(); lp=held(F); lp.root.rotation_euler.z=0; lp.root.location=(0,-.9,.22); lp.show('site_000','#2f8cff',20,SCR)
    def u(t,T,k):
        o=talk('f2',T); F.pose(**HOLD,head=(-8*o,0,4*math.sin(t*8)),hipz=.82+.06*abs(math.sin(t*10))); F.face('excited',o); G.pose(R=(8,8,10),L=(8,8,10),head=(8,-14,0)); G.face('worried',0,blink=blink(t,.5)); c.look(lerp((.1,-2.75,2.0),(0,-2.35,2.0),ss(k)),(-.02,.7,1.72),34)
    return u
def what():
    g=room(False); blue(g); G=gary((.5,.8,0),-4); c=Cam()
    def u(t,T,k):
        o=talk('g4',T); G.pose(R=(10,8,16),L=(50,4,128,26),head=(3,0,12*ss(t,.1,.4))); G.face('smug' if t>.35 else 'worried',o*.8,blink=blink(t,.12)); c.look(lerp((.45,-1.5,2.0),(.48,-1.25,2.0),k),(.5,.8,1.88),40)
    return u
def site():
    """Laptop on the desk with the real homepage on its screen; friend and Gary lean in behind it."""
    g=room(False); blue(g); F=friend((-.38,-.02,0),-4); G=gary((.48,.12,0),8); lp=Laptop((0,-.82,1.145),0,w=1.2,angle=100); c=Cam(); pl=light('AREA',(-.2,-2.9,2.9),26,'#ffd9b0',1.2,target=(0,0,2)); pl.visible_camera=False
    def u(t,T,k):
        y=ss(t,1.5,2.5)*.45+ss(t,3.0,4.0)*.55; lp.show('site_%03d'%round(y*100),'#4f95ff',14,SCR); o=talk('f5',T)
        F.pose(R=(10,8,14),L=(10,8,14),head=(7+3*math.sin(t*5)*(o>.1),12*math.sin(t*1.7),3*math.sin(t*3)),hipz=1.0); F.face('excited',o,blink=blink(t,2.1),look=(.3*math.sin(t*1.7),-.5))
        G.pose(R=(12,6,16),L=(12,6,16),head=(13,10-6*ss(t,2,3),4*math.sin(t*1.4)),hipz=1.0); G.face('neutral' if t<1.6 else 'happy',0,blink=max(blink(t,1.1),blink(t,3.4)),look=(-.4,-1))
        c.look(lerp((.03,-3.2,2.45),(.0,-3.0,2.38),ss(k)),(.0,-.5,1.78),35)
    return u
SCR=.95
def good():
    room(False); G=gary((0,.35,0)); lp=Laptop((0,-.8,1.145),180); lp.show('site_000','#3f95ff',22); F=friend((-1.0,.75,0),48); c=Cam()
    def u(t,T,k):
        o=talk('f4',T); G.pose(R=(30,6,30),L=(30,6,30),head=(0,-10*ss(t,.4,.7),0),lean=-7,**sit()); G.face('happy',blink=blink(t,.7)); F.pose(R=(10,6,10),L=(55,6,75),head=(2,4,6*math.sin(t*5))); F.face('worried',o); e=ss(t,0,.45); c.look(lerp((.3,-1.3,2.0),(.45,-3.0,2.25),e),(-.38,.4,1.75),33)
    return u
def man():
    room(False); G=gary((0,.35,0)); lp=Laptop((0,-.8,1.145),180); lp.show('site_000','#3f95ff',24); F=friend((-1.05,1.0,0),40); F.face('happy'); c=Cam()
    def u(t,T,k):
        t=min(t,1.85); T=min(T,T0['man']+1.85); o=talk('g5',T); up=ss(t,0,.2)*(1-ss(t,.8,1.0)); G.pose(R=(38+75*up,6+12*up,48-10*up),L=(38,2,50,8),head=(-2+5*ss(t,.9,1.1),4*math.sin(t*6),5*math.sin(t*4)),lean=-3,**sit()); G.face('smug' if t>1.0 else 'angry' if t<.4 else 'excited',o,look=(0,-.6*ss(t,.9,1.1))); F.pose(R=(8,6,8),L=(8,6,8),head=(0,0,8)); F.face('happy',.35 if t>1.1 else 0); c.look(lerp((.5,-2.5,2.2),(.3,-1.85,2.1),ss(k)),(-.08,.35,1.85),37)
    return u
def crew():
    """Everyone in the street with a glowing laptop; they all look up at once."""
    town(); c=Cam(); sl=lambda x,y,yw,**k: Char((x,y,0),yw,**k)
    P=[sl(-.02,.0,0,shirt=w('#b04a78'),hair='#7a3a1c',style='long',skin='#eab68c'),sl(-1.12,1.0,8,shirt=w('#c9a04a'),hair='#9a9a9a',style='quiff',glasses=True,skin='#eab68c',beard=True),gary((1.1,1.0,0),-8),reporter((-.55,2.7,0),4),friend((.62,2.8,0),-4),sl(-2.0,4.6,5,shirt=w('#4a6f9a'),style='curly',hair='#17100d'),sl(1.95,4.7,-5,shirt=w('#5a8a5a'),style='cap')]
    for p in P: lp=held(p,.9); lp.show('site_000','#3f95ff',15)
    def u(t,T,k):
        q=ss(t,.92,1.02)
        for n,p in enumerate(P): a=math.sin(t*3+n*1.7)*(1-q); p.pose(**HOLD,head=(17*(1-q)-5*q,4*a,2*a),hipz=.82+.008*math.sin(t*4+n)); p.face('neutral' if q<.5 else 'excited',0,look=(0,-1*(1-q)))
        c.look(lerp((.25,-4.3,2.25),(.05,-3.1,2.15),ss(k)),lerp((0,1.2,2.15),(0,1.2,2.3),k),31)
    return u
def dave():
    """Dave, still stuck in the snowbank, online on the car roof."""
    town(); r,b,wh=car((3.2,2.3,.12),-32,'#e0b040'); r.rotation_euler=(D(11),D(-7),D(-32)); sb=mat('#eef4ff',.8,kind='noise',c2='#cfdcf2',scale=3,bump=.6); rn=random.Random(3)
    for i in range(15): q=rn.uniform(.7,1.5); ball((q*1.2,q,q*.8),(2.15+rn.uniform(-1.2,1.3),.55+rn.uniform(-.35,.7),.12),sb,seg=14)
    sg=sign((1.15,3.9,0),-4); sg.scale=(1.15,)*3; sg.rotation_euler.y=D(5); c=Cam()
    d=Char((3.05,2.15,.92),-22,shirt=w('#d8833a'),style='cap',skin='#eab68c'); lp=held(d,.85); lp.root.location=(0,-.86,.16); lp.show('site_000','#3f95ff',6); pl=light('AREA',(1.2,-1.6,3.4),60,'#ffd2a0',1.2,target=(2.8,2,2)); pl.visible_camera=False
    lump=ball((.5,.5,.26),(3.05,2.2,3.45),sb,seg=14)
    def u(t,T,k):
        q=ss(t,.16,.26); d.pose(**HOLD,head=(15*(1-q)-2*q,-4*q,6*q),**sit()); d.face('neutral' if q<.5 else 'excited',0,look=(0,-1+q)); lump.location=(2.98,2.08,lerp((5.6,),(3.56,),min(1,(t/.42)**2))[0])
        c.look(lerp((1.3,-3.5,2.1),(1.45,-3.0,2.1),k),(2.15,2.6,2.0),31,shake=.03*max(0,1-abs(t-.45)*8),time=T)
    return u
def loop():
    """Windows turn blue house by house while the camera settles on the exact first frame of the video."""
    u0=town_(); cam=Cam(); HS=[]
    for o in [x for x in bpy.data.objects if x.type=='MESH' and x.data.materials and x.data.materials[0]==mat('#ffc070',.3,emit=3)]:
        bpy.context.view_layer.update(); o.data.materials[0]=mat('#ffc070',.3,emit=3) ; HS.append((o.matrix_world.translation.y,o))
    bl=mat('#0838ff',.3,emit=2.6); wm=mat('#ffc070',.3,emit=3); LT=[(o.location.y,o) for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='POINT' and abs(o.data.energy-38)<1]
    def u(t,T,k):
        f=-4+62*ss(t,.02,.62)**1.3
        for y,o in HS: o.data.materials[0]=bl if y<f else wm
        for y,o in LT: o.data.color=col('#1450ff' if y<f else '#ffae58')[:3]; o.data.energy=420 if y<f else 38
        u0(0,0,0); e=ss(min(1,t/(T1['loop']-T0['loop']-1/FPS))); cam.look(lerp((.5,-6.4,3.0),(.9,-8.5,6.8),e),lerp((.3,16,3.6),(0,16,3.4),e),32)
    return u
BUILD=dict(town=town_,desk=desk,screen=screen,wait=wait,jump=jump,paper=paper,scream=scream,car=car_,reporter=rep,heli=heli_,gotta=gotta,door=door,found=found,reveal=reveal,pep=pep,what=what,site=site,good=good,man=man,crew=crew,dave=dave,loop=loop)
if __name__=='__main__':
    out,W,H,spp,mode=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; os.makedirs(out,exist_ok=True)
    for a in sys.argv[6:]:
        n,_,fr=a.partition(':'); f0,f1=round(T0[n]*FPS),round(T1[n]*FPS); todo=[f0+int(float(x)*(f1-f0-1)) for x in fr.split(',')] if fr else range(f0,f1)
        if mode=='even': todo=[f for f in todo if f%2==0]
        if mode!='still': todo=[f for f in todo if not os.path.exists(f'{out}/{f:04d}.png')]
        if not todo: continue
        t=time.time(); reset(); SNOW.clear(); u=BUILD[n](); setup(W,H,spp,.35 if n not in('town','paper','scream','car','reporter','heli','crew','dave','loop') else 0); s=bpy.context.scene
        if SNOW: s.view_settings.exposure=.85
        for f in todo:
            T=f/FPS; u(T-T0[n],T,(f-f0)/(f1-f0)); SNOW and snowfall(T if n!='loop' else T-T1['loop'],s.camera); s.render.filepath=f'{out}/{n}_{fr and (f-f0)}.png' if mode=='still' else f'{out}/tmp_{f:04d}.png'; bpy.ops.render.render(write_still=True)
            if mode!='still': os.replace(f'{out}/tmp_{f:04d}.png',f'{out}/{f:04d}.png')
        print('DONE',n,len(todo),round(time.time()-t,1),flush=True)
