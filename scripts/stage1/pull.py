import requests, json, time, sys, datetime, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from q import Q, BASE
RAW=pathlib.Path(__file__).resolve().parents[2]/'data'/'raw'; RAW.mkdir(parents=True,exist_ok=True)
SELECT='id,doi,display_name,publication_year,publication_date,cited_by_count,authorships,referenced_works,abstract_inverted_index,primary_location,type,language,primary_topic'
MAIL='meng_xz@yeah.net'
def get(params):
    import os
    key=os.environ.get('OPENALEX_API_KEY')
    # optional OpenAlex key, read from the environment only and never written to disk
    if key: params={**params, 'api_key': key}
    wait=10
    for i in range(40):
        try:
            r=requests.get('https://api.openalex.org/works',params=params,timeout=120)
        except Exception as e:
            print('net err, sleep',wait,flush=True); time.sleep(wait); wait=min(wait*2,120); continue
        if r.status_code==429 and 'budget' not in r.text.lower():
            try: ra=float(r.json().get('retryAfter',0))
            except Exception: ra=0
            s=max(wait,ra+1); print('429, sleep',s,flush=True); time.sleep(s); wait=min(wait*2,120); continue
        if r.status_code>=500: print(r.status_code,'sleep',wait,flush=True); time.sleep(wait); wait=min(wait*2,120); continue
        return r
    return r
def _strip_key(url):
    from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
    u=urlsplit(url); q=[(k,v) for k,v in parse_qsl(u.query, keep_blank_values=True) if k!='api_key']
    return urlunsplit(u._replace(query=urlencode(q)))
def save(name, params, r):
    import re as _re
    params={k:v for k,v in params.items() if k!='api_key'}
    meta={'retrieved_at':datetime.datetime.now().astimezone().isoformat(),'url':_strip_key(r.url),'params':params,'authenticated':bool(__import__('os').environ.get('OPENALEX_API_KEY')),'status':r.status_code,
          'cost_usd':r.headers.get('x-ratelimit-cost-usd'),'remaining_usd':r.headers.get('x-ratelimit-remaining-usd')}
    body=r.json() if r.ok else {'error':r.text}
    (RAW/name).write_text(json.dumps({'_retrieval':meta,**body},ensure_ascii=False))
    return body, meta
def cursor_pull(field):
    cur='*'; i=0
    while cur:
        p={'filter':BASE+',title_and_abstract.search:'+Q[field],'per-page':200,'cursor':cur,'select':SELECT,'mailto':MAIL}
        fn=f'{field}_cursor_p{i:03d}.json'
        r=get(p); b,m=save(fn,p,r)
        if not r.ok: print('STOP',field,i,r.text[:300]); return False
        print(field,i,len(b['results']),b['meta']['count'],m['remaining_usd'],flush=True)
        cur=b['meta'].get('next_cursor'); i+=1
        if not b['results']: break
        time.sleep(1.1)
    return True
def sample_pull(field,n,seed,pages=None):
    for pg in range(1,(n+199)//200+1):
        if pages and pg not in pages: continue
        fn=f'{field}_sample{n}_seed{seed}_p{pg:03d}.json'
        if (RAW/fn).exists() and 'results' in json.loads((RAW/fn).read_text()): continue
        p={'filter':BASE+',title_and_abstract.search:'+Q[field],'per-page':200,'page':pg,'sample':n,'seed':seed,'select':SELECT,'mailto':MAIL}
        r=get(p); b,m=save(fn,p,r)
        if not r.ok: print('STOP',field,pg,r.text[:300]); return False
        print(field,pg,len(b['results']),b['meta']['count'],m['remaining_usd'],flush=True)
        time.sleep(1.1)
    return True
if __name__=='__main__':
    mode=sys.argv[1]; field=sys.argv[2]
    if mode in ('page','parts'): pass
    elif mode=='cursor': cursor_pull(field)
    else: sample_pull(field,int(sys.argv[3]),int(sys.argv[4]),[int(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else None)

def page_pull(field, year=None):
    flt=BASE if year is None else BASE.replace('publication_year:2020-2026',f'publication_year:{year}')
    pg=1; tot=None
    while True:
        tag='' if year is None else f'_y{year}'
        fn=f'{field}_full{tag}_p{pg:03d}.json'
        if (RAW/fn).exists():
            b=json.loads((RAW/fn).read_text())
            if 'results' in b:
                tot=b['meta']['count']
                if pg*200>=tot: break
                pg+=1; continue
        p={'filter':flt+',title_and_abstract.search:'+Q[field],'per-page':200,'page':pg,'select':SELECT,'mailto':MAIL}
        r=get(p); b,m=save(fn,p,r)
        if not r.ok: print('STOP',field,year,pg,r.text[:300],flush=True); return False
        tot=b['meta']['count']
        print(field,year,pg,len(b['results']),tot,m['remaining_usd'],m['cost_usd'],flush=True)
        if pg*200>=tot or not b['results']: break
        pg+=1; time.sleep(1.1)
    return True
if __name__=='__main__' and sys.argv[1]=='page':
    page_pull(sys.argv[2], int(sys.argv[3]) if len(sys.argv)>3 else None)

def part_pull(field, tag, flt):
    pg=1
    while True:
        fn=f'{field}_full_{tag}_p{pg:03d}.json'
        if (RAW/fn).exists():
            b=json.loads((RAW/fn).read_text())
            if 'results' in b:
                if pg*200>=b['meta']['count'] or not b['results']: break
                pg+=1; continue
        p={'filter':flt+',title_and_abstract.search:'+Q[field],'per-page':200,'page':pg,'select':SELECT,'mailto':MAIL}
        r=get(p); b,m=save(fn,p,r)
        if not r.ok: print('STOP',field,tag,pg,r.text[:300],flush=True); return False
        tot=b['meta']['count']
        if pg==1 or pg%10==0: print(field,tag,pg,len(b['results']),tot,m['remaining_usd'],flush=True)
        if tot>10000: print('WARN >10000',field,tag,tot,flush=True)
        if pg*200>=tot or not b['results']: break
        pg+=1; time.sleep(1.05)
    return True
PARTS=[]
for y in range(2020,2027):
    if y in (2025,2026):
        PARTS.append((f'y{y}h1',f'from_publication_date:{y}-01-01,to_publication_date:{y}-06-30,type:article|review,language:en'))
        PARTS.append((f'y{y}h2',f'from_publication_date:{y}-07-01,to_publication_date:{y}-12-31,type:article|review,language:en'))
    else:
        PARTS.append((f'y{y}',f'publication_year:{y},type:article|review,language:en'))
if __name__=='__main__' and sys.argv[1]=='parts':
    for tag,flt in PARTS:
        if not part_pull(sys.argv[2],tag,flt): break
    print('DONE',sys.argv[2],flush=True)
