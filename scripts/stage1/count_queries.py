import requests, json, sys
from q import Q, BASE
for k,q in Q.items():
    r=requests.get('https://api.openalex.org/works',params={'filter':BASE+',title_and_abstract.search:'+q,'per-page':1,'select':'id','mailto':'meng_xz@yeah.net'},timeout=60)
    j=r.json() if r.status_code==200 else {}
    print(k, r.status_code, j.get('meta',{}).get('count'), r.headers.get('x-ratelimit-remaining-usd'), r.text[:200] if r.status_code!=200 else '')
