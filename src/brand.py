"""Scene 4: camera flies between four glowing brand stations."""
from lib import *; from timeline import *
def brand():
    world('#020817',.8); c=Cam(); fl=mat('#050b1a',.14,.3); box((30,90,.05),(0,30,-2.3),fl,0); me=mat('#f2f6ff',.25,.3,emit=.55); bl=mat('#3f9dff',.3,emit=1.0); edge=mat('#f7cf63',.3,emit=2.2)
    for i in range(30):
        for x in(-3.4,3.4): box((.03,.03,9),(x-.02*i*(1 if x<0 else -1)*0,-4+i*1.9,1),mat('#1557c8',.3,emit=2.2),0)
    for i in range(34): box((7,.012,.012),(0,-6+i*1.5,-2.26),mat('#1557c8',.3,emit=1.4),0)
    rn=random.Random(7); pt=mat('#8fd0ff',.3,emit=8)
    for _ in range(70): ball((.03,.03,.03),(rn.uniform(-3,3),rn.uniform(-4,40),rn.uniform(-2,4)),pt,seg=6)
    S=[('home',['PEPGEEKZ'],0,0),('batch',['BATCH','NUMBERS'],.5,-9),('tested',['3X','TESTED'],-.5,9),('price',['AFFORDABLE','PRICES'],0,0)]; st=[]
    for i,(im,lines,x,yaw) in enumerate(S):
        r=empty((x,i*9,0),rot=(0,0,yaw)); p=empty((0,0,-.15 if i else 0),r); pw,ph=(2.5,2.5) if i else (3.0,5.45); p.location.z=p.location.z if i else .72; plane(pw,ph,(0,0,0),imgmat(f'{ROOT}/assets/screens/p_{im}.png' if i else f'{ROOT}/assets/site/home.png',1.0),p); box((pw+.08,.06,ph+.08),(0,.04,0),mat('#8fa3bd',.25,.9),.03,p); box((pw+.2,.02,.02),(0,0,ph/2+.11),edge,0,p); box((pw+.2,.02,.02),(0,0,-ph/2-.11),edge,0,p)
        h=empty((0,-.25,2.25),r)
        for j,l in enumerate(lines):
            k=j==(len(lines)-1) and i>0; sz=.7 if len(l)<9 else .5
            if l=='3X': sz=1.1
            if i: text(l,sz,(0,0,(len(lines)-1)*.36-j*.72+(.14 if l=='3X' else 0)),bl if (l in('3X','BATCH','AFFORDABLE')) else me,h,font='MontBlack',ext=.05,bev=.006)
        for q,e,cc in(((-2,-3,3),120,'#bcd9ff'),((2.2,-2.4,.5),70,'#2b7dff')): L=light('AREA',q,e,cc,1,target=(0,0,1),parent=r); L.visible_camera=False
        st.append((r,p,h))
    cut=[T for T in(VO['n4'],VO['n5'],VO['n6'])]
    def u(t,T,k):
        s=sum(ss(T,x-.22,x+.14) for x in cut); i=min(3,int(s+.001)); fr=s-i; X=[0,.5,-.5,0]; x=X[i]+(X[min(3,i+1)]-X[i])*fr; y=s*9
        beg=[T0B]+cut; loc=max(0,T-beg[min(3,round(s))]); 
        for j,(r,p,h) in enumerate(st):
            q=max(0,T-beg[j]+.05); e=1-(1-min(1,q/.28))**3; bo=1+.14*math.sin(min(1,q/.4)*math.pi); h.scale=(max(.01,e*bo),)*3; h.rotation_euler.z=D(40*(1-e)); p.rotation_euler.z=D(-5+5*math.sin(q*1.6)); p.rotation_euler.x=D(-4)
            if j<s-.5: h.scale=(.01,)*3; p.scale=(.01,)*3      # camera has passed it
            else: p.scale=(1,)*3
        zoom=6.6-.5*min(1.2,loc)-1.2*math.exp(-loc*9)*0; c.look((x+.25*math.sin(T*1.3),y-zoom,.95),(x,y,.72),35,roll=10*math.sin(fr*math.pi),shake=.06*max(0,1-loc*6),time=T)
    return u
T0B={s:a for s,a,b in SHOTS}['brand']
def ss(x,a,b): x=max(0,min(1,(x-a)/(b-a))); return x*x*(3-2*x)
