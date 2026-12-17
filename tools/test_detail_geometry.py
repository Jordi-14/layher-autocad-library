"""Static execution of pure detail geometry functions. Not an AutoCAD database test."""
from pathlib import Path
import math
from dataclasses import dataclass
root=Path(__file__).resolve().parents[1]
# Use the existing independent evaluator, adding a true dotted pair and repeat.
kernel=(root/'tools/test_lyline_kernel.py').read_text().split('root=Path(__file__)')[0]
kernel=kernel.replace("    if f=='while':", "    if f=='repeat':\n        r=None\n        for _ in range(ev(a[0],env)):r=seq(a[1:],env)\n        return r\n    if f=='while':")
ns={}
exec(kernel,ns)
@dataclass
class Pair:
    car:object
    cdr:object
def normalize(x):
    if isinstance(x,list):
        if len(x)==3 and x[1]=='.':return Pair(normalize(x[0]),normalize(x[2]))
        return [normalize(v) for v in x]
    return x
def car(x):return x.car if isinstance(x,Pair) else ns['first'](x)
def cdr(x):return x.cdr if isinstance(x,Pair) else ns['tail'](x)
def cons(a,b):return [a]+(b or []) if isinstance(b,list) or b is None else Pair(a,b)
def assoc(x,seq):return next((r for r in seq or [] if ns['equal'](x,car(r))),None)
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def unit(a):return [x/math.sqrt(sum(y*y for y in a)) for x in a]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def trans(a,src,n):
    assert src==0
    ax=unit(cross([0,1,0] if abs(n[0])<1/64 and abs(n[1])<1/64 else [0,0,1],n))
    ay=cross(n,ax)
    return [dot(a,x) for x in (ax,ay,n)]
ns['BUILTIN'].update(car=car,cdr=cdr,cons=cons,assoc=assoc,
                     append=lambda *a:sum((x or [] for x in a),[]),
                     min=min,max=max,rem=lambda a,b:a%b,trans=trans)
ns["BUILTIN"]["1+"]=lambda x:x+1
env=[ns['GLOBAL']]
parse=lambda s:normalize(ns['parse'](s))
s=(root/'LayherSnap.lsp').read_text()
forms=parse(s[s.index('(setq ly:specs'):s.index('; BEGIN LEGACY SPECS')])
ns['seq'](forms,env)
ns['seq'](parse(s[s.index('; BEGIN GENERATED DETAIL RUNS'):s.index('; END LYDETAIL')]),env)
ns['seq'](parse('(defun ly:val (k d default / a) (if (setq a (assoc k d)) (cdr a) default))'),env)
def call(fn,*args):return ns['call'](fn,list(args),env)
def val(k,rec):return cdr(assoc(k,rec))
mesh_count=detail_count=light_count=0
for spec in env[0]['ly:specs']:
    name=spec[1];kind=spec[2]
    full=parse((root/'Blocs'/(name+'.lyb')).read_text())[1:]
    light=call('ly:detail-light',spec,full)
    detail=call('ly:detail-optimized',spec,full)
    assert light and detail and None not in light and None not in detail,name
    assert len(detail)<=len(full),name
    if kind=='V':assert len(light)==1+sum(p[0]=='ROS' for p in spec[7]),name
    if kind in ('H','D','P','T'):
        assert len(light)==1 and val(0,light[0])=='CIRCLE',name
        assert math.isclose(val(39,light[0]),math.dist(spec[7][0][1],spec[7][1][1]),abs_tol=1e-8),name
    for rec in light+detail:
        assert val(0,rec) in ('CIRCLE','3DFACE','LINE'),name
        if val(0,rec)=='CIRCLE':
            assert val(39,rec)>0 and val(40,rec)>0 and math.isclose(math.sqrt(sum(v*v for v in val(210,rec))),1,abs_tol=1e-8),name
    # Nodes are local POINTs in the block, not generated model-space points.
    markers=call('ly:linked-node-records',spec)
    assert len(markers or [])==len(spec[7]),name
    for port,marker in zip(spec[7],markers or []):
        assert val(0,marker)=='POINT' and val(10,marker)==port[1],name
        assert val(8,marker)==('LY_GUIES_EXT' if port[0]=='GUIDE' else 'LY_NODES')
    if markers:
        assert call('ly:detail-equal',markers,markers),name
        assert not call('ly:detail-equal',markers,markers[:-1]),name
    # every original planar cap/box not removed by the declared runs is unchanged
    runs=(assoc(name,env[0]['ly:detail-runs']) or [name])[1:]
    removed={i+j for i,c,stride,skip,*_ in runs for j in range(c) if j%stride<skip}
    assert [r for r in detail if val(0,r)!='CIRCLE']==[r for i,r in enumerate(full) if i not in removed],name
    mesh_count+=len(full);detail_count+=len(detail);light_count+=len(light)
print(f'PASS {len(env[0]["ly:specs"])} parts: {mesh_count} mesh / {detail_count} detailed / {light_count} light entities; tube axes, rosette count, planar faces validated.')

# Exercise block snapshot & actual write-call sequence in a small fake database,
# without claiming to emulate AutoCAD's display, snapping or native ERASE.
spec=next(s for s in env[0]['ly:specs'] if s[0]=='MOD-V-2000')
name=spec[1]
full=parse((root/'Blocs'/(name+'.lyb')).read_text())[1:]
geometry=call('ly:detail-light',spec,full)
markers=call('ly:linked-node-records',spec)
writes=[]
def write(rec=None):
    if rec is None:return None
    writes.append(rec)
    return True
ns['BUILTIN']['entmake']=write
assert call('ly:detail-write',name,geometry+markers)
assert val(0,writes[0])=='BLOCK' and val(0,writes[-1])=='ENDBLK'
assert writes[1:-1]==geometry+markers
def set_database(records):
    ents=records+[[Pair(0,'ENDBLK')]]
    ns['BUILTIN'].update(tblsearch=lambda table,n: [Pair(-2,1),Pair(70,0),[10,0.,0.,0.]],
                         entget=lambda e:ents[e-1],entnext=lambda e:e+1,
                         logand=lambda a,b:a&b, **{'/=':lambda a,b:a!=b},
                         **{'ly:spec':lambda n:spec})
set_database(geometry)
assert call('ly:detail-snapshot',name)==[geometry,None]
set_database(geometry+markers)
assert call('ly:detail-snapshot',name)==[geometry,markers]
assert call('ly:detail-existing',name)==geometry
wrong=[Pair(0,'POINT'),Pair(8,'LY_NODES'),[10,0,0,9999]]
set_database(geometry+[wrong]+markers[1:])
assert not call('ly:detail-snapshot',name)
set_database(geometry+[[Pair(0,'POINT'),Pair(8,'NOT_OURS'),[10,0,0,0]]])
assert not call('ly:detail-snapshot',name)
print('PASS linked POINT definitions for every catalog part; BLOCK/POINT/ENDBLK write sequence; canonical snapshot and unknown marker rejection.')
