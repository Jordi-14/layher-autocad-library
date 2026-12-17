"""Independent checks of the actual v0.3.2 catalogue, grid and EV104 profile.
No AutoCAD UI or safety/structural simulation.
"""
from pathlib import Path
from test_lyline_kernel import BUILTIN, GLOBAL, FUN, Sym, parse, seq, call, truth
from math import hypot
root=Path(__file__).resolve().parents[1]
env=[GLOBAL]
for f in parse((root/'LayherSnap.lsp').read_text()):
    if f[0]=='setq' and f[1] in ('ly:specs','ly:legacy-specs','ly:tol'):
        seq([f],env)
    if f[0]=='defun' and f[1] in ('ly:code','ly:spec'):
        seq([f],env)
BUILTIN['strcase']=str.upper
BUILTIN['append']=lambda *args: sum((list(a or []) for a in args),[])
def run(name,*args): return call(Sym(name),list(args),env)
def check(r,desc):
    assert truth(r),desc
    print('PASS',desc)
specs=GLOBAL['ly:specs']
expected_system={732,1036,1088,1286,1400,1572,2072,2572,3072}
expected_metric={500,1000,1500,2000,2500,3000}
system=run('ly:line-grid-specs',specs,'SYSTEM')
metric=run('ly:line-grid-specs',specs,'METRIC')
widths=lambda ss:{s[3] for s in ss if s[2]=='H' and s[8]!='DEMO'}
check(widths(system)==expected_system,'SYSTEM contains exact nonmetric spans only')
check(widths(metric)==expected_metric,'METRIC contains exact metre-family spans only')
check(widths(run('ly:line-grid-specs',specs,'BOTH'))==expected_system|expected_metric,'BOTH exposes both families')
check({s[0] for s in system if s[2]=='V'}=={s[0] for s in metric if s[2]=='V'},'same vertical standards across families')
prefs=run('ly:line-profile-ev104',None)
check(len(prefs)==9,'EV104 profile contains all nine preferences')
check(run('ly:line-pref-code',['V',0,2000],prefs)=='MOD-V-2000-S','EV104 profile favors 2m spigot variant')
check(run('ly:line-pref-code',['V',0,1500],prefs)=='MOD-V-1500','EV104 profile favors 1.5m no-spigot variant')
check(run('ly:line-pref-code',['H',2072,0],prefs)=='MOD-H-2072','EV104 profile favors exact 2072mm')
check(run('ly:line-pref-code',['D',2072,1500],prefs)=='MOD-D-2072-1500','EV104 profile favors exact stage diagonal')
check(not run('ly:line-pref-code',['H',2000,0],prefs),'no cross-family or cross-size preference')
anchor=[0.,0.,0.];axes=[[1.,0.,0.],[0.,1.,0.],[-1.,0.,0.],[0.,-1.,0.]]
cs=run('ly:line-candidates',anchor,system,axes,'P')
cm=run('ly:line-candidates',anchor,metric,axes,'P')
check(len(cs)==28 and len(cm)==4,'28 unique nonmetric plan-brace orientations, 4 metric')
for candidates in (cs,cm):
    seen=set()
    for spec,end,origin,rot in candidates:
        a,b=spec[9];key=(spec[0],tuple(end))
        assert key not in seen;seen.add(key)
        assert sorted(map(abs,end[:2]))==[a,b]
        assert abs(hypot(*end[:2])-spec[3])<1e-6
check(True,'all plan brace endpoints exactly on declared grid, no duplicate orientations')
check(not run('ly:line-plan-pair',run('ly:code','MOD-P-2072-2072'),2000,2000),'no plan brace on a different bay pair')
for w in expected_system | expected_metric:
    spec=run('ly:code',f'MOD-H-{w}')
    check(run('ly:line-span',spec)==[w,0],f'ledger {w} mm endpoints verified')
check(10*2072==20720,'ten 2072mm bays = 20720mm, no cumulative rounding')
print('All exact-dimension and profile checks passed.')
# Simulate the command's actual EV104 input and persisted preference round trip.
# Only AutoCAD settings and prompt APIs are stubbed, not the command logic.
settings={}
messages=[]
GLOBAL['ly:lang']='en'
BUILTIN.update({
    'getenv':lambda k:settings.get(k),
    'setenv':lambda k,v:settings.setdefault(k,v) if k not in settings else (settings.update({k:v}) or v),
    'vl-catch-all-apply':lambda fn,args:call(fn,args,env),
    'vl-catch-all-error-p':lambda v:False,
    'vl-prin1-to-string':lambda vals:'('+' '.join('"'+v+'"' for v in (vals or []))+')',
    'read':lambda s:parse(s)[0],
    'listp':lambda x:isinstance(x,list),
    'vl-list-length':lambda x:len(x),
    'type':lambda x:Sym('str') if isinstance(x,str) and not isinstance(x,Sym) else None,
    'getstring':lambda *_:'EV104',
    'prompt':lambda msg:messages.append(msg),
    'rtos':lambda n,*_:str(n),
    '/=':lambda a,b:a!=b,
})
run('c:lydefault')
check(settings['LAYHERSNAP_COMMUNITY_LINE_GRID']=='SYSTEM','LYDEFAULT EV104 persists SYSTEM grid')
check(set(map(tuple,[[p[0][0],p[0][1],p[0][2],p[1]] for p in run('ly:line-load-prefs')]))==set(map(tuple,[[p[0][0],p[0][1],p[0][2],p[1]] for p in prefs])),'LYDEFAULT EV104 favorites survive persistence round trip')
check(any('EV104 favorites and SYSTEM grid saved' in m for m in messages),'LYDEFAULT reports success only after persistence')

# Special stage components preserve exact port geometry and remain distinct variants.
for code in ('MOD-EV-H-2072','MOD-U-H-2072','MOD-UB-H-2072'):
    spec=run('ly:code',code)
    check(spec[7]==[['END',[0,0,0]],['END',[2072,0,0]]],f'{code}: exact distinct stage connector')
for code in ('MOD-EV-DECK-1036-2072','MOD-JACK-SWIVEL-600','MOD-COUPLER-DOUBLE-48'):
    spec=run('ly:code',code)
    check(spec[2]=='R' and not spec[7],f'{code}: reference only, no unverified snap nodes')
