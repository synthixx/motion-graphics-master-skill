"""Barish: the wet lane at eye level, a real walking figure under the umbrella. figure.abc comes from figure.py"""
import sys, math, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from plate import *
from plate import _obj
s = Stage(Path(__file__).parent/"plates/lane", fps=30, start=0, end=2.3, size=(1080,1920), samples=24, exposure=.45)
R = random.Random(4)
s.hdri("kloofendal_overcast_puresky", 1.15, turn=70); s.sun(1.3, "#FFF1DC", 14).rotation_euler = (math.radians(36), math.radians(18), 0)

def plaster(c, tex="beige_wall_001"): return pbr(tex, 260, tint=c, relief=1.2)
def wood(c): return pbr("weathered_brown_planks", 120, tint=c, up=True, wet=.3, puddle=0, relief=1.4)
# ---- wet paving
g = pbr("cobblestone_pavement", 210, tint="#A89F93", wet=.7, puddle=.47, relief=1.3)
ground(g,4000)

# ---- the street kit: facades that face the lane (side = -1 left, +1 right), y grows away from the camera
glassm=material("pane","#3C4A50",rough=.06,coat=.6); dark=material("dark","#2C2621",rough=.7); iron=material("iron","#2E3133",rough=.45,metal=.6); stone=pbr("clay_plaster",200,tint="#D9CFC0")
def put(o,x,y,z,rz=0): o.location=(x,y,z); o.rotation_euler=(0,0,rz); return o
def window(side,X,y,z,w,hh,shut,open_=.0):
    fr=material("frame","#EFE8DB",rough=.6); d=-side
    put(box((5,w+14,hh+14),fr,.8),X+d*2,y,z); put(box((5.6,w,hh),glassm,.2),X+d*2.2,y,z); put(box((6.6,4,hh),fr,.3),X+d*2.3,y,z); put(box((6.6,w,3.5),fr,.3),X+d*2.3,y,z+hh*.18); put(box((14,w+24,6),stone,1),X+d*6,y,z-hh/2-9)
    for k in (-1,1):                                             # louvred shutters folded back on the wall
        c=w/2*.98; S=box((3.4,c,hh+4),shut,.6); put(S,X+d*4.5,y+k*(w/2+c/2+3),z)
        for i in range(int(hh/9)): put(box((1.6,c-9,5.4),shut,.4),X+d*6.6,y+k*(w/2+c/2+3),z-hh/2+7+i*9)
def door(side,X,y,col):
    d=-side; fr=material("frame2","#D9CFBE",rough=.7); put(box((9,124,236),fr,1),X+d*2,y,118); put(box((9.5,100,214),wood(col),.8),X+d*2.6,y,107)
    for a in (-1,1):
        for z in (58,150): put(box((3,36,62 if z<100 else 84),wood(col),1.6),X+d*8,y+a*24,z)
    put(ball(2.6,brass()),X+d*11,y+6,104); put(box((34,130,14),stone,1.5),X+d*17,y,7)
def house(side,y0,y1,H,c,shut,dcol,seed):
    r=random.Random(seed); X=side*152; m=plaster(c,("beige_wall_001","clay_plaster","blue_plaster_weathered")[seed%3]); W=y1-y0; put(box((240,W,H),m,1.5),X+side*120,(y0+y1)/2,H/2); put(box((6,W,64),pbr("clay_plaster",160,tint="#9C9084",wet=.4,puddle=0),1),X-side*1.5,(y0+y1)/2,32); put(box((26,W+6,14),stone,2),X-side*8,(y0+y1)/2,H-30); put(box((14,W,8),stone,1),X-side*4,(y0+y1)/2,300)
    n_=max(1,int(W/210))
    for i in range(n_):
        y=y0+W*(i+.5)/n_
        if i==seed%n_: door(side,X,y,dcol)
        else: window(side,X,y,160,78,112,shut)
        window(side,X,y,420,80,130,shut)
    p=tube([(X-side*7,y1-12,H-40),(X-side*7,y1-12,200),(X-side*7,y1-12,12)],4.2,iron)
