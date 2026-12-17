"""Small independent Lisp evaluator for exercising the pure LYLINE geometry tests.
It does NOT emulate AutoCAD, graphics, entmake, or input devices.
"""
from pathlib import Path
import math,re,json,operator,functools
class Sym(str): pass
TOK=re.compile(r';[^\n]*|"(?:(?:\\.)|[^"\\])*"|[()]|\'|[^\s();\']+')
def parse(text):
    tokens=[t for t in TOK.findall(text) if not t.startswith(';')]
    i=0
    def read():
        nonlocal i
        t=tokens[i]; i+=1
        if t=='(':
            out=[]
            while tokens[i]!=')':out.append(read())
            i+=1
            return out
        if t=="'": return [Sym('quote'),read()]
        if t[0]=='"':return json.loads(t)
        try:return int(t)
        except ValueError:
            try:return float(t)
            except ValueError:return Sym(t.lower())
    forms=[]
    while i<len(tokens):forms.append(read())
    return forms
def truth(x):return x is not None and x is not False and x!=[]
def equal(a,b,fuzz=0):
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):return abs(a-b)<=fuzz
    if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(equal(x,y,fuzz) for x,y in zip(a,b))
    return a==b
def tail(x):return (x[1:] or None) if x else None
def first(x):return x[0] if x else None
def member(x,seq):
    for i,y in enumerate(seq or []):
        if equal(x,y):return seq[i:]
    return None
def assoc(x,seq):return next((r for r in seq or [] if equal(x,r[0])),None)
def nth(i,seq):return seq[i] if seq and i<len(seq) else None
def dist(a,b):return math.dist(a,b)
def compare(fn):return lambda *a: all(fn(x,y) for x,y in zip(a,a[1:]))
def sub(x,*a):return x-sum(a) if a else -x
def div(x,*a):return functools.reduce(operator.truediv,a,x)
FUN={}
GLOBAL={'t':True,'nil':None,'pi':math.pi,'ly:tol':3.0}
def look(s,env):
    for frame in reversed(env):
        if s in frame:return frame[s]
    return None
def put(s,value,env):
    for frame in reversed(env):
        if s in frame:
            frame[s]=value;return value
    env[0][s]=value;return value
def seq(forms,env):
    r=None
    for f in forms:r=ev(f,env)
    return r
def call(fn,args,env):
    if isinstance(fn,list) and fn[0]==Sym('lambda'):
        argspec,body=fn[1],fn[2:]; name='lambda'
    elif fn in FUN:
        argspec,body=FUN[fn];name=fn
    elif fn in BUILTIN:return BUILTIN[fn](*args)
    else:raise RuntimeError('Unknown function '+repr(fn))
    split=argspec.index(Sym('/')) if Sym('/') in argspec else len(argspec)
    params=argspec[:split];locals_=argspec[split+1:]
    if len(args)!=len(params):raise RuntimeError(f'{name} expected {len(params)}, got {len(args)}')
    return seq(body,env+[dict(zip(params,args))|{p:None for p in locals_}])
def ev(x,env):
    if isinstance(x,Sym):return look(x,env)
    if not isinstance(x,list):return x
    if not x:return None
    f,*a=x
    if f=='quote':return a[0]
    if f=='defun':FUN[a[0]]=(a[1],a[2:]);return a[0]
    if f=='setq':
        res=None
        for k,v in zip(a[::2],a[1::2]):res=put(k,ev(v,env),env)
        return res
    if f=='if':return ev(a[1],env) if truth(ev(a[0],env)) else ev(a[2],env) if len(a)>2 else None
    if f=='cond':
        for branch in a:
            r=ev(branch[0],env)
            if truth(r):return seq(branch[1:],env) if len(branch)>1 else r
        return None
    if f=='and':
        return all(truth(ev(z,env)) for z in a)
    if f=='or':
        return any(truth(ev(z,env)) for z in a)
    if f=='progn':return seq(a,env)
    if f=='foreach':
        r=None
        for v in ev(a[1],env) or []:
            put(a[0],v,env);r=seq(a[2:],env)
        return r
    if f=='repeat':
        r=None
        for _ in range(ev(a[0],env)):r=seq(a[1:],env)
        return r
    if f=='while':
        r=None
        while truth(ev(a[0],env)):r=seq(a[1:],env)
        return r
    if f=='mapcar':
        fn=ev(a[0],env)
        return [call(fn,list(vals),env) for vals in zip(*(ev(z,env) or [] for z in a[1:]))] or None
    if f=='vl-some':
        fn=ev(a[0],env)
        for val in ev(a[1],env) or []:
            r=call(fn,[val],env)
            if truth(r):return r
        return None
    if f=='vl-sort':
        vals=ev(a[0],env) or [];fn=ev(a[1],env)
        def cmp(x,y):
            if truth(call(fn,[x,y],env)):return -1
            if truth(call(fn,[y,x],env)):return 1
            return 0
        return sorted(vals,key=functools.cmp_to_key(cmp))
    if f=='apply':return call(ev(a[0],env),ev(a[1],env) or [],env)
    return call(f,[ev(z,env) for z in a],env)
