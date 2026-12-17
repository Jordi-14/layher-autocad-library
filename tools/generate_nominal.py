"""Generate reproducible, simplified nominal scaffolding layout models.

The meshes represent nominal layout envelopes and connection centres in mm.
They are deliberately not detailed product, manufacturing, or engineering models.
No inputs other than the constants below are needed.
"""
from pathlib import Path
import math
import csv
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
BLOCS = ROOT / "Blocs"
CAD = ROOT / "CAD"
CAD.mkdir(exist_ok=True)
# Layher France 2021 Notice de montage, p. 19; DIBt Z-8.22-949.
# Catalogue names (e.g. 2.07 m) are rounded, not connection-centre spacings.
SYSTEM_SPANS = (732, 1036, 1088, 1286, 1400, 1572, 2072, 2572, 3072)
METRIC_SPANS = (500, 1000, 1500, 2000, 2500, 3000)
# The six original standard bay sizes plus 1.40 m and half bays.
SPANS = (732, 1088, 1400, 1572, 2072, 2572, 3072)
LEGACY_SPANS = (730, 1090, 1570, 2070, 2570, 3070)
# Explicit manufacturer-listed stage plan-brace module pairs, not all combinations.
PLAN_PAIRS = ((1036,1036),(1036,2072),(2072,2072),(2072,2572),(2572,2572),(2000,2000))
STANDARDS = (500, 1000, 1500, 2000, 2500, 3000, 4000)
DIAGONAL_RISES = (1000, 1500, 2000)
TUBE_LENGTHS = (1000, 1500, 2000, 2500, 3000, 4000, 5000, 6000)
DECK_WIDTHS = (190, 320, 610)

def vec_add(p,q): return tuple(a+b for a,b in zip(p,q))
def vec_sub(p,q): return tuple(a-b for a,b in zip(p,q))
def mul(p,s): return tuple(a*s for a in p)
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
    d=math.sqrt(sum(v*v for v in a))
    if d == 0: raise ValueError("Degenerate axis")
    return mul(a,1/d)
def ring(p,u,v,r,n):
    return [vec_add(p,vec_add(mul(u,r*math.cos(2*math.pi*i/n)),mul(v,r*math.sin(2*math.pi*i/n)))) for i in range(n)]
def cylinder(a,b,r,n=12,cap=True):
    w=unit(vec_sub(b,a))
    u=unit(cross(w,(0,0,1) if abs(w[2])<0.9 else (0,1,0)))
    v=cross(w,u)
    A,B=ring(a,u,v,r,n),ring(b,u,v,r,n)
    out=[]
    for i in range(n):
        j=(i+1)%n
        out.append((A[i],A[j],B[j],B[i]))
        if cap:
            out.extend([(a,A[j],A[i]),(b,B[i],B[j])])
    return out

def annulus(z0,z1,outer,inner,n=16):
    out=[]
    u,v=(1,0,0),(0,1,0)
    A=ring((0,0,z0),u,v,outer,n); B=ring((0,0,z1),u,v,outer,n)
    C=ring((0,0,z0),u,v,inner,n); D=ring((0,0,z1),u,v,inner,n)
    for i in range(n):
        j=(i+1)%n
        out.extend([(A[i],A[j],B[j],B[i]),(C[j],C[i],D[i],D[j]),
                    (A[j],A[i],C[i],C[j]),(B[i],B[j],D[j],D[i])])
    return out

def box(a,b):
    x,y,z=a; X,Y,Z=b
    p=((x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z))
    return [tuple(p[i] for i in ids) for ids in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]

def standard(h,spigot):
    out=cylinder((0,0,0),(0,0,h),24.15,16)
    for z in range(400,h,500):
        out+=annulus(z-5,z+5,60,24.15)
    if spigot:
        out+=cylinder((0,0,h),(0,0,h+spigot),19,12)
    return out

def beam(w,h=0):
    a,b=(0,0,0),(w,0,h)
    u=unit(vec_sub(b,a))
    pa,pb=mul(u,55),vec_sub(b,mul(u,55))
    out=cylinder(pa,pb,24.15,12)
    # Simplified connection envelopes, no wedges or mechanical detail.
    out+=cylinder(a,pa,33,12)+cylinder(pb,b,33,12)
    return out

