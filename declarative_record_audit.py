# -*- coding: utf-8 -*-
"""Declarative comparison engine: exact typed records, no executable spec."""
import json,re,sys,pathlib
ID=re.compile(r'[a-z][a-z0-9_]{0,31}')
TYPES={'text','enum','integer','boolean'}
def validate(s):
    if type(s)!=dict or set(s)!={'schema','name','fields','compare','protected'} or s['schema']!=1 or type(s['name'])!=str or not 1<=len(s['name'])<=80 or type(s['protected'])!=bool:raise ValueError('spec schema')
    fs=s['fields'];cs=s['compare']
    if type(fs)!=dict or not 1<=len(fs)<=8 or 'id' in fs or type(cs)!=list or not cs or any(type(x)!=str for x in cs) or len(cs)!=len(set(cs)) or set(cs)!=set(fs):raise ValueError('fields')
    for k,v in fs.items():
        if not ID.fullmatch(k) or type(v)!=dict or v.get('type') not in TYPES:raise ValueError('field')
        t=v['type']
        if t=='enum':
            if set(v)!={'type','values'} or type(v['values'])!=list or not 2<=len(v['values'])<=12 or any(type(x)!=str or not 1<=len(x)<=40 for x in v['values']) or len(set(v['values']))!=len(v['values']):raise ValueError('enum')
        elif set(v)!={'type'}:raise ValueError('field options')
    return s
def val(x,v):
    t=v['type']
    return (type(x)==str and len(x)<=2000 if t=='text' else type(x)==str and x in v['values'] if t=='enum' else type(x)==int and -1000000000<=x<=1000000000 if t=='integer' else type(x)==bool)
def index(rows,fs):
    if type(rows)!=list or len(rows)>10000:raise ValueError('rows')
    out={}
    for r in rows:
        if type(r)!=dict or set(r)!=set(fs)|{'id'} or type(r['id'])!=str or not 1<=len(r['id'])<=200 or r['id'] in out or not all(val(r[k],v) for k,v in fs.items()):raise ValueError('record')
        out[r['id']]=r
    return out
def audit(spec,baseline,candidate,protected):
    s=validate(spec);fs=s['fields'];a=index(baseline,fs);b=index(candidate,fs)
    if type(protected)!=list or len(protected)>10000 or any(type(k)!=str or not 1<=len(k)<=200 for k in protected) or len(set(protected))!=len(protected) or (protected and not s['protected']):raise ValueError('protected')
    common=sorted(a.keys()&b.keys())
    changes=[{'id':k,'fields':[f for f in s['compare'] if a[k][f]!=b[k][f]]} for k in common]
    changes=[x for x in changes if x['fields']]
    missing=sorted(a.keys()-b.keys());added=sorted(b.keys()-a.keys());pm=sorted(set(protected)-b.keys());pc=sorted(set(protected)&{r['id'] for r in changes})
    return {'matched':len(common),'changes':changes,'missing':missing,'added':added,'protected_missing':pm,'protected_changed':pc,'review_required':not common or bool(changes or missing or added or pm)}
def load(p):
    with pathlib.Path(p).open('rb') as f:b=f.read(4194305)
    if len(b)>4194304:raise ValueError('size')
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(b.decode('utf-8-sig'),object_pairs_hook=pairs)
def main():
    if len(sys.argv)!=5:return 2
    try:r=audit(*(load(x) for x in sys.argv[1:]))
    except (ValueError,OSError,RecursionError,TypeError):return 2
    print(json.dumps(r,ensure_ascii=True,indent=2));return int(r['review_required'])
if __name__=='__main__':raise SystemExit(main())
