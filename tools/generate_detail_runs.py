"""Generate native-cylinder replacement runs from the original parametric meshes.

The original mesh files remain the reference and the reversible Mesh option.
Only cylindrical walls are replaced; the original planar caps and all boxes
are kept. Nothing from a user's drawing is read.
"""
from pathlib import Path
import math
import csv
import ast

ROOT=Path(__file__).resolve().parents[1]
src=ast.parse((ROOT/'tools/generate_nominal.py').read_text())
# Load just geometry routines and the catalogue declarations, not file exports.
body=[]
for node in src.body:
    if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ('expected','ROOT','BLOCS','CAD') for t in node.targets):
        if any(isinstance(t,ast.Name) and t.id=='expected' for t in node.targets): break
        continue
    if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Attribute) and node.value.func.attr=='mkdir':continue
    body.append(node)
# Wrap primitive generators immediately after definitions before catalogue construction.
ns={'__file__':str(ROOT/'tools/generate_nominal.py')}
split=next(i for i,n in enumerate(body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='parts' for t in n.targets))
exec(compile(ast.Module(body=body[:split],type_ignores=[]),'geometry','exec'),ns)
tags={}
orig_cyl=ns['cylinder'];orig_ann=ns['annulus']
def cylinder(a,b,r,n=12,cap=True):
    faces=orig_cyl(a,b,r,n,cap)
    tags[id(faces[0])]=(len(faces),3 if cap else 1,1,a,b,r,0)
    return faces
def annulus(z0,z1,outer,inner,n=16):
    faces=orig_ann(z0,z1,outer,inner,n)
    tags[id(faces[0])]=(len(faces),4,2,(0,0,z0),(0,0,z1),outer,inner)
    return faces
ns.update(cylinder=cylinder,annulus=annulus)
exec(compile(ast.Module(body=body[split:],type_ignores=[]),'catalog','exec'),ns)
def fmt(v):return format(v,'.9f').rstrip('0').rstrip('.') or '0'
def pt(p):return '('+' '.join(map(fmt,p))+')'
lines=['; BEGIN GENERATED DETAIL RUNS','(setq ly:detail-runs \'(']
old_total=new_total=0
for part in ns['parts']:
    runs=[]
    mesh=part['mesh'];old_total+=len(mesh);new_total+=len(mesh)
    for i,face in enumerate(mesh):
        if id(face) not in tags:continue
        count,stride,skip,a,b,r,inner=tags[id(face)]
        assert i+count<=len(mesh),part['name']
        runs.append('('+ ' '.join(map(str,(i,count,stride,skip)))+' '+pt(a)+' '+pt(b)+' '+fmt(r)+' '+fmt(inner)+')')
        new_total+=skip-count//stride*skip
    if runs:lines.append(' ("'+part['name']+'" '+' '.join(runs)+')')
lines+=['))','; END GENERATED DETAIL RUNS']
content='\n'.join(lines)
p=ROOT/'LayherSnap.lsp';text=p.read_text()
a='; BEGIN GENERATED DETAIL RUNS';b='; END GENERATED DETAIL RUNS'
if a in text:text=text[:text.index(a)]+content+text[text.index(b)+len(b):]
else:text=text.replace('; BEGIN LYDETAIL',content+'\n; BEGIN LYDETAIL',1)
p.write_text(text)
print(f'Nominal detail entities: {old_total:,} mesh -> {new_total:,} analytic walls + original caps/boxes')
