"""usage: python draw_poprawki.py out.png "title" base_render.png
Planning overlay for the changes around nr 29 (29A offices, bakery, passages). Edit PLAN and re-run."""
from PIL import Image, ImageDraw, ImageFont
import math, sys
PLAN = dict(
    boss_len=5.0, acc_len=3.4, corr_len=6.0, acc_door=0.78,   # door fraction along the partition, from the 31A wall           # along the 31A wall (m), from the south end of 29A
    passages=[("15E", (-9.35, 15.2)), ("18E/F", (-8.0, 10.15)), ("20/21F", (-7.0, 4.3)), ("13/14C: nr 29 ↔ nr 27", (-12.6, 18.0))],
    removed=[("17K", (3.0, 11.3))],
)
im=Image.open(sys.argv[3] if len(sys.argv) > 3 else 'narutowicza29_podworko.png').convert('RGB'); d=ImageDraw.Draw(im,'RGBA')
U=25; ML,MT,S=60,70,1.35; X0,Y1=-18*U,44*U
P=lambda xm,ym:(ML+(xm*U-X0)*S, MT+(Y1-ym*U)*S)
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; f=ImageFont.truetype(FB,16); fs=ImageFont.truetype(FB,14)
def lab(x,y,t,col):
    bb=d.textbbox((x,y),t,font=f); d.rectangle((bb[0]-3,bb[1]-2,bb[2]+3,bb[3]+2),fill=(255,255,255,220)); d.text((x,y),t,font=f,fill=col)
def door(xm,ym,label,col,dx=18,dy=-10):
    x,y=P(xm,ym); d.ellipse((x-13,y-13,x+13,y+13),outline=col,width=5); lab(x+dx,y+dy,label,col)
def area(pts,label,col,ldx=-55):
    d.polygon([P(*q) for q in pts],fill=col+(85,)); cx=sum(q[0] for q in pts)/len(pts); cy=sum(q[1] for q in pts)/len(pts); x,y=P(cx,cy)
    if label: d.text((x+ldx,y-8),label,font=fs,fill=(0,0,0))
A=(5.3,12.1); B=(1.1,27.5); W0=(0.1,10.8); W1=(-5.5,30.9)
L=math.dist(A,B); ux,uy=(B[0]-A[0])/L,(B[1]-A[1])/L
nx,ny=-uy,ux
if nx>0: nx,ny=-nx,-ny
def cut(t):
    p=(A[0]+ux*t,A[1]+uy*t); dx,dy=W1[0]-W0[0],W1[1]-W0[1]
    den=nx*dy-ny*dx; s=((W0[0]-p[0])*dy-(W0[1]-p[1])*dx)/den
    return p,(p[0]+nx*s,p[1]+ny*s)
t1=PLAN["boss_len"]; t2=t1+PLAN["acc_len"]; t3=t2+PLAN["corr_len"]
c1,c2,c3=cut(t1),cut(t2),cut(t3)
area([A,c1[0],c1[1],W0],"biuro szefowej (%.1f m)"%t1,(200,120,255),ldx=-80)
area([c1[0],c2[0],c2[1],c1[1]],"biuro księgowej (%.1f m)"%PLAN["acc_len"],(80,160,255),ldx=-85)
area([c2[0],c3[0],c3[1],c2[1]],"",(255,230,120))
for c in (c1,c2): d.line((*P(*c[0]),*P(*c[1])),fill=(255,120,0),width=6)
d.line((*P(*c3[0]),*P(*c3[1])),fill=(255,60,0),width=9)
sc=((c3[0][0]+c3[1][0])/2-ux*2.2,(c3[0][1]+c3[1][1])/2-uy*2.2); cx,cy=P(*sc); R=2.0*U*S
d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=(150,150,150,140),outline=(90,90,90),width=3)
for k in range(10):
    a=math.radians(k*36); d.line((cx,cy,cx+R*math.cos(a),cy+R*math.sin(a)),fill=(60,60,60),width=2)
