"""usage: shots.py OUT W H SPP (still|even|anim) shot[:frac,..]"""
import sys,os,time,math,random; H_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H_,os.path.dirname(H_)]
import lib; lib.BIG=1; from lib import *; from timeline import *; import numpy as np, soundfile as sf
T0={s:a for s,a,b in SHOTS}; T1={s:b for s,a,b in SHOTS}; _e={}
def talk(l,T):
    if l not in _e:
        p=f'{ROOT}/assets/vo/{l}.wav'
        if os.path.exists(p): a,sr=sf.read(p); n=sr//FPS; e=np.array([np.sqrt((a[i:i+n]**2).mean()) for i in range(0,len(a),n)]); _e[l]=e/np.percentile(e,92)
        else: _e[l]=np.ones(24)*.7
    i=(T-VO[l])*FPS; e=_e[l]; return float(min(1,e[int(i)]))*.95 if 0<=i<len(e) else 0
def sp(l,T):
    """smooth 0..1 while line l is spoken: drives gestures, never the raw loudness"""
    d=len(_e.get(l,[0]*24))/FPS; return ss(T-VO[l],-.12,.15)*(1-ss(T-VO[l],d-.15,d+.2))
def ss(x,a=0,b=1): x=max(0,min(1,(x-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
def bl(t,*at): return 1 if any(abs(t-a)<.05 for a in at) else 0
def w(c): return mat(c,.9,kind='knit')
def al(*a,**k): l=light('AREA',*a,**k); l.visible_camera=False; return l
# ---- props
def phone(par,loc,rot,s=.78,img='phone_home',glow=3,st=.95):
    r=empty(loc,par,rot); r.scale=(s,)*3; box((.36,.045,.75),(0,0,0),mat('#15171c',.25,.6),.02,r,seg=4); box((.335,.01,.725),(0,-.0205,0),mat('#050608',.1),.004,r); m=imgmat(f'{ROOT}/assets/screens/{img}.png',st); plane(.322,.697,(0,-.0262,0),m,r)
    l=light('AREA',(0,-.05,0),glow,'#8fb4ff',.3,(90,0,0),r); l.rotation_euler=(D(90),0,0); l.visible_camera=False
    box((.11,.02,.11),(.09,.028,.27),mat('#23262d',.3),.01,r); return r
IN=dict(loc=(0,-.27,-.40),rot=(-90,0,180)); OUT=dict(loc=(0,-.27,-.40),rot=(90,0,0))
def kit():
    import types; src=open(H_+'/vialkit.py').read(); i=src.index("def lin("); j=src.index("def area("); ns=dict(bpy=bpy,bmesh=bmesh,math=math,Vector=Vector,D=D,C=bpy.context.scene.collection,S=bpy.context.scene); exec(src[i:j],ns); return ns['vial']
def carton(loc,yaw,s=1):
    """shipping box 1.5 x 1.1 x .8 with four hinged flaps"""
    r=empty(loc,rot=(0,0,yaw)); r.scale=(s,)*3; c=mat('#b98a56',.85,kind='noise',c2='#a87a48',scale=30,bump=.12); ci=mat('#a3763f',.9); W,L,Z,t=1.5,1.1,.8,.03
    box((W,L,t),(0,0,t/2),ci,0,r)
    for y in(-L/2,L/2): box((W,t,Z),(0,y,Z/2),c,.005,r)
    for x in(-W/2,W/2): box((t,L,Z),(x,0,Z/2),c,.005,r)
    text('PEPGEEKZ',.2,(0,-L/2-.018,.44),mat('#1538c8',.6),r,font='MontBlack',ext=.001); text('pepgeekz.com',.085,(0,-L/2-.018,.26),mat('#1538c8',.6),r,font='MontMed',ext=.001)
    F=[]
    for sg in(-1,1): h=empty((0,sg*L/2,Z),r); box((W,L/2,t),(0,-sg*L/4,t/2),c,.004,h); F.append((h,'x',sg))
    for sg in(-1,1): h=empty((sg*W/2,0,Z-.03),r); box((W*.3,L*.96,t),(-sg*W*.15,0,0),c,.004,h); F.append((h,'y',sg))
    tp=box((W*.999,.16,.008),(0,0,Z+t+.005),mat('#2a56e0',.3),.002,r)
    def op(a):
        tp.hide_render=a>.02
        for h,ax,sg in F: q=a*(1 if ax=='x' else min(1,max(0,a*1.3-.3))); h.rotation_euler=(D(-sg*205*q),0,0) if ax=='x' else (0,D(sg*200*q),0)
    op(0); return r,op
# ---- place 1: bench under a street lamp
def bench():
    town(); wd=mat('#7a5233',.7,kind='wood',c2='#5a3a22',scale=1.5); B=(4.55,1.9,.12); b=empty(B)
    for y in(-.3,-.02,.26): box((3.3,.24,.08),(0,y+.05,.56),wd,.02,b)
    for z in(.95,1.25): box((3.3,.07,.2),(0,.52,z),wd,.02,b)
    for x in(-1.45,1.45): box((.1,.75,.56),(x,.1,.28),mat('#23282e',.5,.5),.02,b); box((.1,.08,1.0),(x,.56,.9),mat('#23282e',.5,.5),.02,b)
    streetlamp((2.5,3.3,0),1,1); light('POINT',(3.58,2.9,4.9),170,'#ffb868',.2)
    A=gary((3.74,1.9,.12),14); F=friend((5.34,1.9,.12),-14); al((3.2,-1.8,3.2),48,'#ffdcb8',1.5,target=(4.5,1.9,1.5)); X=[Char((-4.6,26,.1),0,shirt=w('#b8484a'),style='long',hair='#6b3a1e'),Char((4.9,8,.1),180,shirt=w('#4a6f9a'),style='cap'),Char((-4.8,7,.1),180,shirt=w('#e0a03c'),style='curly')]; c=Cam(); car((-1.7,19,0),180,'#3f7fb8'); car((1.7,30,0),0,'#c8452f')
    def life(T):
        for i,p in enumerate(X): p.root.location.y=(26,8,7)[i]+(-1,1,1)[i]*T*1.3; p.walk(T+i*.3,.8,30)
    return A,F,c,life
READ=dict(R=(24,0,62,24),L=(20,6,45)); REST=dict(R=(16,3,42),L=(16,8,42))
def two(fn):
    def b():
        A,F,c,life=bench(); ph=phone(A.arms['R'][1],IN['loc'],IN['rot'],glow=2.2,img='browse',st=.7); u=fn(A,F,c,ph)
        def g(t,T,k): life(T); u(t,T,k)
        return g
    return b
def hook(A,F,c,ph):
    def u(t,T,k): A.pose(**READ,head=(17,-4+3*math.sin(t*1.7),0),**sit()); A.face('neutral' if t<1.9 else 'worried',0,blink=bl(t,1.1,2.5),look=(0,-1)); F.pose(**REST,head=(-2,12*math.sin(t*1.1),0),**sit()); F.face('happy',0,blink=bl(t,.7,2.2)); c.look(lerp((4.3,-1.9,2.3),(4.45,-1.1,2.12),ss(k)),(4.4,1.9,1.6),24.5)
    return u
def heard(A,F,c,ph):
    def u(t,T,k): o=talk('k1',T);p=talk('k2',T);q=ss(t,0,.35); A.pose(R=(24,-4,60,8),L=(20+22*q+9*math.sin(t*6)*sp('k1',T),4,46+12*sp('k1',T)),head=(14-16*q+2*math.sin(t*6)*sp('k1',T),34*q,3*math.sin(t*4.5)*sp('k1',T)),twist=8*q,**sit()); A.face('worried',o,look=(.5*q,0)); F.pose(**REST,head=(0,-34*ss(t,.3,.7),8*ss(t,1.25,1.6)),**sit()); F.face('neutral',p,blink=bl(t,.6),look=(-.5,0)); c.look(lerp((4.45,-1.3,2.1),(4.5,-1.0,2.05),k),(4.54,1.9,1.66),28.5)
    return u
def shut(A,F,c,ph):
    def u(t,T,k): o=talk('k3',T); A.pose(R=(26,0,60,24),L=(40+30*math.sin(t*5)*.5,16,70),head=(2+10*ss(t,1.5,1.8),22-12*ss(t,1.5,1.8),5*math.sin(t*4.5)*sp('k3',T)),**sit()); A.face('angry' if t<.9 else 'worried',o,look=(.3,0)); F.pose(**REST,head=(0,-30,0),**sit()); F.face('neutral',look=(-.5,0)); c.look(lerp((4.05,-.15,2.02),(4.02,.15,2.0),ss(k)),(3.78,1.9,1.78),31)
    return u
def again(A,F,c,ph):
    def u(t,T,k): o=talk('k4',T); j=ss(t,0,.22); A.pose(**READ,head=(4,20,0),**sit()); F.pose(R=(50*j,24*j+6,70),L=(50*j,24*j+6,70),head=(-6*j,-22,-5*j),lean=-4*j,**sit()); F.face('shock',o); c.look(lerp((5.0,-.1,2.05),(5.05,.3,2.02),ss(t,0,.25)),(5.3,1.9,1.8),32,shake=.03*(1-k),time=T)
    return u
def closing(A,F,c,ph):
    def u(t,T,k): o=talk('k5',T);p=talk('k6',T); h=ss(t,1.9,2.2); A.pose(R=(38,-6,66,10),L=(20+55*ss(t,.1,.3)*(1-h),14,60),head=(4+14*h,26*(1-h),5*math.sin(t*6)*sp('k5',T)),lean=5*h,**sit()); A.face('worried',o,blink=bl(t,1.85),look=(.4*(1-h),-h)); F.pose(R=(20+20*h,16,60),L=(20+20*h,16,60),head=(0,-30,7*h),**sit()); F.face('worried' if t>1 else 'neutral',p,blink=bl(t,.9),look=(-.5,0)); c.look(lerp((4.8,-1.6,2.25),(4.55,-1.2,2.12),ss(k)),(4.54,1.9,1.64),28.5)
    return u
def relax(A,F,c,ph):
    p2=phone(F.arms['R'][1],IN['loc'],IN['rot'],glow=3)
    def u(t,T,k): o=talk('k7',T); m=ss(t,.35,.8); A.pose(**READ,head=(14-14*ss(t,.3,.5),30*ss(t,.3,.5),0),**sit()); A.face('worried',look=(.4,0)); F.pose(R=(-25*(1-m)+44*m,6-10*m,30+40*m,8*m),L=(14+34*ss(t,.1,.3)*(1-m),12,55),head=(8*m-2,-22+14*m,5),**sit()); F.face('smug',o,look=(0,-m)); p2.hide_render=m<.05; [setattr(x,'hide_render',m<.25) for x in p2.children_recursive]; c.look(lerp((4.8,-1.2,2.1),(4.85,-.8,2.05),ss(k)),(4.74,1.9,1.66),29)
    return u
def phone_(A,F,c,ph):
    for x in ph.children_recursive: x.hide_render=True
    A.root.location=(4.0,2.0,.12); F.root.location=(5.06,2.0,.12); p2=phone(None,(4.55,.25,1.24),(0,0,0),s=.86,glow=1.5)
    for x in F.arms['R'][0].children_recursive: x.hide_render=True
    hd=box((.25,.3,.22),(4.78,.43,1.07),mat('#a86a42',.55,sss=.08),.05); ar=box((.32,.95,.32),(4.98,.98,1.02),mat('#7a2a1e',.9,kind='plaid',c2='#e0a860',scale=2.6,bump=.2),.06,rot=(0,0,-16))
    def u(t,T,k):
        o=talk('k8',T); m=1-(1-min(1,t/.3))**3; p2.rotation_euler=(D(-4),0,D(170*(1-m)+3*math.sin(t*1.5))); p2.location.z=1.2-.5*(1-m); hd.location.z=1.07-.5*(1-m); ar.location.z=1.02-.3*(1-m)
        A.pose(R=(10,6,20),L=(10,6,20),head=(4,24-6*math.sin(t*2),8*ss(t,.5,.7)),lean=10*ss(t,.2,.5),**sit()); A.face('shock' if .25<t<.6 else 'worried' if t<1.5 else 'neutral',o,blink=bl(t,1.2),look=(.5,-.5)); F.pose(R=(50,0,40),L=(10,6,20),head=(2,-12,-4),**sit()); F.face('smug',0,blink=bl(t,1.6)); c.look(lerp((4.5,-1.25,1.62),(4.52,-1.14,1.6),ss(k)),(4.53,1.0,1.45),34)
    return u
def answer(A,F,c,ph):
    for x in ph.children_recursive: x.hide_render=True
    p2=phone(F.arms['R'][1],IN['loc'],IN['rot'],glow=3)
    def u(t,T,k): o=talk('k9',T); F.pose(R=(44,-4,66,8),L=(20+45*ss(t,.1,.35),20,60),head=(-2,-26,6*ss(t,.1,.3)+3*math.sin(t*4.5)*sp('k9',T)),lean=-5,**sit()); F.face('smug' if t>.9 else 'happy',o,look=(-.4,0)); A.pose(**REST,head=(8-8*ss(t,.9,1.1),26,0),**sit()); A.face('neutral' if t<.9 else 'excited',0,blink=bl(t,.45),look=(.5,-.5)); c.look(lerp((4.5,-1.3,2.1),(4.55,-1.0,2.05),k),(4.68,1.9,1.66),27.5)
    return u
# ---- place 2: doorstep
def door():
    """Courier sets the parcel on the porch, rings, leaves; Gary opens the door."""
    H=town(); r,d=H[1]; c=Cam(); G=gary((10.0,3.5,.3),-90); bx,op=carton((8.5,3.95,.3),-90,.62); al((5.6,2.0,3.6),26,'#ffdcb8',1.6,target=(9.3,3.6,1.5)); light('POINT',(9.3,3.5,3.3),15,'#ffc890',.2); light('POINT',(12.2,3.5,2.9),42,'#ffc890',.2)
    P=Char((7.35,3.95,.0),90,skin='#d8a07a',shirt=mat('#4a5568',.85,kind='knit'),pants='#22262e',style='cap',hair='#4a2c1a')
    def u(t,T,k):
        o=talk('k10',T); b=1-ss(t,.12,.5); lv=ss(t,.45,.75); y=3.95+2.0*max(0,t-.6)*lv
        P.root.location=(7.35-.25*lv,y,0); P.root.rotation_euler.z=D(90+90*lv)
        if t<.55: P.pose(R=(46+26*b,0,16),L=(46+26*b,0,16),head=(14*b,0,0),lean=38*b,hipz=.82-.16*b,legR=(38*b,52*b),legL=(26*b,44*b))
        else: P.walk(t-.55,1.25,30*lv)
        P.face('happy',0)
        d.rotation_euler.z=D(88*ss(t,.45,.9)); m=ss(t,.7,1.4); G.root.location=(11.5-2.05*m,3.44,.3)
        if .7<t<1.4: G.walk(t-.7,1.43,34*math.sin(math.pi*(t-.7)/.7)+.01)
        else: G.pose(R=(8,5,14),L=(8+16*sp('k10',T),6,16+26*sp('k10',T)))
        G.neck.rotation_euler=(D(20*ss(t,1.0,1.35)-12*ss(t,1.75,2.1)),0,D(-14*ss(t,1.0,1.35)+8*ss(t,1.75,2.1))); G.face('neutral' if t<1.0 else 'excited',o,blink=bl(t,1.0),look=(-.3,-1+ss(t,1.7,1.9)))
        for x in [G.root]+list(G.root.children_recursive): x.hide_render=t<.3
        c.look(lerp((4.0,2.5,2.0),(4.7,2.9,1.95),ss(k)),(9.2,3.72,1.62),33)
    return u
def tray(r,V,s=.108):
    n=[]
    for i in range(8): v=V((0,0,0),-6+(i%4)*4,'hero','#f1f3f6'); v.parent=r; v.location=(-.5+.333*(i%4),-.22+.42*(i//4),.12); v.scale=(s,)*3; n.append(v)
    fm=mat('#1b2338',.95,kind='noise',c2='#131a2b',scale=60,bump=.2); box((1.44,1.04,.38),(0,0,.2),fm,.01,r); return n
def carry():
    g=room(False); g['door'].rotation_euler.z=D(-82); G=gary((-1.3,2.3,0),0); r,op=carton((0,0,0),0,.95); c=Cam(); g['chair'].location.x=1.9; al((-1.2,-2.6,3.0),40,'#fff0dc',1.2,target=(-.5,1,1.3))
    def u(t,T,k):
        x,y=lerp((-1.65,3.15),(-.12,.3),min(1,k*1.03)); G.root.location=(x,y,0); G.root.rotation_euler.z=D(28*(1-ss(k,.6,1))); G.walk(t,2.0,30,head=(8,-6,3*math.sin(t*12))); 
        for nm,q in(('R',-1),('L',1)): a,e,_=G.arms[nm]; a.rotation_euler=(D(-42),D(q*6),0); e.rotation_euler=(D(-42),0,0)
        yw=G.root.rotation_euler.z; r.location=(x+math.sin(yw)*.9,y-math.cos(yw)*.9,1.02+.03*abs(math.cos(t*2.0*6.283))); r.rotation_euler.z=yw; G.face('excited',0,blink=bl(t,.5),look=(0,-.6)); c.look(lerp((.9,-3.3,2.2),(.35,-3.0,2.25),ss(k)),lerp((-.75,1.5,1.35),(-.1,-.2,1.5),ss(k)),31)
    return u
def open_():
    """Box on Gary's desk: flaps fly open on six vials set in foam."""
    g=room(False); g['ceil'].data.energy=40; r,op=carton((0,-.85,1.147),0,.95); V=kit(); N=tray(r,V,.092); gl=light('AREA',(0,-.85,1.35),0,'#4f8cff',.7); gl.rotation_euler=(D(180),0,0); gl.visible_camera=False; G=gary((0,.62,0)); c=Cam(); al((-1.2,-2.6,3.2),40,'#fff0dc',1.0,target=(0,-.85,1.5)); g['chair'].location.y=1.8
    N=N
    for i,v in enumerate(N): v.location.z=.36+.13*(i//4); v.rotation_euler.x=D(-14)
    def u(t,T,k): a=1-(1-ss(t,.3,.75))**2; op(a); gl.data.energy=14*a; up=ss(t,.5,.95); [setattr(v.location,'z',.2+(.16+.13*(i//4))*up) for i,v in enumerate(N)]; G.pose(R=(52-10*a,26*a+4,40),L=(52-10*a,26*a+4,40),head=(14,0,0)); G.face('neutral' if a<.5 else 'excited',.5*a,look=(0,-1)); c.look(lerp((0,-2.95,3.35),(.05,-2.4,3.3),ss(k)),lerp((0,-.45,1.9),(0,-.55,1.9),ss(k)),35,shake=.03*max(0,1-abs(t-.6)*5),time=T)
    return u
# ---- product shots: the exact vial and setting from the supplied picture
def stage():
    ns=dict(__name__='k'); sys_argv=sys.argv; src=open(H_+'/vialkit.py').read(); src='import bpy,bmesh,math,sys,random\nfrom mathutils import Vector\nmode="phone"\n'+src[src.index('D=math'):]; exec(src,ns)
    cam,co=ns['cam'],ns['co']
    def look(p,t,lens,foc,f): co.location=p; co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens; cam.dof.focus_distance=(Vector(foc)-Vector(p)).length; cam.dof.aperture_fstop=f
    ns['look']=look; return ns
def vial1():
    n=stage(); return lambda t,T,k:n['look'](lerp((-2.6,-12.6,2.2),(-.9,-11.2,2.6),ss(k)),lerp((0,0,2.0),(0,0,2.45),ss(k)),60,(-.2,-1.1,2),.5)
def vial2():
    n=stage(); return lambda t,T,k:n['look'](lerp((1.5,-8.2,6.4),(.5,-8.0,5.3),ss(k)),lerp((0,0,4.6),(0,0,4.3),ss(k)),70,(0,-.9,4.7),.5)
def vial3():
    n=stage(); [n['vial']((x,y,0),a,'hero','#f1f3f6') for x,y,a in((-1.45,1.1,6),(1.5,1.4,-8))]; return lambda t,T,k:n['look'](lerp((1.6,-15,2.7),(0,-19.5,3.9),ss(k)),(0,0,2.75),47,(0,-.5,2.4),1.1)
def told():
    g=room(False); g['chair'].location.y=2.2; V=kit(); A=gary((-.62,.15,0),12); F=friend((.62,.15,0),-12); r,op=carton((.86,-.6,1.147),-14,.55); op(1); c=Cam(); al((.4,-3.2,2.9),34,'#ffe6cc',1.4,target=(0,0,1.6))
    for i,(x,y) in enumerate(((-.42,-1.0),(-.2,-1.14),(.04,-1.02),(.28,-1.15),(-.34,-.78),(-.1,-.8),(.14,-.8))): V((x,y,1.147),8-i*4,'hero','#f1f3f6',s=.088)
    def u(t,T,k): o=talk('k11',T);p=talk('k12',T); n=ss(t,.9,1.1); F.pose(R=(10,6,20),L=(20+30*ss(t,.05,.25),14,70),head=(0,-28,5)); F.face('smug',o,blink=bl(t,1.4),look=(-.4,0)); A.pose(R=(10,6,20),L=(14,8,24),head=(12-12*n+6*math.sin(max(0,t-1.0)*9)*(1-ss(t,1.5,1.9)),24*n,0)); A.face('neutral' if t<.9 else 'happy',p,blink=bl(t,.5,2.0),look=(.4*n,-1+n)); c.look(lerp((.0,-3.9,2.4),(0,-3.6,2.32),ss(k)),(0,-.2,1.78),33)
    return u
BUILD=dict(hook=two(hook),heard=two(heard),shut=two(shut),again=two(again),closing=two(closing),relax=two(relax),phone=two(phone_),answer=two(answer),door=door,carry=carry,open=open_,vial1=vial1,vial2=vial2,vial3=vial3,told=told)
NIGHT=('hook','heard','shut','again','closing','relax','phone','answer','door'); GLASS=('open','told','vial1','vial2','vial3')
if __name__=='__main__':
    out,W,H,spp,mode=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; os.makedirs(out,exist_ok=True)
    for a in sys.argv[6:]:
        n,_,fr=a.partition(':'); f0,f1=round(T0[n]*FPS),round(T1[n]*FPS); todo=[f0+int(float(x)*(f1-f0-1)) for x in fr.split(',')] if fr else range(f0,f1)
        if mode=='even': todo=[f for f in todo if f%2==0]
        if mode!='still': todo=[f for f in todo if not os.path.exists(f'{out}/{f:04d}.png')]
        if not todo: continue
        t=time.time(); reset(); SNOW.clear(); u=BUILD[n](); pr=n[:4]=='vial'; setup(W,H,spp*(2 if n in GLASS else 1),.85 if n in NIGHT else .15 if pr else .35); s=bpy.context.scene
        if n in GLASS: c=s.cycles; c.max_bounces=12; c.transmission_bounces=10; c.glossy_bounces=5; c.transparent_max_bounces=12; c.sample_clamp_indirect=6
        if pr: s.view_settings.look='AgX - Medium High Contrast'
        for f in todo:
            if mode!='still':      # several workers can share one shot
                if os.path.exists(f'{out}/{f:04d}.png'): continue
                try: os.close(os.open(f'{out}/{os.environ.get("RUN","r")}_{f:04d}.lock',os.O_CREAT|os.O_EXCL))
                except FileExistsError: continue
            T=f/FPS; u(T-T0[n],T,(f-f0)/(f1-f0)); SNOW and snowfall(T,s.camera); s.render.filepath=f'{out}/{n}_{f-f0}.png' if mode=='still' else f'{out}/tmp_{f:04d}.png'; bpy.ops.render.render(write_still=True)
            if mode!='still': os.replace(f'{out}/tmp_{f:04d}.png',f'{out}/{f:04d}.png')
        print('DONE',n,len(todo),round(time.time()-t,1),flush=True)
