"""vial.py MODE OUT W H SPP   MODE = hero | phone | prod_x | trio"""
import bpy,bmesh,math,sys,random; from mathutils import Vector
D=math.radians
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
def lin(h): h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in(0,2,4))+(1,)
def mat(c='#ffffff',r=.5,m=0,tr=0,ior=1.45,img=None,coat=0,sss=0,bump=0,bs=30,em=0):
    M=bpy.data.materials.new('m'); M.use_nodes=True; n=M.node_tree.nodes; l=M.node_tree.links; b=n['Principled BSDF']; I=b.inputs; I['Base Color'].default_value=lin(c); I['Roughness'].default_value=r; I['Metallic'].default_value=m; I['Transmission Weight'].default_value=tr; I['IOR'].default_value=ior; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.12; I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.3,.4,.6)
    if em: I['Emission Color'].default_value=lin(c); I['Emission Strength'].default_value=em
    if img: t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); l.new(t.outputs[0],I['Base Color'])
    if bump:
        co=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bs; t.inputs['Detail'].default_value=8; u=n.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.05; l.new(co.outputs['Object'],t.inputs['Vector']); l.new(t.outputs[0],u.inputs['Height']); l.new(u.outputs[0],I['Normal'])
    if tr:   # let light through glass shadows
        o=n['Material Output']; lp=n.new('ShaderNodeLightPath'); tp=n.new('ShaderNodeBsdfTransparent'); tp.inputs[0].default_value=(.86,.9,.94,1); mx=n.new('ShaderNodeMixShader'); l.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); l.new(b.outputs[0],mx.inputs[1]); l.new(tp.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0])
    return M
def lathe(pr,m,par,N=128,uv=None,arc=(0,360)):
    me=bpy.data.meshes.new('l'); full=arc==(0,360); K=N if full else N+1; V=[(r*math.cos(D(arc[0]+(arc[1]-arc[0])*i/N)),r*math.sin(D(arc[0]+(arc[1]-arc[0])*i/N)),z) for r,z in pr for i in range(K)]; F=[]
    for j in range(len(pr)-1):
        for i in range(N): a=j*K+i; b=j*K+(i+1)%K; F.append((a,b,b+K,a+K))
    me.from_pydata(V,[],F); me.materials.append(m)
    if uv:
        u=me.uv_layers.new()
        for p in me.polygons:
            j,i=divmod(p.index,N)
            for k,li in enumerate(p.loop_indices): u.data[li].uv=((i+(k in(1,2)))/N,(j+(k>1))/(len(pr)-1))
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new('l',me); C.objects.link(o); o.parent=par; return o
def rnd(pts,rad,n=6):   # round profile corners
    o=[pts[0]]
    for i in range(1,len(pts)-1):
        p,a,b=(Vector(pts[q]) for q in(i,i-1,i+1)); r=rad[i] if isinstance(rad,dict) and i in rad else (0 if isinstance(rad,dict) else rad)
        if not r: o.append(tuple(p)); continue
        A=p+(a-p).normalized()*r; B=p+(b-p).normalized()*r
        for t in range(n+1): t/=n; o.append(tuple(A*(1-t)**2+p*2*t*(1-t)+B*t*t))
    return o+[pts[-1]]
GL=mat('#f4fbff',.0,tr=1,ior=1.5); AL=mat('#d9dde3',.26,1,bump=.06,bs=90); RB=mat('#3a3d42',.6); PW=mat('#ffffff',.95,sss=.3,bump=1.0,bs=11,em=.06); WA=mat('#ffffff',0,tr=1,ior=1.33)
def vial(loc,yaw,lab,cap='#1538c8',liquid=False,s=1):
    e=bpy.data.objects.new('e',None); C.objects.link(e); e.location=loc; e.rotation_euler=(0,0,D(yaw)); e.scale=(s,)*3; R=1.1
    outer=rnd([(0.001,.06),(.75,.0),(R,.0),(R,3.25),(.62,3.85),(.62,4.3),(.86,4.3),(.86,4.62),(.45,4.62)],{1:.1,2:.16,3:.42,4:.22,5:.05,6:.05,7:.06}); inner=rnd([(.45,4.62),(.45,3.82),(R-.09,3.2),(R-.09,.14),(.001,.2)],{1:.2,2:.4,3:.16})
    lathe(outer+inner[1:],GL,e)
    lathe(rnd([(.001,4.63),(.87,4.63),(.87,4.66),(.001,4.66)],0.01),RB,e); lathe(rnd([(.001,4.0),(.44,4.0),(.44,4.64),(.001,4.64)],{1:.06}),RB,e)
    lathe(rnd([(.64,4.2),(.9,4.2),(.915,4.26),(.915,4.74),(.5,4.76)],{1:.03,2:.02,3:.05}),AL,e)
    c=mat(cap,.34,coat=.25); lathe(rnd([(.001,4.76),(.84,4.76),(.97,4.8),(.97,5.16),(.9,5.2),(.001,5.17)],{2:.04,3:.05,4:.05}),c,e)
    if liquid: lathe(rnd([(.001,.215),(R-.1,.16),(R-.1,2.6),(.001,2.58)],{1:.14,2:.03}),WA,e)
    else: lathe(rnd([(.001,.21),(R-.1,.15),(R-.1,.62),(.8,.68),(.35,.6),(.001,.63)],{1:.14,2:.06,3:.1}),PW,e)
    lathe([(R+.006,.78+2.05*i/8) for i in range(9)],mat(r=.42,img='/home/user/video/assets/vial_label.png',coat=.35),e,N=160,uv=1,arc=(-90-179.3,-90+179.3)); return e
