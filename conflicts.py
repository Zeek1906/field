"""Counts spec rows that say No/None while the same trim's equipment list shows a matching item as standard.
Mirrors conflict() in index.html. Usage: python3 conflicts.py  (prints a one-line summary, then details with -v)"""
import json,re,sys
CSTOP={'and','the','with','for','power','system','control','assist','package','pwr','mopar®'}
CQ={'front','rear','driver','passenger','second','third','2nd','3rd','row'}
BACK={'rear','second','2nd'}
THIRD={'third','3rd'}
def toks(s):
    a=set();q=set()
    for w in re.findall(r'[a-z0-9]+',str(s).lower()):
        if w in CQ:q.add(w)
        elif w not in CSTOP and len(w)>2:a.add(w)
    return a,q
def val(r,i): return r[3][i] if isinstance(r[3],list) else r[3]
def conflict(v,i,desc,x):
    if not re.match(r'^(No|None)$',str(x).strip(),re.I):return None
    ra,rq=toks(desc)
    if len(ra)<2:return None
    back=bool(rq&BACK);fr='front' in rq;th=bool(rq&THIRD)
    for p in v['pk']:
        c=p[1][i]
        if not c or not('*' in c or c[0]=='S'):continue
        if re.search(r'^(delete|non|no)\b|\bdelete\b',p[0],re.I):continue
        ta,tq=toks(p[0]);tb=bool(tq&BACK)
        if th and not(tq&THIRD):continue
        if back and not tb:continue
        if fr and 'front' not in tq:continue
        if not back and not fr and not th and (rq&{'driver','passenger'}) and not(tq&{'driver','passenger'}):continue
        hit=len(ra&ta)
        if hit==len(ra) or (hit>=3 and hit/len(ra)>=.75):return p[0]
def run():
    res=[]
    for b in ['jeep','ram','dodge','chrysler','fiat','alfa']:
        d=json.load(open(f'data-{b}.json'))
        for v in d['vehicles']:
            for i,t in enumerate(v['trims']):
                for r in v['rows']:
                    c=conflict(v,i,r[2],val(r,i))
                    if c:res.append((b,v['year'],t['n'],r[2],c))
    return res
if __name__=='__main__':
    res=run();print('Spec/equipment conflicts:',len(res),'across',len({(r[0],r[1],r[2]) for r in res}),'trims;',len({(r[0],r[3]) for r in res}),'distinct features')
    if '-v' in sys.argv:
        for r in res:print(*r,sep=' | ')