g1,g2,g3,g4=[material("shut",c,rough=.55) for c in ("#5E8C7E","#3F6F8C","#B5563C","#7C8F55")]
house(-1,-260,190,640,"#E9C9A0",g1,"#7A4A2C",1); house(-1,196,560,560,"#DDE3DC",g2,"#2F6B78",2); house(-1,566,1040,690,"#E6B79A",g4,"#8A5A34",4); house(-1,1046,1500,600,"#EADFC9",g1,"#4F7A5C",3)
house(1,-300,120,600,"#E4E0D3",g3,"#376D74",1); house(1,126,540,700,"#F0D9AE",g2,"#87502E",3); house(1,546,980,580,"#CFDCDD",g3,"#9A6234",2); house(1,986,1500,660,"#E8C4A6",g4,"#33606B",5)
leaf=material("leafg","#6E9C4E",rough=.45,sss=.1); X_=1640                                                   # the lane ends in an arch with light behind it and a tree over the wall
end=plaster("#F1E3C8"); [put(box((w_,50,h_),end,2),x_,X_,z_) for x_,w_,h_,z_ in ((-118,120,560,280),(118,120,560,280),(0,130,250,435))]
for i in range(9): a=math.pi*i/8; put(box((16,54,26),stone,1.5),math.cos(a)*58,X_-3,252+math.sin(a)*56).rotation_euler=(0,math.pi/2-a,0)
for _ in range(420): f=ball(1,leaf,(26,10,1.4)); f.location=(R.gauss(30,95),X_+R.uniform(30,220),R.gauss(640,70)); f.rotation_euler=(R.uniform(-.9,.9),R.uniform(-.9,.9),R.uniform(0,6.28))
# tin roof with a striped cloth, wires, a tea cart, a bicycle, plants
tin=pbr("corrugated_iron",120,wet=.5,puddle=0); 
for i in range(17): t=tube([(152,300+i*11,252),(62,300+i*11,226)],3.2,tin)
for k in range(5): tube([(-150,60+k*230,520+R.uniform(-60,60)),(0,70+k*230,470+R.uniform(-40,30)),(150,90+k*230,540+R.uniform(-60,60))],1.1,dark)
pot=material("terra","#B8623C",rough=.75)
for x,y,k in ((-128,96,1.),(-120,140,.75),(126,-20,.9),(128,640,1.1),(-126,640,1.)):
    put(lathe([(0,0),(11*k,0),(15*k,26*k),(17*k,27*k),(17*k,31*k),(13*k,31*k),(12*k,24*k),(0,24*k)],pot),x,y,0)
    for _ in range(46): a=R.uniform(0,6.28); q_=R.uniform(3,17)*k; f=ball(1,leaf,(7*k,2.6*k,.35)); f.location=(x+math.cos(a)*q_,y+math.sin(a)*q_,(34+R.uniform(0,34))*k); f.rotation_euler=(R.uniform(-.7,.7),R.uniform(-.9,.5),a)
cart=wood("#3F7C80"); put(box((70,120,48),cart,2),108,430,62); put(box((78,130,5),wood("#C98B4A"),1),108,430,88); st=steel(); put(lathe([(0,0),(15,0),(17,10),(15,22),(8,28),(8,30),(0,33)],st),104,404,91); put(lathe([(0,0),(12,0),(12,20),(13,21),(0,21)],st),110,446,91)
for y in (386,474): w_=tube([(math.cos(a)*26,0,math.sin(a)*26) for a in [i*6.2832/16 for i in range(17)]],2.2,dark); put(w_,70,y,27,math.pi/2)
def wheel(x,y): o=tube([(0,math.cos(a)*33,math.sin(a)*33) for a in [i*6.2832/24 for i in range(25)]],1.7,dark); put(o,x,y,34); [put(tube([(0,0,0),(0,math.cos(a)*32,math.sin(a)*32)],.25,st),x,y,34) for a in [i*6.2832/14 for i in range(14)]]
wheel(-124,300); wheel(-124,402); bk=material("bike","#C2452D",rough=.3,coat=.6)
for P in ([(-124,300,34),(-124,345,30),(-124,330,82),(-124,300,34)],[(-124,345,30),(-124,388,84),(-124,330,82)],[(-124,402,34),(-124,386,92),(-124,380,98)]): 
    for a,b_ in zip(P,P[1:]): tube([a,b_],1.5,bk)
