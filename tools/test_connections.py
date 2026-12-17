"""Regression checks for ordinary AutoCAD 2026 Mac INSERTs and snap ports.

Uses the independent pure-Lisp evaluator; does not emulate AutoCAD's UI or
entity database. The coordinate transform stub is intentionally WCS-only.
"""
from pathlib import Path
import math
from test_lyline_kernel import BUILTIN, GLOBAL, FUN, Sym, parse, seq, call, truth

root = Path(__file__).resolve().parents[1]
forms = parse((root / 'LayherSnap.lsp').read_text())
names = {'ly:val', 'ly:unit', 'ly:positive', 'ly:world', 'ly:ports', 'ly:ros',
         'ly:near', 'ly:pick', 'ly:code', 'ly:spec', 'ly:compatible', 'ly:nodes', 'ly:layer', 'ly:layers', 'ly:ready'}
env = [GLOBAL]
for f in forms:
    if f[0] == 'defun' and f[1] in names:
        seq([f], env)
    elif f[0] == 'setq' and f[1] in ('ly:specs','ly:legacy-specs','ly:tol'):
        seq([f], env)
# The small evaluator represents ordinary lists as Python lists. Tuple pairs
# here model DXF dotted pairs, whose cdr is a scalar rather than a list.
old_cdr = BUILTIN['cdr']
BUILTIN['cdr'] = lambda x: x[1] if isinstance(x, tuple) else old_cdr(x)
BUILTIN['strcase'] = str.upper
BUILTIN['append'] = lambda *seq: sum((list(s or []) for s in seq), [])
BUILTIN['/='] = lambda a, b: a != b
BUILTIN['trans'] = lambda point, *args: point
BUILTIN['prompt'] = lambda text: None
BUILTIN['ly:msg'] = lambda en, ca: en

def run(name, *args):
    return call(Sym(name), list(args), env)

def check(value, label):
    assert truth(value), label
    print('PASS', label)

for r in (0, 1):
    for c in (0, 1):
        check(run('ly:unit', [(41, 1.), (42, 1.), (43, 1.), (70, r), (71, c)]), f'ordinary INSERT: 70={r}, 71={c}')
check(run('ly:unit', []), 'missing count/scale fields use unit defaults')
for d in ([(70, 2)], [(71, 3)], [(70, -1)], [(41, 2.)], [(42, 0.)], [(43, .5)]):
    check(not truth(run('ly:unit', d)), f'reject invalid scale/array: {d}')
check(run('ly:unit', [(41, -1.)]), 'unit mirror remains supported')
check(not truth(run('ly:positive', [(41, -1.)])), 'mirror still reported')

corners = [(0, 0), (2072, 0), (2072, 2072), (0, 2072)]
placements = []
for x,y in corners:
    placements += [('MOD-COLLAR', [x,y,0], 0), ('MOD-V-2000', [x,y,100], 0)]
for z in (0, 2000):
    for (x,y),(xx,yy) in zip(corners,corners[1:]+corners[:1]):
        placements.append(('MOD-H-2072', [x,y,z], math.atan2(yy-y,xx-x)))
items=[]
for i,(code,pos,ang) in enumerate(placements):
    spec=run('ly:code', code)
    assert spec, code
    # Data captured from the Mac INSERT representation: regular block, 0/0.
    data=[(10,pos),(41,1.),(42,1.),(43,1.),(50,ang),(70,0),(71,0)]
    assert run('ly:unit', data)
    items.append([str(i),data,spec,run('ly:ports', str(i),data,spec)])
nodes=run('ly:nodes', items); ros=run('ly:ros', nodes)
check(len(items)==16, 'precise cube: 16 unscaled INSERTs')
check(len({tuple(round(v,5) for v in node[0]) for node in nodes})==28, '28 unique snap coordinates')
ends=[n for n in nodes if n[1]=='END']; bottoms=[n for n in nodes if n[1]=='BOTTOM']
check(len(ends)==16 and all(run('ly:near', q, ros, 'ROS', e) for q,_,e in ends),'all 16 ledger endpoints find a matching ROS')
check(len(bottoms)==4 and all(run('ly:near', q, nodes, 'TOP', e) for q,_,e in bottoms),'all 4 standards find a matching TOP')

check(run('ly:spec','LY_MOD_H_2070')[8]=='LEGACY','legacy drawing geometry is recognized without redefining')
check(not run('ly:code','MOD-H-2070'),'legacy code unavailable for new insertions')
check(not run('ly:compatible',['H'],2070,0),'rounded 2070 mm is not accepted as a 2072 mm connection')
check([s[0] for s in run('ly:compatible',['H'],2072,0)]==['MOD-H-2072','MOD-EV-H-2072','MOD-U-H-2072','MOD-UB-H-2072'],'exact 2072 mm O, EV and U variants, ordinary ledger first')
check([s[0] for s in run('ly:compatible',['H'],2000,0)]==['MOD-H-2000','MOD-EV-H-2000'],'exact 2000 mm metric variants, ordinary ledger first')
check(not run('ly:near',[2070,0,0],ros,'ROS',None),'2 mm gap fails strict geometry check')
# A missing or wrong-kind marker must return before getpoint can be invoked.
def unexpected_prompt(*args):
    raise AssertionError('getpoint called without compatible markers')
BUILTIN['getpoint']=unexpected_prompt
check(not truth(run('ly:pick','test',[], 'TOP')), 'empty model does not start a picker')
check(not truth(run('ly:pick','test',ros,'TOP')), 'wrong marker type does not start a picker')
BUILTIN['getpoint']=lambda *args:[0,0,100]
check(run('ly:pick','test',nodes,'TOP')==[0,0,100],'valid TOP picker returns exact connection')
BUILTIN['getpoint']=lambda *args:[0,0,105]
check(not truth(run('ly:pick','test',nodes,'TOP')),'out-of-tolerance point is rejected')
# Confirm no attempt to modify a pre-existing layer, and a failed creation
# returns before an insertion command can request points.
old_cons=BUILTIN['cons']
BUILTIN['cons']=lambda a,b: old_cons(a,b) if b is None or isinstance(b,list) else (a,b)
created=[]; existing={'LY_COLLARS'}
BUILTIN['tblsearch']=lambda table,name: [(2,name)] if name in existing else None

def make_layer(data):
    name=next(row[1] for row in data if isinstance(row,tuple) and row[0]==2)
    subclasses=[row[-1] for row in data if isinstance(row,(tuple,list)) and row[0]==100]
    assert subclasses == ["AcDbSymbolTableRecord", "AcDbLayerTableRecord"], "Missing layer DXF subclass markers"
    created.append(name); existing.add(name); return data
BUILTIN['entmake']=make_layer
check(run('ly:layers') and len(created)==7 and 'LY_COLLARS' not in created, 'existing layer preserved; only missing layers created')
check(run('ly:layers') and len(created)==7, 'repeat layer preparation is idempotent')
existing.clear(); BUILTIN['entmake']=lambda data:None
BUILTIN['getvar']=lambda name: {'TILEMODE':1,'INSUNITS':4}[name]
check(not truth(run('ly:ready')), 'failed layer creation aborts command preparation')
print('All connection regression checks passed (no AutoCAD UI or database emulation).')