d.ellipse((cx-8,cy-8,cx+8,cy+8),fill=(70,70,70)); lab(cx+R+6,cy-10,"schody na górę",(90,60,0))
mid=lambda c:((c[0][0]+c[1][0])/2,(c[0][1]+c[1][1])/2)
onw=lambda a,b,f_:(a[0]+(b[0]-a[0])*f_-0.3, a[1]+(b[1]-a[1])*f_)
door(*onw(c2[1],c3[1],0.25),"12H: wejście do 29A",(0,150,0),dx=-200,dy=8)
door(c2[0][0]+(c2[1][0]-c2[0][0])*PLAN["acc_door"], c2[0][1]+(c2[1][1]-c2[0][1])*PLAN["acc_door"],"drzwi do księgowej",(0,100,200),dx=20,dy=-34)
door(*onw(W0,c1[1],0.5),"16H: drzwi do biura szefowej",(140,50,210),dx=20,dy=14)
door(c1[0][0]+(c1[1][0]-c1[0][0])*0.60, c1[0][1]+(c1[1][1]-c1[0][1])*0.60,"14/15J: drzwi księgowa ↔ szefowa",(0,130,130),dx=24,dy=-12)
x,y=P(*mid(c3)); lab(x-150,y-34,"ściana po lewej stronie korytarza",(220,50,0))
x,y=P(*mid(c2)); lab(x-40,y-60,"korytarz",(120,90,0))
for nm,(xm,ym) in PLAN["removed"]:
    x,y=P(xm,ym); d.line((x-15,y-15,x+15,y+15),fill=(230,0,0),width=6); d.line((x-15,y+15,x+15,y-15),fill=(230,0,0),width=6); lab(x+20,y-2,nm+": likwidujemy",(200,0,0))
area([(-11.0,10.2),(-5.1,10.1),(-6.5,15.8),(-7.4,15.6),(-12.0,14.7)],"PIEKARNIA",(255,190,80))
area([(-5.1,10.1),(-4.2,10.3),(-3.1,5.2),(-9.6,3.7),(-9.8,4.5),(-10.7,8.7),(-11.0,10.2)],"zaplecze",(255,225,160))
area([(-9.6,3.7),(-3.1,5.2),(-1.2,5.6),(-1.8,-6.0),(-7.3,-7.4)],"sklep (Delikatesy)",(255,240,120))
door(-5.9,13.0,"16G: wejście do piekarni",(190,100,0),dx=-245,dy=26)
x,y=P(-5.5,13.0); d.rectangle((x-66,y-52,x+30,y-30),fill=(250,240,200),outline=(150,100,20),width=2); d.text((x-60,y-50),"PIEKARNIA",font=fs,fill=(120,60,0))
pink=(210,0,130)
offs={"15E":(-120,-44),"18E/F":(-110,14),"20/21F":(-110,-6),"13/14C: nr 29 ↔ nr 27":(-230,-64)}
for nm,(xm,ym) in PLAN["passages"]:
    dx,dy=offs.get(nm,(18,-10)); door(xm,ym,nm,pink,dx=dx,dy=dy)
for (xm,ym,tt) in ((-10.4,22.0,"nr 29 (tył)"),(-16.4,16.8,"nr 27")):
    x2,y2=P(xm,ym); bb=d.textbbox((x2,y2),tt,font=fs); d.rectangle((bb[0]-2,bb[1]-1,bb[2]+2,bb[3]+1),fill=(255,255,255,210)); d.text((x2,y2),tt,font=fs,fill=(60,40,20))
d.rectangle((0,0,im.width,36),fill=(255,255,255)); d.text((10,8),sys.argv[2],font=ImageFont.truetype(FB,18),fill=(0,0,0))
im.crop((0,0,im.width,1650)).save(sys.argv[1])
