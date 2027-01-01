FPS=24
# shot, start, end
SHOTS=[('town',0,2.45),('bob',2.45,5.0),('linda',5.0,7.6),('dave2',7.6,10.55),('ask',10.55,12.0),('closed',12.0,13.3),('email',13.3,14.6),('wake',14.6,17.4),('read',17.4,20.05),('sale',20.05,23.2),('one',23.2,26.85),('out',26.85,30.0)]
# voice line -> start time
VO=dict(n1=.06,n2=2.55,n3=5.05,n4=7.65,n5=10.6,q1=13.4,n6=14.65,n7=17.45,n7b=21.36,n8=23.24,q2=25.15,n9=26.95,n10=28.95)
WORDS=dict(n1="In this town, you NEVER ask the website questions.",n2="Bob asked for a BATCH NUMBER. His lights went OUT.",n3="Linda asked who TESTED it. Her door DISAPPEARED.",n4="Dave asked why it COST so much. We don't talk about Dave.",
n5="Last night, Gary asked ALL THREE. The website CLOSED.",q1="It was ONE email!",n6="Then his laptop turned on by ITSELF. PEPGEEKZ.",n7="BATCH NUMBERS, right there. Everything tested THREE TIMES. Even a HOLIDAY SALE!",n7b="Nobody here had ever seen a SALE.",n8="So Gary asked one MORE question.",q2="Why doesn't EVERYONE use this?",n9="Every light in town went OUT.",n10="Because…")
# moments inside shots that sound and picture share
AT=dict(bob=4.0,linda=6.5,dave=9.35,laptop=16.0,crowd=21.3,dark=27.15,back=29.7)
