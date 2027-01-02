"""Blocky toy-style 3D kit for Blender (bpy): materials, characters, props, sets."""
import bpy, bmesh, math, random, os
from mathutils import Vector, Euler
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=math.radians
_m={}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear()
def col(h):
    if isinstance(h,str):
        h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
        return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
    return tuple(h)+(1,) if len(h)==3 else h
def mat(c,rough=.6,metal=0,kind=None,c2=None,scale=10,bump=.3,emit=0,spec=.5,sss=0):
    key=(str(c),rough,metal,kind,str(c2),scale,bump,emit,sss)
    if key in _m: return _m[key]
    m=bpy.data.materials.new('m%d'%len(_m)); m.use_nodes=True; _m[key]=m
    n=m.node_tree.nodes; l=m.node_tree.links; b=n.get('Principled BSDF')
    b.inputs['Base Color'].default_value=col(c); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec
    if sss:
        b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.1,.04,.02)
    if emit:
        b.inputs['Emission Color'].default_value=col(c); b.inputs['Emission Strength'].default_value=emit
    if kind:
        tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'],mp.inputs[0])
        def wave(ax,s,dist=0,prof='SIN',ds=1):
            w=n.new('ShaderNodeTexWave'); w.bands_direction=ax; w.wave_profile=prof
            w.inputs['Scale'].default_value=s; w.inputs['Distortion'].default_value=dist; w.inputs['Detail Scale'].default_value=ds
            l.new(mp.outputs[0],w.inputs[0]); return w
        def noise(s,det=3):
            w=n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=s; w.inputs['Detail'].default_value=det; l.new(mp.outputs[0],w.inputs[0]); return w
        def math_(op,a,bb):
            q=n.new('ShaderNodeMath'); q.operation=op
            for i,x in enumerate((a,bb)):
                if isinstance(x,(int,float)): q.inputs[i].default_value=x
                else: l.new(x,q.inputs[i])
            return q.outputs[0]
        def ramp(fac,stops):
            r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
            while len(e)<len(stops): e.new(.5)
            for el,(p,cc) in zip(e,stops): el.position=p; el.color=col(cc)
            l.new(fac,r.inputs[0]); return r.outputs[0]
        h=None; cc=None; c2=c2 or c
        if kind=='knit':
            a=wave('X',scale,1.2); d=wave('Z',scale*1.6,2.5,ds=3); h=math_('MULTIPLY',a.outputs[1],d.outputs[1]); bump*=.5
            cc=ramp(h,[(0,[x*.74 for x in col(c)[:3]]),(.6,c)])
        elif kind=='wood':
            a=wave('X',scale,6,ds=1.5); k=noise(scale*2); h=math_('MULTIPLY',a.outputs[1],k.outputs[0])
            cc=ramp(h,[(0,c2),(.6,c)])
        elif kind=='planks':
            br=n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=scale; br.inputs['Mortar Size'].default_value=.006
            br.inputs['Brick Width'].default_value=2.2; br.inputs['Row Height'].default_value=.28
            br.inputs['Color1'].default_value=col(c); br.inputs['Color2'].default_value=col(c2); br.inputs['Mortar'].default_value=col('#1a0e08')
            l.new(mp.outputs[0],br.inputs[0]); cc=br.outputs[0]; k=noise(4,5); h=math_('SUBTRACT',math_('MULTIPLY',k.outputs[0],.25),br.outputs[1])
        elif kind=='clap':
            a=wave('Z',scale,0,'SAW'); h=a.outputs[1]; cc=ramp(h,[(0,[x*.55 for x in col(c)[:3]]),(.12,c)])
        elif kind=='plaid':
            a=wave('X',scale); d=wave('Z',scale); ax=ramp(a.outputs[1],[(.45,(0,0,0)),(.55,(1,1,1))]); dz=ramp(d.outputs[1],[(.45,(0,0,0)),(.55,(1,1,1))])
            s=math_('MULTIPLY',math_('ADD',ax,dz),.5); cc=ramp(s,[(.1,c),(.5,[(x+y)/2 for x,y in zip(col(c)[:3],col(c2)[:3])]),(.95,c2)]); h=noise(90).outputs[0]
        elif kind=='stripe':
            a=wave('X',scale); cc=ramp(a.outputs[1],[(.78,c),(.84,c2)]); h=noise(60).outputs[0]
        elif kind=='hair':
            a=wave('X',scale,1.5); h=a.outputs[1]; cc=ramp(h,[(0,[x*.5 for x in col(c)[:3]]),(.8,c)])
        elif kind=='noise':
            k=noise(scale); h=k.outputs[0]; cc=ramp(h,[(.35,c2),(.65,c)])
        if cc: l.new(cc,b.inputs['Base Color'])
        if h:
            bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02
            l.new(h,bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    return m
def _obj(name,me,parent,loc,rot,m):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    o.location=loc; o.rotation_euler=[D(x) for x in rot]; o.parent=parent
    if m: me.materials.append(m)
    return o
def empty(loc=(0,0,0),parent=None,rot=(0,0,0)): return _obj('e',None,parent,loc,rot,None)
def box(size,loc=(0,0,0),m=None,bev=.03,parent=None,rot=(0,0,0),seg=3,taper=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        v.co=Vector((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))
        if taper and v.co.z>0: v.co.x*=taper; v.co.y*=taper
    bev=min(bev,min(size)*.49)
    if bev>0: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.5,affect='EDGES')
    for f in bm.faces: f.smooth=bev>0
    me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    o=_obj('b',me,parent,loc,rot,m)
    if bev>0:
        w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=False
    return o
def ball(size,loc=(0,0,0),m=None,parent=None,rot=(0,0,0),seg=20):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=.5)
    for v in bm.verts: v.co=Vector((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))
    for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free(); return _obj('s',me,parent,loc,rot,m)
def cyl(r,h,loc=(0,0,0),m=None,parent=None,rot=(0,0,0),r2=None,seg=28,bev=.008):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if bev and r2!=0: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if any(len(f.verts)>4 for f in e.link_faces)],offset=min(bev,h*.3),segments=2,profile=.5,affect='EDGES')
    for f in bm.faces: f.smooth=len(f.verts)<=4
    me=bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); return _obj('c',me,parent,loc,rot,m)
