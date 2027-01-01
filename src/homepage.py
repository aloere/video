"""Clean the scribble off the vial label in the supplied homepage screenshot -> assets/site/home.png, vial.png"""
import sys,numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageFilter
A=__file__.rsplit('/',2)[0]+'/assets/'; im=Image.open(sys.argv[1]).convert('RGB'); X,Y=790,380
v=im.crop((X,Y,X+270,Y+410)).resize((1080,1640),Image.LANCZOS); k=2   # k: px per 540-wide unit
a=np.asarray(v).astype(float); H,W,_=a.shape
bg=a.copy()
def dark(a): return (a.max(2)<62)
m=Image.new('L',(W,H)); ImageDraw.Draw(m).polygon([(x*k,y*k) for x,y in((121,319),(442,339),(425,600),(104,585))],fill=255); lab=np.asarray(m)>0
row=a[548*k-6:548*k+6].mean(0); xs=np.arange(W); ok=((xs>112*k)&(xs<318*k))|((xs>396*k)&(xs<426*k)); r=np.stack([np.interp(xs,xs[ok],row[ok,c]) for c in range(3)],1)
new=a.copy(); yy,xx=np.mgrid[0:H,0:W]
sh=np.clip(xx-((548*k-yy)*.072).astype(int),0,W-1); fill=r[sh]
reg=lab&((yy<528*k)|((xx>318*k)&(xx<400*k))); new[reg]=fill[reg]
d=np.asarray(Image.fromarray((dark(a)*255).astype('uint8')).filter(ImageFilter.MaxFilter(13)))>0
def mixv(y0,y1):
    f=((yy-y0*k)/((y1-y0)*k)).clip(0,1)[...,None]; return a[y0*k-6:y0*k].mean(0)[None]*(1-f)+a[y1*k:y1*k+6].mean(0)[None]*f
L=(xx<128*k)&(yy>318*k)&(yy<530*k)&~lab; new[L]=mixv(314,534)[L]
Rr=(xx>428*k)&(yy>318*k)&(yy<420*k)&~lab; new[Rr]=mixv(314,424)[Rr]
T=(yy>300*k)&(yy<342*k)&(xx>325*k)&(xx<442*k)&~lab&d; new[T]=np.broadcast_to(a[296*k][None],a.shape)[T]
v=Image.fromarray(new.clip(0,255).astype('uint8'))
t=Image.new('RGBA',(620,200)); q=ImageDraw.Draw(t); q.text((10,50),'PEPGEEKZ',font=ImageFont.truetype(A+'fonts/MontBlack.ttf',76),fill='white',anchor='lm'); q.text((80,125),'RESEARCH',font=ImageFont.truetype(A+'fonts/MontMed.ttf',50),fill='#c6d4ff',anchor='lm')
t=t.rotate(86,expand=True,resample=Image.BICUBIC); v.paste(t,(322*k,1190-t.height),t); v.save(A+'site/vial.png')
im.paste(v.resize((270,410),Image.LANCZOS),(X,Y)); im.save(A+'site/home.png')
