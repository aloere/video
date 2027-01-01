FPS=24
# shot, start, end
SHOTS=[('town',0,2.2),('desk',2.2,3.4),('screen',3.4,4.7),('wait',4.7,5.7),('jump',5.7,6.8),('paper',6.8,7.6),('scream',7.6,8.5),('car',8.5,9.6),
('reporter',9.6,11.0),('heli',11.0,12.6),('gotta',12.6,14.2),('door',14.2,15.4),('found',15.4,16.9),('reveal',16.9,18.3),('pep',18.3,19.2),('what',19.2,20.1),
('site',20.1,24.72),('man',24.72,26.6),('crew',26.6,28.35),('dave',28.35,29.2),('loop',29.2,30.0)]
# voice line -> start time
VO=dict(s1=.06,g1=4.78,j1=6.55,r1=9.65,g2=12.7,f1=15.1,f2=18.35,g4=19.25,f5=20.15,g5=24.72,n3=26.62,n7=28.38,n8=29.26)
WORDS=dict(s1="In this town, everyone uses the SAME website. Nobody asks what happens if it CLOSES.",g1="Wait, WHAT?!",j1="Bob stopped reading. Linda stopped walking. Dave just STOPPED.",
r1="BREAKING NEWS! Amino Club has SHUT DOWN!",g2="There's GOTTA be another website!",f1="GARY! GARY! I think I found something!",f2="PEPGEEKZ!",g4="Pep… what?",
f5="They show the BATCH NUMBERS, everything's tested THREE TIMES, and it's actually AFFORDABLE!",g5="Man, let me look at the website first!",n3="Now everyone uses PEPGEEKZ.",n7="Even DAVE.",n8="Because…")
SHOTS=SHOTS[:-3]+[('crew',26.6,28.2),('dave',28.2,29.25),('loop',29.25,30.0)]; VO.pop('n7'); VO.pop('n8'); VO['d1']=28.22; WORDS['d1']='So what if THIS one closes?'
