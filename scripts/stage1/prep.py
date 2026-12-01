import json,glob,re,pathlib
RAW=pathlib.Path(__file__).resolve().parents[2]/'data'/'raw'
def recon(inv):
    if not inv: return ''
    n=max(p for v in inv.values() for p in v)+1; w=['']*n
    for k,v in inv.items():
        for p in v: w[p]=k
    return ' '.join(w)
recs={}
for p in sorted(RAW.glob('*_full*_p*.json')):
    f=p.name.split('_')[0]
    for w in json.loads(p.read_text())['results']:
        r=recs.get(w['id'])
        if r: r['pools'].append(f); continue
        s=((w.get('primary_location') or {}).get('source') or {})
        recs[w['id']]=dict(id=w['id'],doi=w.get('doi'),year=w.get('publication_year'),title=w.get('display_name') or '',
          abstract=recon(w.get('abstract_inverted_index')),journal=s.get('display_name') or '(none)',
          publisher=s.get('host_organization_name') or '',cited=w.get('cited_by_count'),pools=[f])
with open(RAW/'derived_records.jsonl','w') as fh:
    for r in recs.values(): fh.write(json.dumps(r,ensure_ascii=False)+'\n')
print(len(recs))