def tube(pts,r,m,parent=None,radii=None,loc=(0,0,0),flat=1):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=2; cu.use_fill_caps=True; cu.resolution_u=5
    sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u=True; sp.order_u=min(4,len(pts))
    for i,p in enumerate(pts): sp.points[i].co=(*p,1); sp.points[i].radius=radii[i] if radii else 1
    return _obj('t',cu,parent,loc,(0,0,0),m)
def text(s,size,loc,m,parent=None,rot=(90,0,0),font='NunitoBlack',ext=.0,align='CENTER',bev=0):
    cu=bpy.data.curves.new('x','FONT'); cu.body=s; cu.size=size; cu.extrude=ext; cu.bevel_depth=bev; cu.bevel_resolution=2; cu.align_x=align; cu.align_y='CENTER'
    cu.font=bpy.data.fonts.load(f'{ROOT}/assets/fonts/{font}.ttf',check_existing=True)
    return _obj('x',cu,parent,loc,rot,m)
def imgmat(path,strength=1.0):
    m=bpy.data.materials.new('img'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    o=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path,check_existing=True)
    e.inputs[1].default_value=strength; l.new(t.outputs[0],e.inputs[0]); l.new(e.outputs[0],o.inputs[0]); m['tex']=t.name; return m
def setimg(m,path): m.node_tree.nodes[m['tex']].image=bpy.data.images.load(path,check_existing=True)
def plane(w,h,loc,m,parent=None,rot=(90,0,0)):
    me=bpy.data.meshes.new('p'); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
    u=me.uv_layers.new()
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): u.data[i].uv=c
    return _obj('p',me,parent,loc,rot,m)
def light(kind,loc,energy,color='#ffffff',size=1,rot=(0,0,0),parent=None,target=None,spot=60):
    d=bpy.data.lights.new('l',kind); d.energy=energy; d.color=col(color)[:3]
    if kind=='AREA': d.size=size
    elif kind=='SUN': d.angle=D(size)
    else: d.shadow_soft_size=size
    if kind=='SPOT': d.spot_size=D(spot); d.spot_blend=.6
    o=_obj('l',d,parent,loc,rot,None)
    if target: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
class Cam:
    def __init__(s):
        d=bpy.data.cameras.new('cam'); d.sensor_fit='VERTICAL'; d.sensor_height=36; d.clip_start=.02; d.clip_end=400
        s.o=_obj('cam',d,None,(0,0,0),(0,0,0),None); s.d=d; bpy.context.scene.camera=s.o
    def look(s,p,t,lens=35,roll=0,focus=None,f=2.8,shake=0,time=0):
        p=Vector(p)+shake*Vector((math.sin(time*41)+math.sin(time*67),math.sin(time*53),math.sin(time*47)+math.sin(time*71)))*.5
        s.o.location=p; q=(Vector(t)-p).to_track_quat('-Z','Y'); e=q.to_matrix().to_euler(); s.o.rotation_euler=e
        if roll: s.o.rotation_euler=(q@Euler((0,0,D(roll))).to_quaternion()).to_euler()
        s.d.lens=lens; s.d.dof.use_dof=bool(focus)
        if focus: s.d.dof.focus_distance=(Vector(focus)-p).length; s.d.dof.aperture_fstop=f
def world(top,strength=1,hor=None):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; b=n['Background']
    b.inputs[1].default_value=strength; b.inputs[0].default_value=col(top)
    if hor:
        t=n.new('ShaderNodeTexCoord'); s=n.new('ShaderNodeSeparateXYZ'); r=n.new('ShaderNodeValToRGB'); l.new(t.outputs['Generated'],s.inputs[0]); l.new(s.outputs[2],r.inputs[0]); l.new(r.outputs[0],b.inputs[0])
        e=r.color_ramp.elements; e[0].position=0; e[0].color=col(hor); e[1].position=.45; e[1].color=col(top)
