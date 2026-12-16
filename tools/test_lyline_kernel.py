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
    if f=='while':
        r=None
        while truth(ev(a[0],env)):r=seq(a[1:],env)
        return r
    if f=='mapcar':
        fn=ev(a[0],env)
        return [call(fn,list(vals),env) for vals in zip(*(ev(z,env) or [] for z in a[1:]))] or None
    if f=='apply':return call(ev(a[0],env),ev(a[1],env) or [],env)
    return call(f,[ev(z,env) for z in a],env)
BUILTIN={
    'car':first,'cdr':tail,'caar':lambda x:first(first(x)),'cadr':lambda x:nth(1,x),'caddr':lambda x:nth(2,x),'cadar':lambda x:nth(1,first(x)),
    'list':lambda *a:list(a),'cons':lambda a,b:[a]+(b or []),'reverse':lambda a:list(reversed(a or [])) or None,'nth':nth,'length':lambda a:len(a or []),
    'assoc':assoc,'member':member,'equal':equal,'null':lambda a:not truth(a),'not':lambda a:not truth(a),
    'numberp':lambda x:isinstance(x,(int,float)) and not isinstance(x,bool),'+':lambda *x:sum(x),'-':sub,'*':lambda *x:math.prod(x),'/':div,
    '=':compare(operator.eq),'<':compare(operator.lt),'>':compare(operator.gt),'<=':compare(operator.le),'>=':compare(operator.ge),
    'sqrt':math.sqrt,'abs':abs,'distance':dist,'atan':lambda y,x=1:math.atan2(y,x),'float':float,'cos':math.cos,'sin':math.sin,
    'princ':lambda *a:print(*a,end='') if a else None,'strcat':lambda *a:''.join(a),'itoa':str,
}
root=Path(__file__).resolve().parents[1]
env=[GLOBAL]
source=(root/'LayherSnap.lsp').read_text()
module=source[source.index('; BEGIN LYLINE'):source.index('; END LYLINE')]
seq(parse(module),env)
seq(parse((root/'tools'/'test_lyline.lsp').read_text()),env)
assert GLOBAL['ly:line-test-failures']==0
print('\nAll pure geometry tests passed (independent Lisp evaluator).')
