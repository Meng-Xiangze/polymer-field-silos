import requests, json, time, sys, datetime, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from q2 import Q2
from pull import RAW, get, save, MAIL
def part(field, tag, flt):
    pg=1
    while True:
        fn=f'{field}_q2ids_{tag}_p{pg:03d}.json'
        if (RAW/fn).exists():
            b=json.loads((RAW/fn).read_text())
            if 'results' in b:
                if pg*200>=b['meta']['count'] or not b['results']: break
                pg+=1; continue
        p={'filter':flt+',title_and_abstract.search:'+Q2[field],'per-page':200,'page':pg,'select':'id,publication_year','mailto':MAIL}
        r=get(p)
        if r.status_code==429: time.sleep(5); r=get(p)
        b,m=save(fn,p,r)
        if not r.ok: print('STOP',field,tag,pg,r.text[:300],flush=True); return False
        tot=b['meta']['count']
        if pg==1: print(field,tag,tot,m['remaining_usd'],flush=True)
        if tot>10000: print('WARN',tot)
        if pg*200>=tot or not b['results']: break
        pg+=1; time.sleep(1.1)
    return True
if __name__=='__main__':
    f=sys.argv[1]
    parts=[(f'y{y}',f'publication_year:{y},type:article|review,language:en') for y in range(2020,2027)]
    for tag,flt in parts:
        if not part(f,tag,flt): break
    print('DONE',f,flush=True)