# ---------- characters ----------
SK='#e8a878'
class Char:
    """Faces -Y. Joints are empties; pose() sets angles in degrees."""
    def __init__(s,loc=(0,0,0),yaw=0,skin=SK,shirt=None,pants='#2b2f3a',hair='#3a2418',style='swept',sleeve=True,glasses=False,beard=False,tie=None,collar=None):
        s.root=empty(loc,rot=(0,0,yaw)); sk=mat(skin,.55,sss=.08); sh=shirt or mat('#557',.9,kind='knit'); pa=mat(pants,.85,kind='noise',c2=[x*.8 for x in col(pants)[:3]],scale=60,bump=.1)
        s.hips=empty((0,0,.82),s.root); s.torso=box((.92,.46,.92),(0,0,.46),sh,.06,s.hips)
        if collar:
            cm=mat(collar,.8)
            for k in(-1,1): box((.2,.05,.13),(k*.12,-.235,.86),cm,.02,s.hips,rot=(8,k*28,0))
        if tie: box((.1,.04,.5),(0,-.24,.58),mat(tie,.6),.02,s.hips)
        else:
            for i in range(3): cyl(.022,.02,(0,-.235,.2+i*.22),mat('#d8cdb8',.4),s.hips,rot=(90,0,0),seg=12)
        cyl(.17,.12,(0,0,.94),sk,s.hips)
        s.neck=empty((0,0,.96),s.hips)
        s.head=box((.66,.6,.62),(0,0,.33),sk,.14,s.neck,seg=6)
        for k in(-1,1): ball((.1,.14,.18),(k*.335,.02,.31),sk,s.neck,seg=14)
        bk=mat('#0b0908',.18); wh=mat('#ffffff',.3); hm=mat(hair,.55,kind='hair',scale=14,bump=.6)
        s.eyes=[];s.scl=[];s.brow=[]
        for k in(-1,1):
            s.scl.append(ball((.17,.02,.19),(k*.135,-.3,.37),wh,s.neck)); 
            e=ball((.075,.022,.115),(k*.135,-.312,.37),bk,s.neck); ball((.022,.012,.03),(.014,-.012,.026),mat('#fff',.3,emit=.6) if 0 else mat('#ffffff',.3,emit=.6),e,seg=10); s.eyes.append(e)
            s.brow.append(box((.17,.03,.035),(k*.14,-.305,.5),hm,.014,s.neck))
        s.mline=tube([(-.075,0,0),(-.03,0,-.008),(.03,0,-.008),(.075,0,0)],.009,bk,s.neck,loc=(0,-.303,.17))
        s.mopen=ball((.2,.03,.2),(0,-.298,.165),mat('#4a0f10',.5),s.neck); s.tongue=ball((.12,.02,.08),(0,-.012,-.05),mat('#d2555a',.4),s.mopen); box((.12,.012,.03),(0,-.013,.07),wh,.005,s.mopen)
        if glasses:
            for k in(-1,1):
                for dx,dz,w,h in((0,.1,.25,.03),(0,-.1,.25,.03),(.11,0,.03,.2),(-.11,0,.03,.2)): box((w,.03,h),(k*.145+dx,-.34,.37+dz),bk,.008,s.neck)
            box((.06,.03,.03),(0,-.34,.39),bk,.008,s.neck)
        s._hair(style,hm,hair)
        if beard: box((.5,.1,.16),(0,-.262,.05),hm,.05,s.neck)
        s.arms={}
        for k,nm in((-1,'R'),(1,'L')):
            a=empty((k*.48,0,.86),s.hips); box((.32,.34,.5),(k*.16,0,-.19),sh,.06,a)
            el=empty((k*.16,0,-.42),a); box((.3,.32,.3),(0,0,-.1),sh if sleeve else sk,.05,el); hd=box((.25,.27,.2),(0,0,-.32),sk,.05,el)
            if sleeve: box((.31,.33,.07),(0,0,-.23),sh,.03,el)
            s.arms[nm]=(a,el,hd)
        s.legs={}
        for k,nm in((-1,'R'),(1,'L')):
            a=empty((k*.23,0,.02),s.hips); box((.4,.42,.46),(0,0,-.2),pa,.05,a); kn=empty((0,0,-.4),a); box((.38,.4,.36),(0,0,-.15),pa,.05,kn); box((.4,.52,.13),(0,-.05,-.36),mat('#3a2a20',.5),.04,kn); s.legs[nm]=(a,kn)
        s.face(); s.pose()
    def _hair(s,style,hm,hair):
        rnd=random.Random(sum(map(ord,hair+style))); n=s.neck
        if style=='curly':
            box((.72,.64,.24),(0,.01,.64),hm,.11,n,seg=5); box((.67,.24,.4),(0,.2,.38),hm,.08,n,seg=5)
            for i in range(150):
                u=rnd.random()*6.283; v=rnd.uniform(.05,1); r=.36*math.sqrt(v); x,y=math.cos(u)*r*1.05,math.sin(u)*r*.95+.03; z=.76-.2*v-(.2*v*rnd.random() if y>0 else 0)
                ball((.14,.14,.14),(x,y,z),hm,n,seg=10)
            return
        if style=='cap':
            c=mat('#a33a2c',.8); box((.7,.64,.24),(0,.01,.6),c,.1,n,seg=5); box((.5,.34,.05),(0,-.42,.52),c,.02,n,rot=(6,0,0)); box((.69,.4,.3),(0,.14,.4),hm,.08,n); return
        box((.7,.5,.3),(0,.08,.53),hm,.12,n,seg=5); box((.69,.3,.42),(0,.19,.36),hm,.09,n,seg=5)
        long=style=='long'
        for i in range(30):
            a=i/30*6.283; ca,sa=math.cos(a),math.sin(a); fr=-sa   # fr>0 = front
            dn=(.5 if long and fr<.55 else .16) if fr>.35 else (.95 if long else .34)
            dn=dn if not(fr>.55) else .1+rnd.random()*.05
            j=rnd.uniform(-.03,.03); top=.72+rnd.uniform(0,.04)+(.07 if style=='quiff' and fr>.2 else 0)
            R=.37; ex,ey=ca*R,sa*(R-.02)+.02
            sw=.1 if style in('swept','quiff') and fr>.3 else 0
            pts=[(ca*.05,sa*.05+.05,top),(ca*.24+sw*.5,sa*.24+.03,top+.02),(ex+sw+j,ey,.68+(.05 if style=='quiff' and fr>.3 else 0)),(ex*1.04+sw,ey*1.05,.68-dn*.6),(ex*1.0+sw+j,ey*.99,.68-dn)]
            tube(pts,.062,hm,n,[.7,1,1.05,.9,.35])
    def face(s,mood='neutral',open=0,blink=0,look=(0,0)):
        # brow tilt (+ = angry), brow raise, sclera size, pupil size
        t,r,w,p=dict(neutral=(0,0,0,1),happy=(-3,.035,0,1),worried=(-20,.025,0,1),angry=(20,-.03,0,1),shock=(-14,.085,1,.62),excited=(-8,.07,.85,.85),smug=(6,0,0,1))[mood]
        for i,k in enumerate((-1,1)):
            s.scl[i].scale=(max(w,.01),1 if w else .01,max(w,.01)*(1-blink*.95)); s.eyes[i].scale=(p,1,p*(1-blink*.92)); s.eyes[i].location=(k*.135+look[0]*.03,-.312,.37+look[1]*.03)
            s.brow[i].rotation_euler=(0,D(-k*t),0); s.brow[i].location.z=.5+r+(.015 if mood=='smug' and k>0 else 0)
        o=max(0,min(1,open)); s.mopen.scale=(.55+.45*o,1,max(.01,o)) if o>.08 else (.01,.01,.01); s.mline.scale=(1,1,1) if o<=.08 else (.01,.01,.01)
        b=dict(happy=-1,excited=-1,smug=-.8,worried=1,shock=1,angry=.8).get(mood,0)
        for i,z in enumerate((0,-.008,-.008,0)): s.mline.data.splines[0].points[i].co.z=(z if not b else (.02 if i in(0,3) else -.012)*-b)
    def pose(s,R=(5,6,8),L=(5,6,8),head=(0,0,0),lean=0,twist=0,hipz=.82,legR=(0,0),legL=(0,0),roll=0):
        """arm=(forward,out,elbow[,inward twist]) head=(pitch down,yaw,roll)"""
        for nm,k,v in(('R',-1,R),('L',1,L)):
            a,e,_=s.arms[nm]; a.rotation_euler=(D(-v[0]),D(-k*v[1]),D(-k*(v[3] if len(v)>3 else 0))); e.rotation_euler=(D(-v[2]),0,0)
        for nm,v in(('R',legR),('L',legL)): s.legs[nm][0].rotation_euler=(D(-v[0]),0,0); s.legs[nm][1].rotation_euler=(D(v[1]),0,0)
        s.neck.rotation_euler=(D(head[0]),D(head[2]),D(head[1])); s.hips.rotation_euler=(D(lean),D(roll),D(twist)); s.hips.location.z=hipz
    def walk(s,t,rate=1.7,amp=32,lift=0,**k):
        p=t*rate*6.283; w=math.sin(p); s.pose(R=(amp*w,6,18+lift),L=(-amp*w,6,18+lift),legR=(-amp*w,max(0,math.cos(p))*amp),legL=(amp*w,max(0,-math.cos(p))*amp),hipz=.82+.03*abs(math.cos(p)),**k)
