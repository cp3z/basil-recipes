"""Scale recipe text to a new main-protein weight (same rules as the Kitchen Board)."""
import re
FR={'½':.5,'¼':.25,'¾':.75,'⅓':1/3,'⅔':2/3,'⅛':.125}
FRS={0.125:'⅛',0.25:'¼',0.5:'½',0.75:'¾'}
PAT=re.compile(r'(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)?([½¼¾⅓⅔⅛])?(\s?)(kg|g|ml|Tbsp|tbsp|tsp|cups?|lb|oz|cloves?)(?![A-Za-z])')
PER=re.compile(r'\bper (bowl|serving|jar|plate|portion)')
def fmt(v,u,comma=False):
    lu=u.lower()
    if lu in('g','ml'):
        if v<10: x=round(v*2)/2; return str(int(x)) if x==int(x) else str(x)
        if v<100: return str(int(round(v)))
        n=int(round(v/5)*5); return f"{n:,}" if comma else str(n)
    if lu in('kg','lb','oz'): x=round(v*10)/10; return str(int(x)) if x==int(x) else str(x)
    if lu.startswith('clove'): return str(max(1,int(round(v))))
    q=max(.125,round(v*4)/4); w=int(q); f=round(q-w,3)
    return ((str(w) if w else '')+FRS.get(f,'')) or '⅛'
def scale_text(t,f):
    if f==1 or not t: return t
    def rep(m):
        n,fr,sp,u=m.group(1),m.group(2),m.group(3),m.group(4)
        if not n and not fr: return m.group(0)
        rest=re.split(r'[·,;]',m.string[m.end():])[0]
        if PER.search(rest): return m.group(0)
        v=(float(n.replace(',','')) if n else 0)+(FR[fr] if fr else 0)
        if v<=0: return m.group(0)
        return fmt(v*f,u)+(sp or (' ' if fr and not n else ''))+u
    return PAT.sub(rep,t)
