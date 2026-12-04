import os, sys
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import struct
im=Image.open(sys.argv[1]  # your own photo of the facade of nr 29 (not included)).convert('RGB')
c=im.crop((520,90,1180,660)); px=c.load(); src=c.copy(); sp=src.load()
def fill(x0,y0,x1,y1):
    for y in range(y0,y1):
        for x in range(x0,x1): px[x,y]=sp[595+(x%42),y]
fill(20,440,131,540); fill(20,462,236,540); fill(383,495,596,540)
fac=c.crop((25,110,642,540)).copy()          # 617 x 430
FW,FH=fac.size; fp=fac.load(); clean=fac.copy(); cp=clean.load()
# --- historic ground floor (~1910): rusticated band, tiled from the clean pier (fac x 570..612, y 305..430)
for y in range(292,FH):
    for x in range(FW):
        fp[x,y]=cp[570+(x%42), 305+((y-292)%125)]
d=ImageDraw.Draw(fac)
d.rectangle((0,412,FW,FH),fill=(118,116,110)); d.line((0,412,FW,412),fill=(80,78,74),width=2)   # plinth
TOP=336.0
def X(f): return f*FW
def Y(z): return (1-z/TOP)*FH
UNITS=437.0                                   # facade length in map units
FRAME=(95,60,42); STONE=(200,196,186)
OPEN=[(0.113,39,22,73,"glass"),(0.227,40,0,70,"door"),(0.372,37,22,73,"glass"),(0.519,49,0,77,"gate"),(0.660,40,0,70,"door"),(0.856,69,20,73,"glass")]
for (f,w,zb,zt,kind) in OPEN:
    a,b=X(f-w/2/UNITS),X(f+w/2/UNITS); t,u=Y(zt),Y(zb)
    if kind=="gate":
        r=(b-a)/2+8
        d.pieslice((a-8,t-r,b+8,t+r),180,360,fill=STONE)               # stone arch over the gate
        d.pieslice((a-2,t-r+6,b+2,t+r-6),180,360,fill=(30,30,32))
        for k in range(-6,7):                                          # wrought-iron lattice in the arch
            cxk=(a+b)/2+k*(b-a)/12
            d.line((cxk-(r-6),t,cxk+(r-6),t-(r-6)),fill=(70,70,74),width=1)
            d.line((cxk+(r-6),t,cxk-(r-6),t-(r-6)),fill=(70,70,74),width=1)
        d.pieslice((a-8,t-r,b+8,t+r),180,360,outline=(160,156,148))
        d.rectangle((a-8,t,b+8,u),fill=STONE); d.rectangle((a-2,t,b+2,u),fill=(25,25,28))
        continue
    d.rectangle((a-8,t-8,b+8,u+(0 if zb==0 else 6)),fill=STONE)
    d.rectangle((a-4,t-4,b+4,u),fill=FRAME)
    d.rectangle((a,t,b,u),fill=(25,25,28))
    if kind=="glass":
        d.rectangle((a-11,u+2,b+11,u+8),fill=(160,95,70))              # brick-red window sill
    if kind=="door":
        d.rectangle((a-4,t-16,b+4,t-6),fill=FRAME); d.rectangle((a,t-14,b,t-8),fill=(70,85,100))   # transom
# drain pipe and a small box on the pier, as on today's facade
d.rectangle((X(0.592)-2,292,X(0.592)+2,FH),fill=(170,170,168))
# --- signs on top (fac coordinates)
FB='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
def fit(text,maxw,start):
    s=start
    while s>6:
        f=ImageFont.truetype(FB,s); b=d.textbbox((0,0),text,font=f)
        if b[2]-b[0]<=maxw: return f,b
        s-=1
    return f,b
x0,y0,x1,y1=int(X(0.05)),296,int(X(0.43)),328
d.rectangle((x0,y0,x1,y1),fill=(245,205,40)); d.rectangle((x0,y0,x1,y1),outline=(150,110,20),width=2)
f,b=fit("Delikatesy u Teresy",x1-x0-12,22); tw,th=b[2]-b[0],b[3]-b[1]
d.text(((x0+x1)/2-tw/2-b[0],(y0+y1)/2-th/2-b[1]),"Delikatesy u Teresy",font=f,fill=(25,20,15))
cx=int(X(0.519)); x0,y0,x1,y1=cx-135,256,cx+135,288
d.rectangle((x0+3,y0+3,x1+3,y1+3),fill=(60,60,60))
d.rectangle((x0,y0,x1,y1),fill=(18,28,70)); d.rectangle((x0,y0,x1,y1),outline=(120,200,255),width=2)
f,b=fit("KLUB KOMPUTEROWY TCC",x1-x0-14,22); tw,th=b[2]-b[0],b[3]-b[1]
d.text((cx-tw/2-b[0],(y0+y1)/2-th/2-b[1]),"KLUB KOMPUTEROWY TCC",font=f,fill=(130,230,255))
# --- to Quake 2 palette + mips
pal=bytes.fromhex(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pal.hex")).read().strip())
pimg=Image.new('P',(1,1)); pimg.putpalette(list(pal[:224*3])+list(pal[:3])*32)
W,H=512,368; mips=[]
for m in range(4):
    w,h=W>>m,H>>m; r=fac.resize((w,h),Image.LANCZOS)
    if m==0: r=r.filter(ImageFilter.UnsharpMask(1,40,2))
    q=r.quantize(palette=pimg,dither=Image.Dither.FLOYDSTEINBERG if m<2 else Image.Dither.NONE)
    mips.append(bytes(v if v<224 else 0 for v in q.tobytes()))
    if m==0:
        p=Image.frombytes('P',(w,h),mips[0]); p.putpalette(pal); p.convert('RGB').save('n29_preview.png')
offs=[];o=100
for b_ in mips: offs.append(o); o+=len(b_)
open(os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures", "miasto"), "n29.wal"),'wb').write(struct.pack("<32sII4I32sIII",b"miasto/n29",W,H,*offs,b"",0,0,0)+b''.join(mips))
print("ok")