def sit(): return dict(legR=(88,86),legL=(88,86),hipz=.86)
def gary(loc,yaw=0): return Char(loc,yaw,shirt=mat('#35553a',.9,kind='knit',scale=9,bump=.7),hair='#4a2c1a',style='swept',collar='#e9e2d2',glasses=True)
def friend(loc,yaw=0): return Char(loc,yaw,skin='#a86a42',shirt=mat('#7a2a1e',.9,kind='plaid',c2='#e0a860',scale=2.6,bump=.2),hair='#17100d',style='curly',collar='#7a2a1e')
def reporter(loc,yaw=0): return Char(loc,yaw,shirt=mat('#23355c',.75,kind='noise',c2='#1c2b4c',scale=50,bump=.1),hair='#8a5a2c',style='quiff',tie='#b3202a',collar='#f2f2f2')
# ---------- props ----------
class Laptop:
    def __init__(s,loc,yaw=0,img=None,parent=None,angle=108,w=1.0):
        s.root=empty(loc,parent,(0,0,yaw)); g=mat('#8d949e',.35,.8); dk=mat('#101216',.5); h=w*.64
        box((w,h,.035),(0,0,.018),g,.012,s.root); box((w*.88,h*.48,.006),(0,h*.1,.037),dk,.002,s.root)
        km=mat('#2a2e36',.5)
        for i in range(12):
            for j in range(4): box((w*.06,h*.09,.01),(-w*.4+i*w*.0727,h*.275-j*h*.115,.043),km,.003,s.root,seg=1)
        box((w*.3,h*.24,.004),(0,-h*.34,.037),mat('#747b85',.4,.5),.001,s.root)
        s.lid=empty((0,h/2,.03),s.root,(angle-90,0,0)); s.lid.rotation_euler=(D(-(angle-90)),0,0)
        box((w,.022,h),(0,.012,h/2),g,.01,s.lid); box((w*.97,.004,h*.96),(0,-.001,h/2),dk,.001,s.lid)
        text('P',.16,(0,.026,h/2),mat('#dfe6ee',.3,.9),s.lid,rot=(90,0,180),font='OrbitronBlack',ext=.002)
        s.m=imgmat(img or f'{ROOT}/assets/screens/browse.png',1.15); s.scr=plane(w*.93,w*.93*.5814,(0,-.006,h/2+.005),s.m,s.lid)
        s.glow=light('AREA',(0,-.05,h/2),6,'#bcd4ff',w*.7,(-90,0,0),s.lid)   # shines out of the screen
        s.glow.rotation_euler=(D(-90),0,0); s.glow.visible_camera=False
    def show(s,name,color='#bcd4ff',e=6,strength=1.15):
        setimg(s.m,f'{ROOT}/assets/screens/{name}.png'); s.glow.data.color=col(color)[:3]; s.glow.data.energy=e
        for n in s.m.node_tree.nodes:
            if n.type=='EMISSION': n.inputs[1].default_value=strength
def mug(loc,parent=None,c='#b5483a'):
    e=empty(loc,parent); m=mat(c,.3); cyl(.09,.2,(0,0,.1),m,e); cyl(.075,.01,(0,0,.196),mat('#2a1408',.15),e); tube([(.08,0,.16),(.17,0,.16),(.17,0,.05),(.08,0,.05)],.018,m,e); return e
def wall(x0,x1,h,holes,m,y,axis='X',th=.15,wains=None):
    """wall in the XZ (or YZ) plane with rectangular holes (a0,a1,z0,z1)"""
    xs=sorted({x0,x1,*[v for o in holes for v in o[:2]]}); out=[]
    def pc(a,b,z0,z1,mm,t=th,off=0,bev=0):
        if b-a<.001 or z1-z0<.001: return
        c=((a+b)/2,y+off,(z0+z1)/2); sz=(b-a,t,z1-z0)
        if axis=='Y': c=(c[1],c[0],c[2]); sz=(sz[1],sz[0],sz[2])
        out.append(box(sz,c,mm,bev))
    sd=-1 if wains and wains[0]<0 else 1
    for a,b in zip(xs,xs[1:]):
        hs=[o for o in holes if o[0]<=a+1e-6 and o[1]>=b-1e-6]; z=0
        for o in sorted(hs,key=lambda o:o[2])+[(0,0,h,h)]:
            pc(a,b,z,o[2],m); 
            if wains:
                wm=mat('#e6dcc6',.6)
                if min(o[2],1.0)>z: pc(a,b,z,min(o[2],1.0),wm,.05,sd*.09); 
                if o[2]>1.0>z: pc(a,b,1.0,1.07,wm,.1,sd*.1,.015)
                if z==0 and o[2]>0: pc(a,b,0,.2,wm,.08,sd*.11,.012)
            z=o[3]
    return out
def picture(loc,img_c,rot=(0,0,0),w=.6,h=.45,fr='#5a3018'):
    e=empty(loc,rot=rot); box((w,.05,h),(0,0,0),mat(fr,.4,kind='wood',c2='#2e170a',scale=3),.015,e); box((w*.82,.01,h*.78),(0,-.024,0),mat('#efe6cf',.7),.002,e); box((w*.68,.01,h*.3),(0,-.03,-h*.13),mat(img_c,.7),.002,e); box((w*.68,.01,h*.28),(0,-.03,h*.15),mat('#e9c98a',.7),.002,e); ball((.07,.01,.07),(w*.15,-.036,h*.1),mat('#d8743a',.6),e,seg=12)
def lamp(loc,e=35,c='#ffc084'):
    r=empty(loc); cyl(.13,.04,(0,0,.02),mat('#8a5a2a',.3,.6),r); ball((.2,.2,.3),(0,0,.18),mat('#8a5a2a',.3,.3),r); cyl(.25,.34,(0,0,.52),mat('#ffd79a',.8,emit=1.6),r,r2=.16,bev=0)
    return light('POINT',(loc[0],loc[1],loc[2]+.85),e,c,.15)