put(box((12,24,5),dark,2),-124,328,92); tube([(-140,380,100),(-124,384,102),(-108,380,100)],1.1,st)

def prop(n, x, y, z=0, turn=0, k=1., only=None): o = model(n, only=only, scale=k); o.location = (x, y, z); o.rotation_euler = (0, 0, math.radians(turn)); return o
prop("wooden_crate_01", 118, 205, 0, 12); prop("wooden_crate_01", 122, 262, 0, -7); prop("wicker_basket_01", 118, 206, 40, 20); prop("exterior_aircon_unit", 128, 160, 330, 90); prop("exterior_aircon_unit", -128, 720, 350, -90); prop("planter_pot_clay", -124, 190, 0, 0)
prop("vintage_electric_kettle", 100, 462, 91, 40)

# ---- the umbrella and the one who carries it, seen from behind
yel=material("nylon","#F2B01E",rough=.42,coat=.25,sss=.25,sss_color="#FFC94A"); RIB=8
def canopy(Rr=52,H=25):
    v,f,nr,nt=[],[],16,14; N=RIB*nt
    for i in range(nr+1):
        u=i/nr
        for j in range(N): fr=(j%nt)/nt; b_=math.sin(math.pi*fr); a=2*math.pi*j/N; rr=Rr*u*(1-.085*b_*u*u); v.append((rr*math.cos(a),rr*math.sin(a),H*math.cos(u*1.42)-H*math.cos(1.42)-2.6*b_*u*(1.15-u)*1.6))
    for i in range(nr): f+=[(i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N) for j in range(N)]
    return _obj("umbrella",v,f,yel)
umb=bpy.data.objects.new("umb",None); bpy.context.collection.objects.link(umb); c=canopy(); parts=[c]
for k in range(RIB): a=2*math.pi*k/RIB; parts.append(tube([(52*u*math.cos(a),52*u*math.sin(a),25*math.cos(u*1.42)-25*math.cos(1.42)-.6) for u in [i/8 for i in range(9)]],.32,st)); parts.append(ball(.9,wood("#8A5A30"))); parts[-1].location=(52.6*math.cos(a),52.6*math.sin(a),0)
parts+= [tube([(0,0,28),(0,0,-62)],.8,st),tube([(0,0,-60),(0,0,-76),(3,0,-81),(7,0,-80),(8,0,-74)],[1.5]*5,wood("#9A6232")),tube([(0,0,20),(0,0,30)],[1.6,.5],wood("#8A5A30"))]
bead=material("bead","#FFFFFF",rough=.02,trans=1,ior=1.33); beads=[]                # rain standing on the cloth, running to the rim between the ribs
for i in range(340):
    a=R.uniform(0,6.283); u=R.random()**.6; fr=(a/(2*math.pi)*RIB)%1; b_=math.sin(math.pi*fr); rr=52*u*(1-.085*b_*u*u); q=R.uniform(.16,.46)*(1+.6*u); o=ball(1,bead,(q,q,q*.55)); o.location=(rr*math.cos(a),rr*math.sin(a),25*math.cos(u*1.42)-25*math.cos(1.42)-2.6*b_*u*(1.15-u)*1.6+.05); o.rotation_euler=(-math.sin(a)*-.6*u,math.cos(a)*.9*u,0); beads.append(o)