BUILTIN={
    'car':first,'cdr':tail,'caar':lambda x:first(first(x)),'cadr':lambda x:nth(1,x),'caddr':lambda x:nth(2,x),'cadar':lambda x:nth(1,first(x)),
    'list':lambda *a:list(a),'cons':lambda a,b:[a]+(b or []),'reverse':lambda a:list(reversed(a or [])) or None,'nth':nth,'length':lambda a:len(a or []),
    'assoc':assoc,'member':member,'equal':equal,'null':lambda a:not truth(a),'not':lambda a:not truth(a),
    'numberp':lambda x:isinstance(x,(int,float)) and not isinstance(x,bool),'+':lambda *x:sum(x),'-':sub,'*':lambda *x:math.prod(x),'/':div,
    '=':compare(operator.eq),'<':compare(operator.lt),'>':compare(operator.gt),'<=':compare(operator.le),'>=':compare(operator.ge),
    'append':lambda *xs:[v for x in xs for v in x or []],  'fix':int, 'subst':lambda new,old,seq:[new if equal(x,old) else x for x in seq],
    'trans':lambda p,*args:p,'getvar':lambda var: {'VIEWSIZE':1000.0,'SCREENSIZE':[1000,1000]}[var],
    '1+':lambda x:x+1,'rem':operator.mod, 'cddr':lambda x:tail(tail(x)),
    'sqrt':math.sqrt,'abs':abs,'distance':dist,'atan':lambda y,x=1:math.atan2(y,x),'float':float,'cos':math.cos,'sin':math.sin,
    'princ':lambda *a:print(*a,end='') if a else None,'strcat':lambda *a:''.join(a),'itoa':str,
}
root=Path(__file__).resolve().parents[1]
env=[GLOBAL]
source=(root/'LayherSnap.lsp').read_text()
module=source[source.index('; BEGIN LYLINE'):source.index('; END LYLINE')]
seq(parse(source[source.index('(defun ly:key '):source.index('(defun ly:refresh ')]),env)
seq(parse(module),env)
seq(parse((root/'tools'/'test_lyline.lsp').read_text()),env)
assert GLOBAL['ly:line-test-failures']==0
# New v0.5.1 pure geometry/interaction kernels; no graphics emulation.
s=["T", "TEST", "H", 2072, 0, 0, "Test", [["END",[0,0,0]],["END",[2072,0,0]]],"TEST"]
v=["V", "TESTV", "V", 0, 2000, 0, "Test", [["BOTTOM",[0,0,0]],["TOP",[0,0,2000]],["ROS",[0,0,400]],["ROS",[0,0,900]]],"TEST"]
a=[12000,7000,2402]
theta=.41
target=[a[0]+2072*math.cos(theta),a[1]+2072*math.sin(theta),a[2]]
c=call('ly:line-target-choices',[a,target,[s,v],"H"],env)
assert len(c)==1 and math.dist(c[0][1],target)<1e-8 and c[0][0]==s
far=[a[0]+2075*math.cos(theta),a[1]+2075*math.sin(theta),a[2]]
assert not call('ly:line-target-choices',[a,far,[s,v],"H"],env)
assert not call('ly:line-target-choices',[a,target,[s,v],"V"],env)
assert call('ly:line-duplicate',[a,target,[[target,a]]],env)
assert not call('ly:line-duplicate',[a,far,[[target,a]]],env)
w=call('ly:line-tube-vectors',[[0,0,0],[2072,0,0],24.15],env)
assert len(w)==40 and max(x[0] for x in w)==2072
assert all(abs(math.hypot(x[1],x[2])-24.15)<1e-8 for x in w)
ghost=call('ly:line-ghost',[[0,0,0],[v,[0,0,2000],[0,0,0],0]],env)
assert len(ghost)==120 and max(x[2] for x in ghost)==2000
assert any(abs(math.hypot(x[0],x[1])-60)<1e-8 for x in ghost)
print('\nPASS exact rotated node matches; 3 mm mismatch rejected; reversed duplicate rejected; eight-sided 3D tube and rosette preview.')
nodes=[[[12,14,100],"ROS"],[[12,14,101],"TOP"],[[90,90,20],"END"]]
index=call('ly:line-index',[nodes],env)
hits=call('ly:line-hits',[index,[12,15,0],12],env)
assert len(hits)==2 and hits[0][0]==[12,14,101]
index2=call('ly:line-index-add',[index,nodes[0]],env)
assert len(call('ly:line-hits',[index2,[12,15,0],12],env))==2
assert not call('ly:line-hits',[index,[200,200,0],12],env)
print('PASS screen row index and nearest projected port depth.')
# 0.5.1 revised vertical workflow: test actual catalogue dimensions and port
# coordinates rather than assuming a new geometry variant.
actual=parse(source)
for form in actual:
    if form[0]=='setq' and form[1]=='ly:specs': seq([form],env)