def tree(loc,s=1,c='#4f8a3a'):
    r=empty(loc); r.scale=(s,)*3; cyl(.14,1.5,(0,0,.75),mat('#5a3a22',.9,kind='wood',c2='#3a2414',scale=4),r,r2=.09)
    g=mat(c,.9,kind='noise',c2=[x*.55 for x in col(c)[:3]],scale=7,bump=1); rnd=random.Random(loc[0]*7+loc[1])
    for i in range(9): q=rnd.uniform(.7,1.2); ball((q,q,q*.9),(rnd.uniform(-.55,.55),rnd.uniform(-.55,.55),1.6+rnd.uniform(0,1.1)),g,r,seg=14)
    return r
def pine(loc,s,c='#2f5138'):
    r=empty(loc); r.scale=(s,)*3
    for i in range(4): cyl(.8-.17*i,1.0,(0,0,.9+.55*i),mat(c,.95),r,r2=.04,seg=9,bev=0)
BIG=0     # 1 = doors, houses, cars and lamps sized to the 2.6-tall characters
def house(loc,yaw,c,door='#8a2a20',lit=0,w=4.6):
    dw=1.3 if BIG else .9; px=.95 if BIG else .75; r=empty(loc,rot=(0,0,yaw)); r.scale=(1.5 if BIG else 1,)*3; cl=mat(c,.7,kind='clap',scale=1.5,bump=.5); wh=mat('#eee8da',.6); rf=mat('#eef3fb',.8,kind='noise',c2='#cdd9ec',scale=2.5,bump=.5)
    if BIG:      # real hallway behind the door
        sw=(w-dw)/2; iw=mat('#d9b98a',.9)
        for k in(-1,1): box((sw,4,3.9),(k*(dw/2+sw/2),2,1.95),cl,.02,r); box((.02,3.4,2.0),(k*(dw/2-.005),1.75,1.2),iw,0,r)
        box((dw+.02,4,1.7),(0,2,3.05),cl,0,r); box((dw,3.4,.02),(0,1.75,2.195),iw,0,r); box((dw,3.9,.2),(0,1.95,.1),mat('#7a4a26',.5,kind='planks',c2='#5e3618',scale=1),0,r); box((dw,.05,2.0),(0,3.4,1.2),mat('#ffb868',.9,emit=.45),0,r)
    else: box((w,4,3.9),(0,2,1.95),cl,.02,r)
    me=bpy.data.meshes.new('r'); a=w/2+.25
    me.from_pydata([(-a,-.3,3.85),(a,-.3,3.85),(a,4.3,3.85),(-a,4.3,3.85),(-a,2,5.5),(a,2,5.5)],[],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(0,3,2,1)]); _obj('r',me,r,(0,0,0),(0,0,0),rf)
    box((w+.3,.12,.16),(0,-.25,3.85),wh,.02,r); box((w+.2,1.4,.2),(0,-.7,.1),mat('#a08a6c',.7,kind='planks',c2='#8d775b',scale=1),.02,r); box((w+.3,1.5,.12),(0,-.7,2.45),wh,.02,r); box((w+.34,1.54,.13),(0,-.7,2.56),rf,.05,r); box((1.2,.5,.1),(0,-1.6,.05),wh,.02,r)
    for x in(-w/2,-px,px,w/2): box((.12,.12,2.3),(x,-1.3,1.3),wh,.02,r)
    for sgn in(-1,1):
        for z in(.95,.3): box((w/2-px,.06,.06),(sgn*(w/4+px/2),-1.3,z),wh,.01,r)
        for i in range(8): box((.045,.045,.62),(sgn*(px+.15+i*(w/2-px-.15)/8),-1.3,.62),wh,0,r)
    gl=mat('#ffc070',.3,emit=3) if lit else mat('#8fb6cf',.08,.2)
    def win(x,z,ww=.7,hh=.95):
        box((ww+.2,.08,hh+.2),(x,-.02,z),wh,.02,r); box((ww,.1,hh),(x,-.03,z),gl,.005,r); box((.04,.12,hh),(x,-.035,z),wh,0,r); box((ww,.12,.04),(x,-.035,z),wh,0,r)
    for x in(-w*.32,w*.32): win(x,1.35); win(x,3.1)
    win(0,3.1)
    if BIG:
        for k in(-1,1): box((.13,.1,2.13),(k*(dw/2+.06),-.02,1.24),wh,.02,r)
        box((dw+.29,.13,.14),(0,-.02,2.27),wh,.02,r)
    else: box((dw+.25,.08,2.15),(0,-.02,1.25),wh,.02,r)
    if not BIG: box((dw,.02,2.0),(0,-.06,1.2),mat('#120d0a',.9),0,r)
    d=empty((-dw/2,.02 if BIG else -.09,.2),r); box((dw,.07,2.0),(dw/2,0,1.0),mat(door,.45),.02,d); ball((.08,.08,.08),(dw-.1,-.06,.95),mat('#c8963c',.25,.9),d,seg=12); return r,d
def car(loc,yaw,c):
    r=empty(loc,rot=(0,0,yaw)); r.scale=(1.4 if BIG else 1,)*3; p=mat(c,.22,.15); gl=mat('#1c2a36',.05,.3); dk=mat('#15161a',.7)   # drives toward -Y
    body=empty((0,0,0),r); box((1.9,4.0,.62),(0,0,.66),p,.14,body,seg=4); box((1.62,2.0,.62),(0,.25,1.2),p,.16,body,seg=4,taper=.86); box((1.46,2.04,.4),(0,.25,1.2),gl,.08,body,taper=.9); box((1.66,1.5,.4),(0,.28,1.2),gl,.08,body,taper=.9)
    for x in(-.65,.65): ball((.34,.1,.24),(x,-2.0,.72),mat('#fff4d0',.2,emit=1.2),body); box((.3,.06,.16),(x,2.0,.74),mat('#d01818',.3,emit=.8),.02,body)
    box((1.9,.14,.16),(0,-2.0,.44),mat('#c8ccd2',.25,.9),.04,body); box((1.9,.14,.16),(0,2.0,.44),mat('#c8ccd2',.25,.9),.04,body)
    wh=[]
    for x in(-.9,.9):
        for y in(-1.25,1.25): w=empty((x,y,.36),r); cyl(.36,.26,(0,0,0),dk,w,rot=(0,90,0),bev=.04); cyl(.2,.28,(0,0,0),mat('#c8ccd2',.3,.8),w,rot=(0,90,0),seg=6); wh.append(w)
    return r,body,wh
