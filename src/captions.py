"""One-word captions + news lower third as transparent PNG per frame (1080x1920)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from timeline import *; from PIL import Image,ImageDraw,ImageFont,ImageFilter
A=os.path.dirname(os.path.abspath(__file__))+'/../assets/'; import soundfile as sf
HOT={'THIS','Amino','Club','DAVE','THREE','TIMES','AFFORDABLE!','PEPGEEKZ','PRICES','CLOSES','SAME','CLOSES','STOPPED','BATCH','NUMBERS','3X','TESTED','AFFORDABLE','PRICES!','PepGeekz!','WHAT?!','NEWS!','SHUT','DOWN!','GOTTA','GARY!','PEPGEEKZ!','PepGeekz.','PepGeekz','.com','what?','website!'}
F=lambda s,n='NunitoBlack':ImageFont.truetype(A+f'fonts/{n}.ttf',s)
cues=[]
for n,t in VO.items():
    pass
    d=sf.info(A+f'vo/{n}.wav').duration; ws=WORDS[n].split(); wt=[len(w.strip('.,!?…'))+2.2+(2.5 if w[-1] in '.!?,…' and i<len(ws)-1 else 0) for i,w in enumerate(ws)]; s=sum(wt); a=t
    for w,x in zip(ws,wt): cues.append((a,a+d*x/s,w)); a+=d*x/s
def frame(i):
    T=(i+.5)/FPS; im=Image.new('RGBA',(1080,1920)); dr=ImageDraw.Draw(im)
    if 9.65<=T<12.6:
        k=min(1,(T-9.65)/.15); x=int(-1080*(1-k)); dr.rectangle((x,1500,x+1080,1630),fill='#c4101c'); dr.rectangle((x,1630,x+1080,1700),fill='#0d1a38'); dr.text((x+40,1565),'BREAKING NEWS',font=F(88),fill='white',anchor='lm'); dr.text((x+40,1665),'AMINO CLUB SHUTS DOWN  •  TOWN IN PANIC',font=F(40),fill='#ffe08a',anchor='lm')
    Y=1560 if 20.1<=T<24.72 else 1304      # keep the homepage clear
    for a,b,w in cues:
        if a<=T<b and True:
            w=w.strip(',.…') if w not in HOT|{'Because…'} else w.rstrip('.'); p=min(1,(T-a)/.07); s=int(92*(.82+.18*p)); hot=w in HOT or w+'.' in HOT
            sh=Image.new('RGBA',im.size); ImageDraw.Draw(sh).text((540,Y+6),w,font=F(s),fill=(0,0,0,210),anchor='mm',stroke_width=12,stroke_fill=(0,0,0,210)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
            ImageDraw.Draw(im).text((540,Y),w,font=F(s),fill='#ffd84a' if hot else 'white',anchor='mm',stroke_width=7,stroke_fill='#23262e')
    return im
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    for i in range(round(SHOTS[-1][2]*FPS)): frame(i).save(f'{sys.argv[1]}/{i:04d}.png',compress_level=1)
