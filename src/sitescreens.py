"""Laptop screen = browser window with the supplied homepage screenshot, scrolled 0..100 -> site_000..100.png"""
import os; from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/assets/'; W,H,B=1376,800,74
p=Image.open(A+'site/home.png').convert('RGB'); pw=1040; ph=round(p.height*pw/p.width); sharp=p.resize((pw,ph),Image.LANCZOS); wide=p.resize((W,ph)).filter(ImageFilter.GaussianBlur(60)); wide=ImageEnhance.Brightness(wide).enhance(.55)
page=wide.copy(); page.paste(sharp,((W-pw)//2,0)); page=ImageEnhance.Contrast(ImageEnhance.Color(page).enhance(1.25)).enhance(1.12)
F=lambda n,s:ImageFont.truetype(A+f'fonts/{n}.ttf',s); maxy=min(ph-(H-B),round(850*pw/p.width))
for i in range(101):
    im=Image.new('RGB',(W,H),'#dfe3ea'); y=round(maxy*i/100); im.paste(page.crop((0,y,W,y+H-B)),(0,B)); d=ImageDraw.Draw(im)
    for k,c in enumerate(('#f25f57','#fbbd2e','#28c840')): d.ellipse((24+k*30,27,44+k*30,47),fill=c)
    d.rounded_rectangle((330,9,1046,65),28,fill='white'); d.text((688,37),'pepgeekz.com',font=F('MontBlack',40),fill='#1238c8',anchor='mm'); im.save(A+f'screens/site_{i:03d}.png')