def streetlamp(loc,flip=1,lit=0):
    r=empty(loc); r.scale=(1.35 if BIG else 1,)*3; m=mat('#23282e',.5,.5); cyl(.07,4,(0,0,2),m,r); tube([(0,0,3.9),(0,0,4.3),(.5*flip,0,4.4),(.8*flip,0,4.15)],.035,m,r); cyl(.34,.2,(.8*flip,0,4.05),m,r,r2=.1,bev=0); ball((.2,.2,.2),(.8*flip,0,3.93),mat('#ffd9a0',.3,emit=8 if lit else .3),r)
# ---------- sets ----------
def room(day=True):
    """Gary's room. Gary sits at (0,.35) facing -Y; door and window in back wall y=2.8"""
    g={}; wm=mat('#8a4a34' if 0 else '#6f7d58',.85,kind='noise',c2='#68764f',scale=18,bump=.08)
    box((7,7.6,.1),(0,-.9,-.05),mat('#6b3a1e',.28,kind='planks',c2='#55290f',scale=1,bump=.25),0)
    box((7,7.6,.1),(0,-.9,3.75),mat('#d8c6a4',.9),0)
    wall(-3.2,3.2,3.7,[(-2.6 if BIG else -2.15,-.75 if BIG else -.95,0,3.0 if BIG else 2.65),(.95,2.35,1.15,2.75)],wm,2.8,wains=(-1,))
    wall(-4.6,2.8,3.7,[],wm,-3.2,'Y',wains=(1,)); wall(-4.6,2.8,3.7,[],wm,3.2,'Y',wains=(-1,)); wall(-3.2,3.2,3.7,[],wm,-4.6,wains=(1,))
    t=mat('#efe6d2',.55)
    for x in((-2.68,-.67) if BIG else (-2.23,-.87)): box((.16,.12,3.1 if BIG else 2.75),(x,2.7,1.55 if BIG else 1.37),t,.02)
    box((2.25 if BIG else 1.6,.14,.2),(-1.675 if BIG else -1.55,2.69,3.11 if BIG else 2.76),t,.02)
    for x in(.88,2.42): box((.14,.12,1.8),(x,2.7,1.95),t,.02)
    for z in(1.1,2.82): box((1.75,.18,.13),(1.65,2.68,z),t,.02)
    box((.05,.06,1.6),(1.65,2.78,1.95),t,.005); box((1.4,.06,.05),(1.65,2.78,1.95),t,.005)
    cu=mat('#a8452f',.9,kind='stripe',c2='#b9553c',scale=5)
    for x in(.78,2.52):
        for i in range(5): box((.1,.09,2.0),(x-.16+i*.08,2.55-.025*(i%2),1.95),cu,.04)
    tube([(.45,2.55,2.98),(2.85,2.55,2.98)],.025,mat('#3a2114',.4)) if 0 else cyl(.025,2.5,(1.65,2.55,2.98),mat('#3a2114',.4),rot=(0,90,0))
    d=empty((-2.59 if BIG else -2.14,2.75,0)); d.scale=(1.55,1,1.13) if BIG else (1,1,1); dm=mat('#234a36',.42); box((1.16,.08,2.62),(.59,0,1.31),dm,.01,d)
    for z,h in((.75,.8),(1.9,.95)):
        for x in(.34,.84): box((.36,.11,h),(x,0,z),mat('#1d3f2e',.42),.03,d)
    ball((.1,.24,.1),(1.05,0,1.2),mat('#c8963c',.2,.9),d); g['door']=d
    # desk
    dk=mat('#a06a3c',.38,kind='wood',c2='#7a4a26',scale=1.1,bump=.1); box((2.5,1.0,.09),(0,-.85,1.1),dk,.02)
    for x in(-1.15,1.15):
        for y in(-1.25,-.45): box((.12,.12,1.06),(x,y,.53),dk,.02)
    box((2.3,.05,.22),(0,-1.28,.95),dk,.01)
    g['chair']=c=empty((0,.35,0)); box((.95,.85,.1),(0,.05,.6),dk,.03,c)
    for x in(-.42,.42): box((.09,.09,1.55),(x,.48,.78),dk,.02,c); box((.09,.09,.6),(x,-.32,.3),dk,.02,c)
    for z in(1.0,1.3,1.5): box((.8,.05,.12),(0,.48,z),dk,.02,c)
    g['mug']=mug((.82,-.72,1.145)); 
    for i,cc in enumerate(('#375a7f','#9c3b2e','#c9a04a')): box((.5-.04*i,.34,.07),(-.9,-1.0,1.185+.07*i),mat(cc,.6),.01,rot=(0,0,8*i))
    picture((0,2.69,2.2),'#6f8f4a',w=.8,h=.6); picture((-.5,2.69,1.65),'#3a6f8f',w=.4,h=.4) ; picture((3.08,.9,2.1),'#8f6a3a',(0,0,90)); picture((-3.08,.6,2.1),'#4a6f5a',(0,0,-90))
    box((3.4,2.6,.02),(0,.5,.012),mat('#6b2a24',.95,kind='noise',c2='#5a211d',scale=30),.005); box((3.0,2.2,.022),(0,.5,.014),mat('#c9b48a',.95),.005); box((2.8,2.0,.024),(0,.5,.016),mat('#7a3129',.95,kind='noise',c2='#64261f',scale=30),.005)
    # front wall shelf (seen in reverse shots)
    sh=mat('#5a3018',.4,kind='wood',c2='#2e170a',scale=2); box((2.6,.4,.07),(0,-4.3,1.3),sh,.01); box((2.6,.4,.07),(0,-4.3,2.0),sh,.01)
    rn=random.Random(3); x=-1.2
    while x<1.15: w=rn.uniform(.07,.14); z=rn.choice((1.34,2.04)); hh=rn.uniform(.3,.5); box((w,.26,hh),(x,-4.3,z+hh/2),mat(rn.choice(('#375a7f','#9c3b2e','#c9a04a','#3f6b4a','#6a4a7a')),.6),.01); x+=w*.55
    # side table + lamp, ceiling light
    box((.7,.6,.08),(2.75,1.7,.95),dk,.02); box((.6,.5,.9),(2.75,1.7,.47),dk,.02)
    g['lamp']=lamp((2.75,1.7,.99),30 if not day else 22); g['lamp2']=lamp((-2.7,1.2,.99),30 if not day else 18); box((.6,.6,.95),(-2.75,1.2,.48),dk,.02)
    cyl(.34,.1,(0,-.2,3.64),mat('#ffe6b8',.5,emit=2.5 if day else 2),bev=.03)
    g['ceil']=light('AREA',(0,-.2,3.52),120 if day else 62,'#ffe0b4' if day else '#ffcf98',.9)
    g['key']=light('AREA',(-1.8,-3.2,3.0),105 if day else 38,'#ffeed8' if day else '#ffdcb8',1.6,target=(0,.3,1.5))
    # outside
    gr=mat('#6fa04a' if day else '#c3d2ee',.95,kind='noise',c2='#5a8a3c' if day else '#8fa6d0',scale=3); box((40,24,.1),(0,15,-.15),gr,0)
    house((3.6,10,0),0,'#9db7c9' if day else '#4a6078',lit=not day); house((-3.2,10,0),0,'#d9c48a' if day else '#6a5f58','#234a36',lit=not day); tree((1.0,7.2,0),1.0,'#4f8a3a' if day else '#25402c')
    if day:
        world('#6fb2ee',1.0,'#d6ecff'); light('SUN',(4,8,8),3.2,'#fff0d2',2,target=(0,-2,0))
        g['win']=light('AREA',(1.65,2.95,2.0),60,'#dbeaff',1.4,rot=(-90,0,0)); g['win'].rotation_euler=(D(-90),0,0)
    else:
        world('#070d26',1.0,'#1b2c5e'); g['win']=light('AREA',(1.65,2.95,2.0),30,'#4f7bff',1.4); g['win'].rotation_euler=(D(-90),0,0)
    g['win'].visible_camera=False; g['ceil'].visible_camera=False; g['key'].visible_camera=False
    return g
