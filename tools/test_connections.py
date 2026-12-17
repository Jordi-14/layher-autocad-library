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
         'ly:near', 'ly:pick', 'ly:code', 'ly:spec', 'ly:compatible', 'ly:nodes', 'ly:layers-present', 'ly:layer-command-idle', 'ly:layer-visibility', 'ly:layers', 'ly:context-ok', 'ly:ready'}
env = [GLOBAL]
for f in forms:
    if f[0] == 'defun' and f[1] in names:
        seq([f], env)
    elif f[0] == 'setq' and f[1] in ('ly:specs','ly:legacy-specs','ly:tol','ly:layer-specs'):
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
# Only explicit initialization can change the layer table; one complete native
# command with all required tokens, no updates to existing layer records.
existing={'LY_COLLARS': 8}; invocations=[]; flags={'TILEMODE':1,'INSUNITS':4,'CLAYER':'0','CMDACTIVE':0}
BUILTIN['getvar']=lambda name:flags[name]
BUILTIN['logand']=lambda a,b:a&b
BUILTIN['tblsearch']=lambda table,name: [(2,name),(62,existing[name])] if name in existing else None
BUILTIN['vl-catch-all-error-p']=lambda result: False
BUILTIN['vl-catch-all-apply']=lambda fn,args:call(fn,args,env)
def native_layer(*args):
    invocations.append(args)
    assert args[0]=='_.-LAYER' and args[-1]==''
    i=1
    while i<len(args)-1:
        opt=args[i]; name=args[i+1]
        if opt=='_New':
            assert name not in existing
            existing[name]=7;i+=2
        elif opt=='_Color':
            existing[args[i+2]]=int(name);i+=3
        elif opt in ('_On','_Off'):
            existing[name]=abs(existing[name])*(1 if opt=='_On' else -1);i+=2
        else: raise AssertionError(opt)
    return None
BUILTIN['command-s']=native_layer
BUILTIN['entmake']=lambda *args: (_ for _ in ()).throw(AssertionError('Direct layer table entmake'))
BUILTIN['entmod']=lambda *args: (_ for _ in ()).throw(AssertionError('Direct layer table entmod'))
check(not truth(run('ly:ready')) and len(invocations)==0,'missing layers: interactive preflight refuses without modifying data')
flags['CMDACTIVE']=1
check(not truth(run('ly:layers')) and len(invocations)==0,'active native command blocks initialization')
flags['CMDACTIVE']=0
check(run('ly:layers') and len(invocations)==1 and len(existing)==8 and existing['LY_COLLARS']==8,'batch native setup: all missing layers created once, existing layer preserved')
check(run('ly:layers') and len(invocations)==1,'repeat layer preparation is idempotent')
check(run('ly:ready') and len(invocations)==1,'ready interactive command has read-only layer preflight')
run('ly:layer-visibility','LY_NODES',None)
check(existing['LY_NODES']==-3 and len(invocations)==2,'nodes off through completed native layer command')
run('ly:layer-visibility','LY_NODES',None)
check(len(invocations)==2,'repeating hidden state does not touch layer')
flags['CMDACTIVE']=1
run('ly:layer-visibility','LY_NODES',True)
check(existing['LY_NODES']==-3 and len(invocations)==2,'active command blocks layer visibility changes')
flags['CMDACTIVE']=0
run('ly:layer-visibility','LY_NODES',True)
check(existing['LY_NODES']==3 and len(invocations)==3,'nodes on through completed native layer command')
print('All connection regression checks passed (no AutoCAD UI or database emulation).')