def area(p,t,e,c,sx,sy=None,vis=False):
    L=bpy.data.lights.new('a','AREA'); L.energy=e; L.color=lin(c)[:3]; L.shape='RECTANGLE'; L.size=sx; L.size_y=sy or sx; o=bpy.data.objects.new('a',L); C.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=vis; return o
def snow(size,h,m,seed=0,flat=1.6,cen=((0,0),)):
    from mathutils import noise as ns; me=bpy.data.meshes.new('s'); n=260; V=[]
    for j in range(n+1):
        for i in range(n+1):
            x=(i/n-.5)*size; y=(j/n-.3)*size; d=min(math.hypot(x-a,y-b) for a,b in cen); q=min(1,max(0,(d-1.0)/flat)); q=q*q*(3-2*q); z=h*q*(ns.noise((x*.13+seed,y*.13,0))+.16*ns.noise((x*.5,y*.5,seed)))+.10*math.exp(-((d-1.28)/.24)**2)+.02*ns.noise((x*5,y*5,1))+.008*ns.noise((x*17,y*17,1)); V.append((x,y,z))
    me.from_pydata(V,[],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new('s',me); C.objects.link(o)
def world(c,s):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=lin(c); b.inputs[1].default_value=s
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); C.objects.link(co); S.camera=co
def look(p,t,lens,foc,f): co.location=p; co.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens; cam.sensor_fit='VERTICAL'; cam.dof.use_dof=True; cam.dof.focus_distance=(Vector(foc)-Vector(p)).length; cam.dof.aperture_fstop=f
if mode in('hero','phone'):
    world('#0a1c5c',.25); pos=[(0,0,0),(-2.75,2.3,0),(2.85,2.9,0)]
    vial(pos[0],-4,'hero','#f1f3f6'); vial(pos[1],12,'hero','#f1f3f6'); vial(pos[2],-14,'hero','#f1f3f6')
    snow(46,.9,mat('#f3f7ff',.7,sss=.35,bump=.5,bs=26),3,cen=[p[:2] for p in pos])
    bg=bpy.data.meshes.new('b'); bg.from_pydata([(-60,26,-4),(60,26,-4),(60,26,40),(-60,26,40)],[],[(0,1,2,3)]); M=bpy.data.materials.new('bg'); M.use_nodes=True; n=M.node_tree.nodes; l=M.node_tree.links; n.clear(); g=n.new('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(0,0,-.15); mp.inputs['Scale'].default_value=(1/46,0,1/24); r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=lin('#050b22'); r.color_ramp.elements[1].color=lin('#2f66ff'); e=n.new('ShaderNodeEmission'); e.inputs[1].default_value=.75; o=n.new('ShaderNodeOutputMaterial')
    for a,b in((tc.outputs['Object'],mp.inputs[0]),(mp.outputs[0],g.inputs[0]),(g.outputs[0],r.inputs[0]),(r.outputs[0],e.inputs[0]),(e.outputs[0],o.inputs[0])): l.new(a,b)
    bg.materials.append(M); bo=bpy.data.objects.new('bg',bg); C.objects.link(bo)
    area((-5.5,-4.5,6),(0,0,2.4),430,'#fff4e4',2.4,5); area((5,-2.2,4),(0,0,2.5),300,'#9fc0ff',1.0,6); area((4.5,6,6),(0,0,2.6),900,'#4d86ff',3,4); area((-5,6,5),(0,0,2.6),700,'#5f9bff',2,5); area((0,-7,1.2),(0,0,2.2),50,'#ffffff',5,1.5)
    rn=random.Random(4); fm=mat('#ffffff',.8,em=.8)
    for i in range(210):
        y=rn.uniform(-5.5,14); x=rn.uniform(-9,9); z=rn.uniform(.3,11)
        if y<1 and abs(x)<2.6: continue
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=rn.choice((.012,.018,.024,.04)),location=(x,y,z)); bpy.context.object.data.materials.append(fm)
    if mode=='hero': look((-.0,-12.4,3.1),(-3.5,0,2.65),42,(0,-1.1,2.4),.35)
    else: look((0,-13.5,3.1),(0,0,2.75),47,(0,-1.1,2.4),.35)
else:
    k=mode[-1]; world('#e8edf6',.55); fl=mat('#e4eaf4',.55); me=bpy.data.meshes.new('f'); P=[(-9,0)]+[(5+3*math.sin(D(a)),3-3*math.cos(D(a))) for a in range(0,91,6)]+[(8,16)]; me.from_pydata([(x,y,z) for y,z in P for x in(-16,16)],[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(P)-1)]); me.materials.append(fl)
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new('f',me); C.objects.link(o)
    vial((0,0,0),-6,k,'#f1f3f6',liquid=k=='h')
    area((-5,-4,7),(0,0,2.4),400,'#ffffff',3,4); area((5.5,-1.5,4),(0,0,2.5),260,'#eaf1ff',1,6); area((0,5,9),(0,1,2),420,'#ffffff',6,3); look((0,-13,3.7),(0,0,2.5),47,(0,-1.1,2.4),1.2)
