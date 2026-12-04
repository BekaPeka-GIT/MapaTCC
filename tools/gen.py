W="e1u1/metal6_1"; FL="e1u1/floor3_1"; CE="e1u1/ceil1_1"; ST="e1u1/metal3_5"; RL="e1u1/metal2_1"
brushes=[]
def box(x1,y1,z1,x2,y2,z2,t=W):
    f=lambda a,b,c: "( %d %d %d ) ( %d %d %d ) ( %d %d %d )"%(a+b+c)
    L=[f((x1,y1,z1),(x1,y1+1,z1),(x1,y1,z1+1)),
       f((x1,y1,z1),(x1,y1,z1+1),(x1+1,y1,z1)),
       f((x1,y1,z1),(x1+1,y1,z1),(x1,y1+1,z1)),
       f((x2,y2,z2),(x2,y2+1,z2),(x2+1,y2,z2)),
       f((x2,y2,z2),(x2+1,y2,z2),(x2,y2,z2+1)),
       f((x2,y2,z2),(x2,y2,z2+1),(x2,y2+1,z2))]
    brushes.append("{\n"+"".join("%s %s 0 0 0 1 1 0 0 0\n"%(p,t) for p in L)+"}\n")
X,Y,Z=1792,768,400; T=16
# zewnętrzna skorupa
box(-T,-T,-T,X+T,Y+T,0,FL); box(-T,-T,Z,X+T,Y+T,Z+T,CE)
box(-T,-T,0,0,Y,Z); box(X,-T,0,X+T,Y,Z); box(0,-T,0,X,0,Z); box(-T,Y,0,X+T,Y+T,Z)
# sufit R1 (lity blok nad komnatą 1)
box(0,0,192,576,Y,Z,CE)
# strop R2 = podłoga komnaty górnej
box(592,0,192,1168,Y,224,FL)
# ściana W1 (x576-592) z przejściem y320-448, wys. 128
box(576,0,0,592,320,Z); box(576,448,0,592,Y,Z); box(576,320,128,592,448,Z)
# ściana W2 (x1168-1184): dolne przejście y128-256, górne y576-704 na wys. 224-352
box(1168,0,0,1184,128,Z)
box(1168,256,0,1184,576,Z)
box(1168,704,0,1184,Y,Z)
box(1168,128,128,1184,256,Z)          # nadproże dolne (do sufitu)
box(1168,576,0,1184,704,224)          # pod górnym przejściem
box(1168,576,352,1184,704,Z)          # nadproże górne
# schody wzdłuż wschodniej ściany (x1664-1792), 14 stopni po 16
for i in range(1,15):
    box(1664,64+32*(i-1),0,1792,512,16*i,ST)
# balkon / podest
box(1184,512,208,1792,Y,224,FL)
# barierka balkonu
box(1184,512,224,1664,520,256,RL)
out=['{\n"classname" "worldspawn"\n"message" "Komnaty i schody"\n"sky" "unit1_"\n']+brushes+['}\n']
ents=[("info_player_start",(128,384,24),{"angle":"0"}),
 ("light",(288,384,160),{"light":"300"}),("light",(288,120,160),{"light":"200"}),("light",(288,650,160),{"light":"200"}),
 ("light",(880,384,160),{"light":"300"}),("light",(880,120,160),{"light":"200"}),("light",(880,650,160),{"light":"200"}),
 ("light",(1440,300,360),{"light":"400"}),("light",(1440,250,120),{"light":"300"}),("light",(1500,640,360),{"light":"300"}),
 ("light",(880,384,370),{"light":"350"}),("light",(700,640,370),{"light":"250"}),("light",(1050,120,370),{"light":"250"}),
 ("weapon_shotgun",(880,384,24),{}),("item_armor_jacket",(1440,384,24),{}),
 ("item_health",(700,640,248),{}),("ammo_shells",(1050,120,248),{}),
 ("monster_soldier_light",(1440,200,24),{"angle":"180"}),
 ("monster_soldier",(760,200,248),{"angle":"0"}),
]
for c,(x,y,z),kv in ents:
    out.append('{\n"classname" "%s"\n"origin" "%d %d %d"\n'%(c,x,y,z)+"".join('"%s" "%s"\n'%kv_ for kv_ in kv.items())+'}\n')
open("C:/Games/Quake2/baseq2/maps/komnaty.map","w",newline="\r\n").write("// Komnaty i schody - Quake 2\n"+"".join(out))
print(len(brushes),"brył")