def u_profile(w, depth, width, bridge=False):
    # The profile is a schematic envelope. Connection centers are exact; flange
    # widths and thicknesses are display choices, not fabrication dimensions.
    a,b=55,w-55; y=width/2; z0=-depth; z1=0
    out=box((a,-y,z0),(b,y,z0+8))
    out+=box((a,-y,z0+8),(b,-y+8,z1))
    out+=box((a,y-8,z0+8),(b,y,z1))
    out+=cylinder((0,0,0),(a,0,0),33,12)+cylinder((b,0,0),(w,0,0),33,12)
    if bridge:
        out+=box((a,-y,z0-35),(b,y,z0-27))
    return out

def event_deck(length,width):
    # Origin: middle of short edge at the top plane. Depth and ribs are schematic.
    y=width/2
    return (box((0,-y,-16),(length,y,0))+
            box((0,-y,-100),(length,-y+30,-16))+
            box((0,y-30,-100),(length,y,-16))+
            box((0,-y+30,-100),(30,y-30,-16))+
            box((length-30,-y+30,-100),(length,y-30,-16)))

def deck(length,width):
    # Approximate envelope with edge ribs; no perforations or hooks.
    y=width/2
    out=box((0,-y,0),(length,y,8))
    out+=box((0,-y,-52),(length,-y+18,0))
    out+=box((0,y-18,-52),(length,y,0))
    out+=box((0,-y+18,-36),(32,y-18,0))
    out+=box((length-32,-y+18,-36),(length,y-18,0))
    return out

parts=[]
def add(code,kind,span,rise,spigot,en,ca,ports,mesh,group,dimensions,pair=None):
    name="LY_"+code.replace("-","_")
    parts.append(dict(code=code,name=name,kind=kind,span=span,rise=rise,spigot=spigot,
                      description=f"{en} / {ca}",ports=ports,mesh=mesh,group=group,dimensions=dimensions,pair=pair))

add("MOD-COLLAR","B",0,100,0,"Starter collar","Collar inicial",
    [("ROS",(0,0,0)),("TOP",(0,0,100))],
    cylinder((0,0,-80),(0,0,100),26,16)+annulus(-5,5,60,26),
    "Collars / Collars","100 mm top offset")
for h in STANDARDS:
    ports=[("BOTTOM",(0,0,0)),("TOP",(0,0,h))]+[("ROS",(0,0,z)) for z in range(400,h,500)]
    for spigot in (0,160):
        code=f"MOD-V-{h}"+("-S" if spigot else "")
        suffix=" with schematic spigot" if spigot else ""
        ca=" amb espiga esquematica" if spigot else ""
        add(code,"V",0,h,spigot,f"Standard {h} mm{suffix}",f"Muntant {h} mm{ca}",ports,standard(h,spigot),
            "Standards / Muntants",f"{h} mm"+(" + spigot" if spigot else ""))
for width in sorted(set(SYSTEM_SPANS + METRIC_SPANS)):
    add(f"MOD-H-{width}","H",width,0,0,f"Ledger {width} mm",f"Travesser {width} mm",
        [("END",(0,0,0)),("END",(width,0,0))],beam(width),"Ledgers / Travessers",f"{width} mm")
# Retain the previously modeled nominal bay/rise combinations and add the
# documented EV100/EV104 stage braces. Geometry remains an envelope.
# Distinct special profiles with exact CONNECTION centers; not interchangeable
# with ordinary O-ledgers. Manufacturer labels and cross sections are documented.
for w in (1000,1036,2000,2072,2572):
    add(f"MOD-EV-H-{w}","H",w,0,0,f"Event transom {w} mm",f"Viga Event {w} mm",
        [("END",(0,0,0)),("END",(w,0,0))],u_profile(w,180,90),
        "Event transoms / Bigues Event",f"{w} mm connection span; schematic 180 mm depth")
for w in (1572,2072,2572,3072):
    for tag,bridge,en,ca in (("U",False,"Reinforced U-ledger","Travesser U reforcat"),
                              ("UB",True,"U-bridging ledger","Biga pont U")):
        add(f"MOD-{tag}-H-{w}","H",w,0,0,f"{en} {w} mm",f"{ca} {w} mm",
            [("END",(0,0,0)),("END",(w,0,0))],u_profile(w,100,70,bridge),
            "U ledgers / Travessers U",f"{w} mm connection span; profile schematic")
