"""Word captions + closing logo, transparent PNG per frame (1080x1920)."""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from timeline import *; from PIL import Image,ImageDraw,ImageFont,ImageFilter; import soundfile as sf
A=H+'/../../assets/'; F=lambda s,n='NunitoBlack':ImageFont.truetype(A+f'fonts/{n}.ttf',s); T0={s:a for s,a,b in SHOTS}
YY=dict(phone=850,door=1130,vial1=250,vial2=250,vial3=190,open=250,told=1500)
cues=[]
for n,t in VO.items():
    d=sf.info(A+f'vo/{n}.wav').duration; ws=WORDS[n].split(); wt=[len(w.strip('.,!?'))+2.2+(2.5 if w[-1] in '.!?,' and i<len(ws)-1 else 0) for i,w in enumerate(ws)]; s=sum(wt); a=t
    for w,x in zip(ws,wt): cues.append((a,a+d*x/s,w)); a+=d*x/s
logo=Image.open(A+'logow.png').convert('RGBA'); logo=logo.crop(logo.getbbox())
def put(im,w,Y,s,c,font='NunitoBlack'):
    sh=Image.new('RGBA',im.size); ImageDraw.Draw(sh).text((540,Y+6),w,font=F(s,font),fill=(0,0,0,210),anchor='mm',stroke_width=12,stroke_fill=(0,0,0,210)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5))); ImageDraw.Draw(im).text((540,Y),w,font=F(s,font),fill=c,anchor='mm',stroke_width=7,stroke_fill='#23262e')
def frame(i):
    T=(i+.5)/FPS; im=Image.new('RGBA',(1080,1920)); sh=[s for s,a,b in SHOTS if a<=T<b][0]; Y=YY.get(sh,1304)
    for a,b,w in cues:
        if a<=T<b: hot=len(w.strip('.,?!'))>2 and w.upper()==w; p=min(1,(T-a)/.07); put(im,w.strip(',.'),Y,int(92*(.82+.18*p)),'#ffd84a' if hot else 'white')
    if T>=LOGO:
        p=min(1,(T-LOGO)/.3); q=1+2.7*(p-1)**3+1.7*(p-1)**2; g=Image.new('L',(1,1920)); g.putdata([int(215*p*max(0,1-y/620)**.8) for y in range(1920)]); im.paste(Image.new('RGBA',im.size,(4,10,36,255)),(0,0),g.resize(im.size))
        w=max(2,int(760*q)); l=logo.resize((w,int(w*logo.height/logo.width)),Image.LANCZOS); im.alpha_composite(l,(540-w//2,245-l.height//2)); ImageDraw.Draw(im).text((540,245+int(logo.height*760/logo.width/2)+52),'pepgeekz.com',font=F(58,'MontMed'),fill=(255,255,255,int(255*p)),anchor='mm')
    return im
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    for i in range(round(SHOTS[-1][2]*FPS)): frame(i).save(f'{sys.argv[1]}/{i:04d}.png',compress_level=1)