def bare(loc,sc=1,seed=0):
    r=empty(loc); r.scale=(sc,)*3; m=mat('#3a2c26',.9); sn=mat('#eef3fb',.8); rn=random.Random(seed)
    tube([(0,0,0),(.05,0,1),(0,.05,1.9)],.13,m,r,[1,.8,.55])
    for i in range(9):
        a=i*2.4+rn.random(); z=1.1+i*.1; L=rn.uniform(.8,1.4); ca,sa=math.cos(a),math.sin(a); p=[(0,0,z),(ca*L*.5,sa*L*.5,z+.5*L),(ca*L,sa*L,z+L*1.15)]
        tube(p,.05,m,r,[1,.7,.25]); tube([(x,y,q+.045) for x,y,q in p],.03,sn,r,[1,.8,.3])
        for k in(-1,1): tube([p[1],(ca*L*.7+k*.25*sa,sa*L*.7-k*.25*ca,z+L*.9)],.028,m,r,[1,.3])
def spruce(loc,sc=1):
    r=empty(loc); r.scale=(sc,)*3; g=mat('#1f3d33',.95,kind='noise',c2='#142a24',scale=9); sn=mat('#e9f0fb',.8); cyl(.12,.7,(0,0,.35),mat('#3a2c26',.9),r)
    for i in range(4): cyl(.95-.2*i,1.0,(0,0,.95+.6*i),g,r,r2=.05,seg=12,bev=0); cyl(.7-.17*i,.62,(0,0,1.17+.6*i),sn,r,r2=.03,seg=12,bev=0)
SNOW=[]
def snowfall(T,cam):
    """flakes live in a world-space box that wraps around the camera"""
    f=cam.matrix_world.to_quaternion()@Vector((0,0,-1)) if 0 else Euler(cam.rotation_euler).to_matrix()@Vector((0,0,-1)); c=cam.location+Vector((f.x,f.y,0)).normalized()*6.5
    for o,(x,y,z,v,p) in SNOW:
        X=x+.35*math.sin(T*1.3+p); Y=y+.2*math.cos(T+p); Z=z-v*T
        q=Vector(((X-c.x+5)%10-5+c.x,(Y-c.y+6)%12-6+c.y,Z%8)); o.location=q if (q-cam.location).length>2.6 else (0,0,-5)
