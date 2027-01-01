"""Laptop screen: the supplied full homepage (vial removed) laid out as one desktop-width page -> site_000..100.png
usage: sitescreens.py HOMEPAGE_IMAGE"""
import os,sys,numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageEnhance
from scipy.ndimage import gaussian_filter,gaussian_filter1d
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/assets/'; W,H,B=1376,800,74
p=Image.open(sys.argv[1]).convert('RGB').resize((1105,1999),Image.LANCZOS); a=np.asarray(p).astype(float)
# --- remove the vial: rebuild the background between clean columns either side
y0,y1,x0,x1=505,962,742,1022
L=gaussian_filter1d(np.median(a[:,728:744],1),14,axis=0); Rr=gaussian_filter1d(np.median(a[:,1016:1034],1),14,axis=0)
f=np.linspace(0,1,x1-x0)[None,:,None]; f=f*f*(3-2*f); fill=L[y0:y1,None]*(1-f)+Rr[y0:y1,None]*f
m=np.zeros(a.shape[:2]); m[y0+14:y1-14,x0+14:x1-14]=1; m=gaussian_filter(m,6)[y0:y1,x0:x1,None]; a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-m)+fill*m
p=Image.fromarray(a.clip(0,255).astype('uint8')); p.save(A+'site/home.png')
# --- two halves of the page side by side under the full-width header
hh=112; ch=H-B-hh; cw=W//2+20; k=cw/1105; need=round(ch/k)
def col(t,b,pad_top):
    c=p.crop((0,t,1105,b)); n=need-(b-t); im=Image.new('RGB',(1105,need)); top=round(n*pad_top)
    im.paste(c.crop((0,0,1105,5)).resize((1,5)).resize((1105,max(1,top))),(0,0)); im.paste(c,(0,top))
    if n-top>0: im.paste(c.crop((0,b-t-5,1105,b-t)).resize((1,5)).resize((1105,n-top)),(0,top+b-t))
    q=np.asarray(im).astype(float)      # padding = nearest clean row, blurred sideways
    row=lambda y:gaussian_filter1d(q[y-2:y+3].mean(0),90,axis=0,mode='nearest')
    if top>1: q[:top]=row(top+3)[None]
    if n-top>0: q[top+b-t:]=row(top+b-t-4)[None]
    im=Image.fromarray(q.clip(0,255).astype('uint8'))
    return im.resize((cw,ch),Image.LANCZOS)
l=col(330,1080,.45); r=col(1080,1999,1) if need>=919 else col(1080,1080+need,0)
pg=Image.new('RGB',(W,H-B),'white'); pg.paste(l,(0,hh)); mk=np.ones((ch,cw)); mk[:,:40]=np.linspace(0,1,40)[None]; pg.paste(r,(W-cw,hh),Image.fromarray((mk*255).astype('uint8')))
h=p.crop((0,0,560,200)); s=hh/190; h=h.resize((round(560*s),round(200*s)),Image.LANCZOS); pg.paste(h.crop((0,0,h.width,hh)),(6,0)); u=p.crop((860,20,1020,180)).resize((100,100),Image.LANCZOS); pg.paste(u,(W-120,4))
pg=ImageEnhance.Contrast(ImageEnhance.Color(pg).enhance(1.25)).enhance(1.1)
F=lambda n,s:ImageFont.truetype(A+f'fonts/{n}.ttf',s); im=Image.new('RGB',(W,H),'#dfe3ea'); im.paste(pg,(0,B)); d=ImageDraw.Draw(im)
for j,c in enumerate(('#f25f57','#fbbd2e','#28c840')): d.ellipse((24+j*30,27,44+j*30,47),fill=c)
d.rounded_rectangle((330,9,1046,65),28,fill='white'); d.text((688,37),'pepgeekz.com',font=F('MontBlack',40),fill='#1238c8',anchor='mm')
z=np.asarray(im).astype(float); a0,a1=648,728; q=np.linspace(0,1,a1-a0)[:,None,None]; top=gaussian_filter1d(z[a0-3:a0].mean(0),30,axis=0); bot=gaussian_filter1d(z[a1:a1+4].mean(0),30,axis=0); z[a0:a1,:610]=(top*(1-q)+bot*q)[:,:610]; im=Image.fromarray(z.clip(0,255).astype('uint8'))   # sale end date removed: it may be extended
for i in range(101): im.save(A+f'screens/site_{i:03d}.png')