for width,rise in sorted(set((w,h) for w in SPANS for h in DIAGONAL_RISES) |
                         {(w,h) for w in (1036,2000,2072) for h in (500,1000,1500,2000)}):
    add(f"MOD-D-{width}-{rise}","D",width,rise,0,f"Diagonal {width} x {rise} mm",f"Diagonal {width} x {rise} mm",
        [("END",(0,0,0)),("END",(width,0,rise))],beam(width,rise),
            "Diagonals / Diagonals",f"{width} x {rise} mm")
for a,b in PLAN_PAIRS:
    w=round(math.hypot(a,b),6)
    add(f"MOD-P-{a}-{b}","P",w,0,0,f"Plan brace {a} x {b} mm",f"Diagonal en planta {a} x {b} mm",
        [("END",(0,0,0)),("END",(w,0,0))],beam(w),"Plan braces / Diagonals en planta",f"{a} x {b} mm",pair=(a,b))
for length in TUBE_LENGTHS:
    add(f"MOD-T-{length}","T",length,0,0,f"Tube {length} mm",f"Tub {length} mm",
        [("END",(0,0,0)),("END",(length,0,0))],
        cylinder((0,0,0),(length,0,0),24.15,16),"Tubes / Tubs",f"{length} mm")
for width in DECK_WIDTHS:
    for length in SPANS:
        add(f"MOD-DECK-{width}-{length}","R",0,0,0,f"Deck bay envelope {width} x {length} mm",f"Envolupant plataforma {width} x {length} mm",
            [],deck(length,width),"Decks / Plataformes",f"{width} x {length} mm")
for width,length in ((1000,1000),(1000,2000),(1036,1036),(1036,2072)):
    add(f"MOD-EV-DECK-{width}-{length}","R",0,0,0,
        f"Event deck bay envelope {width} x {length} mm",f"Plataforma Event {width} x {length} mm",
        [],event_deck(length,width),"Event decks / Plataformes Event",f"{width} x {length} mm bay; depth schematic")
for length in SPANS:
    add(f"MOD-TOE-{length}","R",0,0,0,f"Toe board bay envelope {length} mm",f"Envolupant socol {length} mm",
        [],box((0,-18,0),(length,18,150)),"Toe boards / Socols",f"{length} mm")
for length in (200,400,600):
    mesh=box((-75,-75,0),(75,75,8))+cylinder((0,0,8),(0,0,length),19,16)
    mesh+=cylinder((0,0,65),(0,0,100),45,12)
    mesh+=box((-85,-10,78),(85,10,89))
    add(f"MOD-JACK-{length}","R",0,0,0,f"Base jack envelope {length} mm",f"Gat de base esquematic {length} mm",
        [],mesh,"Base jacks / Gats",f"{length} mm envelope")

# Reference accessories only: no inferred connection nodes or mechanical fit.
add("MOD-JACK-SWIVEL-600","R",0,0,0,"Swivelling base jack nominal 600 mm","Gat articulat nominal 600 mm",
    [],box((-75,-75,0),(75,75,8))+cylinder((-37,0,40),(37,0,40),26)+
    cylinder((0,0,40),(0,0,600),19)+cylinder((0,0,100),(0,0,135),45),
    "Base jacks / Gats","600 mm nominal class; fixed illustrative position")
add("MOD-COUPLER-DOUBLE-48","R",0,0,0,"Double coupler 48.3 mm schematic","Abracadora fixa doble 48.3 mm esquematica",
    [],cylinder((-30,0,0),(30,0,0),34)+cylinder((0,-30,65),(0,30,65),34)+
    box((-20,-20,17),(20,20,48)),"Couplers / Abracadores","48.3 mm tube interface; symbolic envelope only")

def fmt(x):
    return ("%.6f"%x).rstrip("0").rstrip(".") or "0"
def ly_point(code,p): return f"({code} {' '.join(fmt(v) for v in p)})"
def ly_face(face):
    face=list(face)+[face[-1]]*(4-len(face))
    return '((0 . "3DFACE") (8 . "0") '+' '.join(ly_point(10+i,p) for i,p in enumerate(face))+' (70 . 0))'