def town():
    """Snowy night street with a big moon at the end of the road."""
    SNOW.clear(); sn=mat('#dfe8f7',.75,kind='noise',c2='#b9c9e6',scale=1.3,bump=.7); sb=mat('#eef4ff',.8,kind='noise',c2='#cfdcf2',scale=3,bump=.6)
    box((160,200,.1),(0,40,-.06),sn,0); box((6.2,200,.06),(0,40,0),mat('#2a2e3a',.35,kind='noise',c2='#3d4354',scale=3,bump=.35),0)
    for i in range(26): box((.14,1.7,.02),(0,-16+i*4,.035),mat('#d8a83a',.6),0)
    rn=random.Random(8)
    for x in(-1,1):
        box((2.0,200,.14),(x*4.7,40,.03),mat('#c4d1e8',.8,kind='noise',c2='#a9b9d6',scale=5,bump=.5),.03)
        for i in range(34): q=rn.uniform(.7,1.3); ball((.8*q,2.6,.42*q),(x*(3.35+rn.uniform(-.08,.1)),-10+i*2.1,.03),sb,seg=12)
    H=[]; cs=['#6f8aa5','#a98f62','#9a6254','#748a6a','#a7a193','#5f7594','#96706e','#8a7f9e']; ds=['#8a2a20','#234a36','#1f3a5c','#a8641f']; wl=mat('#ffd9a0',.3,emit=14)
    for i in range(7):
        y=2+i*(9.6 if BIG else 7.4); hx=10.2 if BIG else 9.0; ts=1.45 if BIG else 1; H.append(house((-hx,y,0),90,cs[i%8],ds[i%4],lit=1)); H.append(house((hx,y+1.5,0),-90,cs[(i+3)%8],ds[(i+1)%4],lit=1))
        (bare if i%2 else spruce)((-6.9,y+(4.8 if BIG else 3.7),0),1.25*ts); (spruce if i%2 else bare)((6.9,y+(6.3 if BIG else 5.2),0),1.2*ts)
        if i%2==0:
            for x,yy,fl in((-3.95,y+1.5,1),(3.95,y+5,-1)):
                streetlamp((x,yy,0),fl,1); ls=1.35 if BIG else 1; cyl(.35*ls,.06,(x+.8*fl*ls,yy,4.17*ls),sb,r2=.1,bev=0)
                if i<5: light('POINT',(x+.8*fl*ls,yy,3.65*ls),170*ls*ls,'#ffb868',.18)
        if i<3:
            for x,yy,s in((-6.9,y,1),(6.9,y+1.5,-1)): light('POINT',(x,yy,1.9),38,'#ffae58',.25)     # porch glow on the snow
    dk=mat('#1b2a4e',1,kind='noise',c2='#13203f',scale=.3); dk2=mat('#26395f',1); tr=mat('#101c33',1)
    for x,y,s in((-48,92,62),(52,97,66),(-6,125,84)): ball((s,s*.5,s*.5),(x,y,-4),dk2 if y>110 else dk,seg=32)
    for i in range(46): x=rn.uniform(-42,42); cyl(rn.uniform(1.1,1.8),rn.uniform(5,9),(x,70+rn.uniform(0,10),2+abs(x)*.10),tr,r2=0,seg=7,bev=0)
    box((3,3,9),(0,58,4.5),mat('#6a5a5c',.8,kind='clap',scale=1.2),.03); cyl(2.6,3,(0,58,10.5),sb,r2=0,seg=4,rot=(0,0,45),bev=0); cyl(1,.2,(0,56.45,7.4),mat('#ffe2a6',.5,emit=2.2),rot=(90,0,0)); bk=mat('#111111',.5); box((.1,.1,.75),(0,56.3,7.7),bk,0); box((.1,.1,.5),(-.13,56.3,7.6),bk,0,rot=(0,-30,0))
    mo=ball((11,11,11),(13,150,47),mat('#fff3d6',1,kind='noise',c2='#e3d3ae',scale=.28,bump=0,emit=0),seg=48); mm=mo.data.materials[0]; bs=mm.node_tree.nodes['Principled BSDF']; l=bs.inputs['Base Color'].links[0]; mm.node_tree.links.new(l.from_socket,bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=1.5
    hm=bpy.data.materials.new('halo'); hm.use_nodes=True; n=hm.node_tree.nodes; lk=hm.node_tree.links; n.clear()      # soft additive glow
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/17,)*3; gd=n.new('ShaderNodeTexGradient'); gd.gradient_type='SPHERICAL'; pw=n.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.6; ml=n.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=.75
    em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=col('#8fb0ff'); tp=n.new('ShaderNodeBsdfTransparent'); ad=n.new('ShaderNodeAddShader'); ou=n.new('ShaderNodeOutputMaterial')
    for x,y in((tc.outputs['Object'],mp.inputs[0]),(mp.outputs[0],gd.inputs[0]),(gd.outputs[1],pw.inputs[0]),(pw.outputs[0],ml.inputs[0]),(ml.outputs[0],em.inputs[1]),(em.outputs[0],ad.inputs[0]),(tp.outputs[0],ad.inputs[1]),(ad.outputs[0],ou.inputs[0])): lk.new(x,y)
    plane(36,36,(13,143,47),hm)
    st=mat('#dfe9ff',1,emit=3)
    for _ in range(150): a=rn.uniform(-.55,.55); ball((.34,.34,.34),(math.sin(a)*170,math.cos(a)*170,rn.uniform(28,120)),st,seg=6)
    fl=mat('#f4f8ff',1,emit=.9); base=ball((.04,.04,.04),(0,0,-5),fl,seg=6)
    for i in range(150):
        o=bpy.data.objects.new('f',base.data); bpy.context.scene.collection.objects.link(o); q=rn.uniform(.85,1.35); o.scale=(q,)*3; SNOW.append((o,(rn.uniform(0,10),rn.uniform(0,12),rn.uniform(0,8),rn.uniform(.7,1.5),rn.uniform(0,6))))
    world('#050b24',1.0,'#1d3268'); light('SUN',(0,0,0),.9,'#86a8ff',1.5,target=(-.45,-.35,-.8)); light('SUN',(0,0,0),.35,'#9ab4ff',8,target=(.2,.9,-.45)); return H
def sign(loc,yaw=0):
    """small lit roadside board"""
    r=empty(loc,rot=(0,0,yaw)); wd=mat('#7a5233',.8,kind='wood',c2='#5a3a22',scale=1.5); sb=mat('#eef4ff',.8)
    for x in(-.95,.95): box((.13,.13,2.3),(x,0,1.15),wd,.02,r)
    box((2.5,.12,1.0),(0,-.02,1.85),wd,.03,r); box((2.55,.26,.13),(0,0,2.4),sb,.06,r); light('POINT',(0,-1.1,2.5),28,'#ffc27a',.2,parent=r); text('pepgeekz.com',.34,(0,-.1,1.86),mat('#dff0ff',.4,emit=1.6),r,font='MontBlack',ext=.012); return r
def heli(loc,yaw=0):
    r=empty(loc,rot=(0,0,yaw)); b=mat('#c8202a',.3); w=mat('#f2f2f2',.35); g=mat('#16222e',.05,.3); k=mat('#20242a',.5)
    ball((2.0,3.0,1.9),(0,0,0),b,r,seg=32); ball((1.85,1.8,1.5),(0,-.75,.08),g,r,seg=28); box((.36,3.4,.36),(0,2.6,.25),b,.1,r,taper=.9); box((.1,.7,1.1),(0,4.1,.7),w,.04,r); box((1.3,.45,.08),(0,3.7,.3),w,.03,r); cyl(.09,.5,(0,.1,1.1),k,r)
    for x in(-.75,.75): box((.1,2.6,.1),(x,0,-1.35),k,.04,r); box((.08,.08,.55),(x*.85,-.6,-1.05),k,.02,r); box((.08,.08,.55),(x*.85,.6,-1.05),k,.02,r)
    text('NEWS',.55,(1.01,.55,.05),w,r,rot=(90,0,90),ext=.01) ; text('NEWS',.55,(-1.01,.55,.05),w,r,rot=(90,0,-90),ext=.01)
    ro=empty((0,.1,1.35),r); box((7,.24,.04),(0,0,0),k,.01,ro); box((.24,7,.04),(0,0,0),k,.01,ro); tr=empty((.12,4.15,.9),r); box((.04,.1,1.1),(0,0,0),k,.01,tr); return r,ro,tr
def setup(w=576,h=1024,spp=12,exposure=0.0):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=False
    c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=1; c.sample_clamp_indirect=3; c.caustics_reflective=False; c.caustics_refractive=False
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.render.use_persistent_data=True; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Base Contrast'; s.view_settings.exposure=exposure; s.render.image_settings.file_format='PNG'
