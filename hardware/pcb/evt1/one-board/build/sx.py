import re, json, math
class Atom:
    __slots__=('raw',)
    def __init__(self,raw): self.raw=raw
    @property
    def value(self):
        return json.loads(self.raw) if self.raw.startswith('"') else self.raw
    def __repr__(self): return self.raw
def atom(v):
    if isinstance(v,float):
        s=('%.6f'%v).rstrip('0').rstrip('.'); 
        if s=='-0': s='0'
        return Atom(s)
    return Atom(str(v))
def string(s): return Atom(json.dumps(str(s),ensure_ascii=False))
TOK=re.compile(r'"(?:\\.|[^"\\])*"|[()]|[^()\s]+')
def parse(text):
    stack=[];root=None
    for t in TOK.findall(text):
        if t=='(':
            n=[]
            if stack: stack[-1].append(n)
            stack.append(n)
        elif t==')':
            n=stack.pop()
            if not stack: root=n
        else: stack[-1].append(Atom(t))
    return root
def tag(n): return n[0].value if isinstance(n,list) and n and isinstance(n[0],Atom) else ''
def children(n,t): return [v for v in n if isinstance(v,list) and tag(v)==t]
def child(n,t): return next((v for v in n if isinstance(v,list) and tag(v)==t),None)
def dump(n,depth=0):
    if isinstance(n,Atom): return n.raw
    flat='('+' '.join(dump(v,99) for v in n)+')'
    if depth>=99 or len(flat)<155: return flat
    return '('+'\n'.join(('  '*(depth+1) if i else '')+dump(v,depth+1) for i,v in enumerate(n))+')'
def fnum(a): return float(a.raw)
def ref_of(fp):
    for t in children(fp,'fp_text'):
        if t[1].value=='reference': return t[2].value
    for p in children(fp,'property'):
        if p[1].value=='Reference': return p[2].value
    return None