parts=GLOBAL['ly:specs']
collar=next(s for s in parts if s[0]=='MOD-COLLAR')
std=next(s for s in parts if s[0]=='MOD-V-2000')
std_short=next(s for s in parts if s[0]=='MOD-V-500')
std_long=next(s for s in parts if s[0]=='MOD-V-2500')
axes=[[1.,0.,0.],[0.,1.,0.],[-1.,0.,0.],[0.,-1.,0.]]
anchor=[2072.,2072.,0.]
assert call('ly:line-ros-limits',[std],env)==[400,1900]
assert call('ly:line-ros-limits',[std_short],env)==[400,400]
assert call('ly:line-ros-limits',[std_long],env)==[400,2400]
assert call('ly:line-span',[collar],env)==[0.,100]
for grid in ('SYSTEM','METRIC','BOTH'):
    assert collar in call('ly:line-grid-specs',[[collar,std],grid],env)
    for mode in ('A','V'):
        choices=call('ly:line-available-candidates',[anchor,[collar,std,std_short,std_long],axes,mode,None],env)
        up=next(c for c in choices if c[0]==std and c[1][2]>0)
        down=next(c for c in choices if c[0]==std and c[1][2]<0)
        assert up[1]==[2072,2072,2000] and up[2]==[2072,2072,100] and up[4]=='ROSETTE'
        assert down[1]==[2072,2072,-2000] and down[2]==[2072,2072,-1900] and down[3]==0
        assert any(c[0]==std_short and c[1]==[2072,2072,500] and c[2]==[2072,2072,100] for c in choices)
        coll=next(c for c in choices if c[0]==collar and c[1][2]>0)
        assert coll[1]==[2072,2072,100] and coll[2]==anchor
        # projected vertical screen view: a short rise prefers collar.
        proj=[[c,[0,c[1][2],0]] for c in choices]
        assert call('ly:line-nearest',[[0,0,0],[0,95,0],proj,5.],env)[0]==collar
        assert call('ly:line-nearest',[[0,0,0],[0,1990,0],proj,5.],env)[0]==std