expected={p["name"] for p in parts}
for old in BLOCS.glob("LY_MOD_*.lyb"):
    if old.stem not in expected: old.unlink()
for part in parts:
    faces=part["mesh"]
    (BLOCS/(part["name"]+".lyb")).write_text(f'("{part["name"]}" {len(faces)})\n'+'\n'.join(map(ly_face,faces))+'\n',encoding="ascii")

def specification(part):
    a=part
    ports=" ".join(f'("{kind}" ({" ".join(map(fmt,p))}))' for kind,p in a["ports"])
    pair = f' ({a["pair"][0]} {a["pair"][1]})' if a["pair"] else ""
    return f' ("{a["code"]}" "{a["name"]}" "{a["kind"]}" {a["span"]} {a["rise"]} {a["spigot"]} "{a["description"]}" ({ports}) "NOMINAL"{pair})'

lisp=ROOT/"LayherSnap.lsp"
source=lisp.read_text()
begin="; BEGIN GENERATED NOMINAL PARTS"
end="; END GENERATED NOMINAL PARTS"
text=begin+"\n"+"\n".join(map(specification,parts))+"\n"+end
if begin in source:
    source=source[:source.index(begin)]+text+source[source.index(end)+len(end):]
else:
    marker="))\n; All geometric input"
    source=source.replace(marker,text+"\n"+marker,1)
legacy=[]
for w in LEGACY_SPANS:
    legacy.append((f"MOD-H-{w}","H",w,0,[("END",(0,0,0)),("END",(w,0,0))]))
    for h in DIAGONAL_RISES:
        legacy.append((f"MOD-D-{w}-{h}","D",w,h,[("END",(0,0,0)),("END",(w,0,h))]))
    for width in DECK_WIDTHS: legacy.append((f"MOD-DECK-{width}-{w}","R",0,0,[]))
    legacy.append((f"MOD-TOE-{w}","R",0,0,[]))
legacy_lines=[]
for code,k,w,h,ports in legacy:
    nodes=" ".join(f'(\"{kind}\" ({" ".join(map(fmt,p))}))' for kind,p in ports)
    legacy_lines.append(f' ("{code}" "LY_{code.replace("-","_")}" "{k}" {w} {h} 0 "Legacy rounded v0.3.1 / Antiga cota arrodonida" ({nodes}) "LEGACY")')
lo="; BEGIN LEGACY SPECS"; hi="; END LEGACY SPECS"
legacy_text=lo+"\n(setq ly:legacy-specs '(\n"+"\n".join(legacy_lines)+"\n))\n"+hi
if lo in source: source=source[:source.index(lo)]+legacy_text+source[source.index(hi)+len(hi):]
else: source=source.replace('; All geometric input',legacy_text+'\n; All geometric input',1)
lisp.write_text(source)
with (CAD/"catalog.csv").open("w",encoding="utf-8",newline="") as stream:
    writer=csv.writer(stream, lineterminator='\n')
    writer.writerow(["Code","Block","Family / Familia","Nominal dimensions / Mides nominals","Description / Descripcio","Status / Estat"])
    for p in parts:
        writer.writerow([p["code"],p["name"],p["group"],p["dimensions"],p["description"],"NOMINAL"])

