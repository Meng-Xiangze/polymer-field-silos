import requests,time,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from q2 import Q2, BASE
for k,q in Q2.items():
    for i in range(8):
        r=requests.get('https://api.openalex.org/works',params={'filter':BASE+',title_and_abstract.search:'+q,'per-page':1,'select':'id','mailto':'meng_xz@yeah.net'},timeout=60)
        if r.status_code==429: time.sleep(2.5); continue
        break
    print(k,r.status_code,r.json()['meta']['count'] if r.ok else r.text[:300], len(q))
    time.sleep(1.5)