parts+=beads
for o in parts: o.parent=umb
import json
FIG = Path(__file__).parent / "plates/figure"; J = json.loads((FIG / "figure.json").read_text()); bpy.ops.wm.alembic_import(filepath=str(FIG / "figure.abc"), as_background_job=False, set_frame_range=False); who = list(bpy.context.selected_objects)
walk = bpy.data.objects.new("walk", None); bpy.context.collection.objects.link(walk); X0, Y0 = 4, 10
walk.scale = (100,) * 3; walk.rotation_euler = (0, 0, math.pi); walk.location = (X0, Y0, 0)
kurta = pbr("rough_linen", 34, tint="#2E7F86", rough=1.05, relief=.6); trouser = pbr("cotton_jersey", 26, tint="#EFE9DC", relief=.5); skin = material("skin", "#A9714E", rough=.5, sss=.25, sss_color="#C4603A")
boot = bumpy(material("rubber", "#2F4A3A", rough=.28, coat=.4), scale=.5, strength=.1, dist=.1)
for o in who:
    if not o.parent: o.parent = walk
    if o.type != "MESH": continue
    k = (o.name + " " + (o.parent.name if o.parent else "")).lower(); mt = kurta if "kurta" in k or "sleeve" in k else boot if "boot" in k else trouser if "leg" in k else skin
    o.data.materials.clear(); o.data.materials.append(mt); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
for c_ in bpy.data.cache_files: c_.frame_offset = -J["pre"]                       # film frame 0 = the first walking frame
def at(k, t):
    i = min(J["n"] - .001, max(0, t * 30)); a, b_ = J[k][int(i)], J[k][int(i) + 1]; u = i - int(i); x, y, z = (a[q] * (1 - u) + b_[q] * u for q in range(3)); return X0 - 100 * x, Y0 - 100 * y, 100 * z
def Y(t): return at("hips", t)[1]
def umb_at(t): x, y, z = at("hips", t); return dict(loc=(x + 3, y - 20, z + 56), rot=(52 + 2 * math.sin(t * 5), -8 + 2 * math.sin(t * 6.1), 14 + 5 * math.sin(t * 1.3)))
s.animate(umb, umb_at)

# ---- rain: long drops that fall, plus the small crowns where they land
drop=material("drop","#F6FAFF",rough=.05,trans=.75,ior=1.33); V,F=[],[]
RN=[(R.uniform(-140,140),R.uniform(-90,900),R.uniform(0,700)) for _ in range(800)]
def quad(x,y,z,L,w): i=len(V); V.extend([(x-w,y,z),(x+w,y,z),(x+w*.6,y,z+L),(x-w*.6,y,z+L)]); F.append((i,i+1,i+2,i+3))
for x,y,z in RN: quad(x,y,z,13+R.uniform(0,9),.10+.00012*max(0,y))
em=bpy.data.materials.new("rain"); em.use_nodes=True; nt=em.node_tree; nt.nodes.clear(); tr=nt.nodes.new("ShaderNodeBsdfTransparent"); e_=nt.nodes.new("ShaderNodeEmission"); e_.inputs[0].default_value=(1,1,1,1); e_.inputs[1].default_value=1.0; mx=nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value=.26; nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e_.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
rain=_obj("rain",V,F,em,smooth=False); rain.visible_shadow=False
def fall(t):
    co=[]
    for x,y,z in RN: zz=(z-820*t)%700; L=16; w=.10+.00012*max(0,y); co+=[x-w,y,zz,x+w,y,zz,x+w*.6,y,zz+L,x-w*.6,y,zz+L]
    rain.data.vertices.foreach_set("co",co); rain.data.update()
s.every_frame(fall)
ripple=material("ripple","#FFFFFF",rough=.03,trans=1,ior=1.33); RP=[]                 # rings where drops land, each on its own clock
for i in range(150):
    o=lathe([(.93,0),(.97,.02),(1,.05),(1.03,.02),(1.07,0)],ripple,seg=40,name="ripple",subdiv=0); o.location=(R.uniform(-135,135),R.uniform(-230,520),.06); RP.append((o,R.random(),R.uniform(.5,.9),R.uniform(5,12)))
def rings_(t):
    for o,ph,per,mx_ in RP: u=((t/per)+ph)%1; k=.4+mx_*u**.7; o.scale=(k,k,max(.02,7*(1-u)))
s.every_frame(rings_)
moving={umb,rain,*parts,*who}
s.still(*[o for o in bpy.data.objects if o.type in("MESH","CURVE") and o not in moving])
s.camera(lambda t: Orbit(target=(6,Y(t),104),dist=290-20*t/2,elev=-7,azim=-5+5*t/2,lens=32,fstop=.05,focus=(4,Y(t)-10,110)))
s.run()