# Minimal R12 ASCII DXF: reusable named definitions on layer 0 with INSERT instances.
# R12 has no INSUNITS; set millimetres on import or SAVEAS to contemporary DWG.
class DXF:
    def __init__(self,file):
        self.f=file.open("w",encoding="ascii",newline="\n")
    def p(self,g,v):
        self.f.write(f"{g}\n{fmt(v) if isinstance(v,float) else v}\n")
    def pt(self,g,p):
        for i,v in enumerate(p): self.p(g+10*i,v)
    def start(self,s): self.p(0,"SECTION"); self.p(2,s)
    def end(self): self.p(0,"ENDSEC")
    def ent(self,typ,layer="0"): self.p(0,typ); self.p(8,layer)
    def begin(self,bb):
        self.start("HEADER"); self.p(9,"$ACADVER"); self.p(1,"AC1009")
        self.p(9,"$TILEMODE"); self.p(70,1)
        self.p(9,"$LUNITS"); self.p(70,2)
        self.p(9,"$EXTMIN"); self.pt(10,bb[0]); self.p(9,"$EXTMAX"); self.pt(10,bb[1]); self.end()
        self.start("TABLES")
        self.p(0,"TABLE"); self.p(2,"LTYPE"); self.p(70,1)
        self.p(0,"LTYPE"); self.p(2,"CONTINUOUS"); self.p(70,0); self.p(3,"Solid line"); self.p(72,65); self.p(73,0); self.p(40,0.0); self.p(0,"ENDTAB")
        self.p(0,"TABLE"); self.p(2,"LAYER"); self.p(70,4)
        for label,col in [("0",7),("PARTS",8),("LABELS",7),("GUIDES",3)]:
            self.p(0,"LAYER"); self.p(2,label); self.p(70,0); self.p(62,col); self.p(6,"CONTINUOUS")
        self.p(0,"ENDTAB"); self.end()
    def block(self,p):
        self.ent("BLOCK"); self.p(2,p["name"]); self.p(70,0); self.pt(10,(0,0,0)); self.p(3,p["name"]); self.p(1,"")
        for face in p["mesh"]:
            self.ent("3DFACE")
            for i,pt in enumerate(list(face)+[face[-1]]*(4-len(face))): self.pt(10+i,pt)
            self.p(70,0)
        self.ent("ENDBLK")
    def insert(self,name,p,angle=0):
        self.ent("INSERT","PARTS"); self.p(2,name); self.pt(10,p); self.p(41,1.0); self.p(42,1.0); self.p(43,1.0); self.p(50,angle)
    def label(self,p,text,height=180):
        self.ent("TEXT","LABELS"); self.pt(10,p); self.p(40,height); self.p(1,text)
    def done(self): self.end(); self.p(0,"EOF"); self.f.close()

# Grouped catalog: each model has its own insert and editable block definition.
catalog=DXF(CAD/"LayherSnap-Nominal-Catalog.dxf")
catalog.begin(((-900,-75000,-100),(39500,2000,4500)))
catalog.start("BLOCKS")
for p in parts: catalog.block(p)
catalog.end();catalog.start("ENTITIES")
catalog.label((0,1550,0),"LAYHERSNAP | NOMINAL CAD BLOCKS (mm)",400)
catalog.label((0,850,0),"SCHEMATIC MODELS / MODELS ESQUEMATICS",230)
groups={}
for p in parts: groups.setdefault(p["group"],[]).append(p)
y=-1500
for group,rows in groups.items():
    catalog.label((0,y+500,0),group.upper(),250)
    for i,p in enumerate(rows):
        col=i%6; row=i//6
        x=col*6500; yy=y-row*2000
        # Horizontal spans are aligned with X; verticals extend towards +Z.
        catalog.insert(p["name"],(x,yy,0))
        catalog.label((x,yy-750,0),p["code"],180)
    y-=((len(rows)+5)//6)*2000+2200
catalog.done()

# One unassembled layout example (not a scaffold design for construction).
sample=DXF(CAD/"LayherSnap-Connection-Demo.dxf")
used={p["code"]:p for p in parts if p["code"] in {"MOD-V-2000","MOD-H-2572","MOD-H-1088","MOD-D-2572-1500","MOD-DECK-320-2572"}}
sample.begin(((-800,-1200,0),(3400,2000,2200)))
sample.start("BLOCKS")
for p in used.values(): sample.block(p)
sample.end();sample.start("ENTITIES")
for x in (0,2572):
    for y0 in (0,1088): sample.insert("LY_MOD_V_2000",(x,y0,0))
for z in (400,1900):
    for y0 in (0,1088): sample.insert("LY_MOD_H_2572",(0,y0,z))
    for x in (0,2572): sample.insert("LY_MOD_H_1088",(x,0,z),90)
sample.insert("LY_MOD_D_2572_1500",(0,0,400))
for y0 in (225,545,865): sample.insert("LY_MOD_DECK_320_2572",(0,y0,1950))
sample.label((0,-700,0),"CAD GEOMETRY DEMO / EXEMPLE GEOMETRIC",130)
sample.label((0,-950,0),"NOT AN ASSEMBLY DESIGN / NO ES UN PROJECTE DE MUNTATGE",85)
sample.done()
print(f"Generated {len(parts)} nominal blocks: {dict(Counter(p['group'] for p in parts))}")