# full displaced shaft and actual rosette positions are previewed.
ghost=call('ly:line-ghost',[anchor,up],env)
assert min(p[2] for p in ghost)==100 and max(p[2] for p in ghost)==2100
assert any(abs(math.hypot(p[0]-2072,p[1]-2072)-60)<1e-8 and abs(p[2]-2000)<=5 for p in ghost)
baseghost=call('ly:line-ghost',[anchor,coll],env)
assert min(p[2] for p in baseghost)==-80 and max(p[2] for p in baseghost)==100
# Real end-mode and context-aware switch for collar TOP.
seg=call('ly:line-segment',[collar,[[anchor,'ROS'],[coll[1],'TOP']]],env)
assert seg==[anchor,coll[1],'B']
stack=call('ly:line-available-candidates',[coll[1],[collar,std],axes,'V',[seg]],env)
assert len(stack)==1 and stack[0][0]==std and stack[0][2]==coll[1] and stack[0][1]==[2072,2072,2100]
assert not call('ly:line-available-candidates',[coll[1],[collar],axes,'C',[seg]],env)
# The standard already present overlaps a displaced duplicate regardless of
# its rosette cursor endpoints, and the explicit S mode stays end-to-end.
existing=[[up[2],[2072,2072,2100],'V']]
assert not any(c[0]==std and c[1][2]>0 for c in (call('ly:line-available-candidates',[anchor,[std,collar],axes,'V',existing],env) or []))
# Every catalog standard is kept at its nominal size, including a one-rosette
# 500 mm part and variants with a spigot. Four successive 2 m pieces must fit.
for spec in (s for s in parts if s[2]=='V'):
    h=spec[4]; limits=call('ly:line-ros-limits',[spec],env)
    for direction in (-1,1):
        choice=call('ly:line-build-ros',[anchor,spec,limits,direction],env)
        assert choice[1][2]==direction*h
        assert choice[2][2]==min(0,direction*h)+100
        assert choice[2][2]+limits[1]==max(0,direction*h)
for mode in ('A','V','R'):
    start=anchor; segments=[seg]
    for i in range(4):
        choices=call('ly:line-available-candidates',[start,[std,std_long,std_short,collar],axes,mode,segments],env)
        wanted=[2072,2072,(i+1)*2000]
        matches=[c for c in choices if c[1]==wanted]
        assert len(matches)==1 and matches[0][0]==std, (mode,i,matches)
        c=matches[0]
        assert c[2][2]==i*2000+100
        segments.append([c[2],[2072,2072,(i+1)*2000+100],'V'])
        start=c[1]
    assert len(segments)==5 and segments[-1][1][2]==8100
schoices=call('ly:line-available-candidates',[anchor,[std],axes,'S',None],env)
assert any(c[1]==[2072,2072,2000] and c[2]==anchor for c in schoices)
# Exact existing target fallback is not permitted to reintroduce a filtered
# vertical candidate; normal rotated horizontal/diagonal matching still works.
assert not call('ly:line-target-choices',[anchor,up[1],[std],'V'],env)
assert not call('ly:line-target-choices',[anchor,coll[1],[collar],'C'],env)
print('PASS nominal 2000 mm grid step with unchanged shaft offset +100 mm, four consecutive standards in A/V/R, collar 100 mm in all grids, upward/downward offsets, full preview, automatic physical-end stacking and vertical overlap prevention.')
print('All pure geometry tests passed (independent Lisp evaluator; projected coordinates mocked).')

# Catalogue-confirmed half-width diagonals (2680/104 to 2683/104).
for h in (500,1000,1500,2000):
    spec=next(s for s in parts if s[0]==f'MOD-D-1036-{h}')
    assert spec[7]==[['END',[0,0,0]],['END',[1036,0,h]]]
    for grid in ('SYSTEM','BOTH'):
        assert spec in call('ly:line-grid-specs',[[spec],grid],env)
    assert not call('ly:line-grid-specs',[[spec],'METRIC'],env)
    target=[3108,2072,h]
    choices=call('ly:line-target-choices',[anchor,target,[spec],'D'],env)
    assert len(choices)==1 and choices[0][0]==spec and choices[0][1]==target
print('PASS all four 1036 mm vertical diagonals have exact endpoints and SYSTEM/BOTH eligibility.')
