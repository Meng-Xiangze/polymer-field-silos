import json,csv,random,collections,sys,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'data'))
import filter_terms as T
SEED=20261201
FIELDS=['aging','catalytic','battery']; NAME={'aging':'Polymer aging','catalytic':'Chemical recycling','battery':'Battery aging'}
OUT=ROOT/'results'/'stage1'; OUT.mkdir(parents=True,exist_ok=True)
R=[json.loads(l) for l in open(ROOT/'data'/'raw'/'derived_records.jsonl')]
R=[r for r in R if r['year'] and 2020<=r['year']<=2026]
# ---- de-duplication ----
# 1) Angewandte Chemie (DE) and Angewandte Chemie International Edition (EN) are recorded as ONE journal.
# 2) Twin works (same normalised title + year; also DOI stem anie/ange) collapse to one record, preferring the
#    journal version over repository/preprint copies, then a served abstract, then the International Edition, then citations.
import re as _re
ANGEW='Angewandte Chemie International Edition'
for r in R:
    if r['journal'] in ('Angewandte Chemie','Angewandte Chemie International Edition'): r['journal_raw']=r['journal']; r['journal']=ANGEW
REPO=_re.compile(r'(zenodo|osti|repositor|arxiv|chemrxiv|research square|ssrn|preprint|biorxiv|figshare|hal\b|university|universidade|universit|digital|scholar|institutional|\(none\)|archive|e-?prints|oai)', _re.I)
def _key(r): return (_re.sub(r'[^a-z0-9]','',r['title'].lower())[:150], r['year'])
def _rank(r): return (not REPO.search(r['journal']), bool(r['abstract'].strip()), r.get('journal_raw')=='Angewandte Chemie International Edition', r['cited'] or 0)
groups={}
for r in R:
    k=_key(r)
    if len(k[0])<25: k=('id',r['id'])
    groups.setdefault(k,[]).append(r)
# DOI-stem pass for Angewandte (10.1002/anie.X vs 10.1002/ange.X)
def _stem(d): 
    m=_re.search(r'10\.1002/an[ig]e\.(\S+)',(d or '').lower()); return m.group(1) if m else None
stem={}
for k,g in list(groups.items()):
    for r in g:
        st=_stem(r['doi'])
        if st:
            if st in stem and stem[st]!=k and stem[st] in groups and k in groups:
                groups[stem[st]].extend(groups.pop(k)); break
            stem.setdefault(st,k)
R=[]; DUPS=[]
for k,g in groups.items():
    g=sorted(g,key=_rank,reverse=True); keep=g[0]
    for d in g[1:]:
        keep['pools']=sorted(set(keep['pools'])|set(d['pools']))
        DUPS.append(dict(kept=keep['id'],dropped=d['id'],kept_journal=keep['journal'],dropped_journal=d.get('journal_raw',d['journal']),title=keep['title']))
    keep['dup_of']=[d['id'] for d in g[1:]]
    R.append(keep)
print('duplicate records removed (all pools):',len(DUPS))
res={}
for r in R:
    has=bool(r['abstract'].strip()); t=r['title']+' . '+r['abstract']
    cl=dict(zip(FIELDS,T.classes(t,r['title'],r['abstract'])))
    q={}; ex={}
    for f in FIELDS:
        inc=all(cl[f].values())
        e=T.excl(f,t,r['title']) if inc else []
        q[f]=inc and not e; ex[f]=e
    r['has_abs']=has; r['inc']={f:all(cl[f].values()) for f in FIELDS}; r['ex']=ex; r['q']=q
pool_count={f:sum(f in r['pools'] for r in R) for f in FIELDS}
rows=[]; summ={}
for f in FIELDS:
    own=[r for r in R if f in r['pools']]
    inc=[r for r in R if r['inc'][f]]
    qual=[r for r in R if r['q'][f]]
    # how many no-abstract records in own pool, and how many of them survive (title-only)
    noabs=[r for r in own if not r['has_abs']]
    noabs_q=[r for r in qual if not r['has_abs']]
    exc=collections.Counter(e for r in inc for e in r['ex'][f])
    dup_removed=sum(len(r['dup_of']) for r in qual); dup_angew=sum(len(r['dup_of']) for r in qual if r['journal']==ANGEW)
    jc=collections.Counter(r['journal'] for r in qual)
    n=min(1000,len(qual)); ids=sorted(r['id'] for r in qual); samp=set(random.Random(SEED).sample(ids,n))
    pds=jc.get('Polymer Degradation and Stability',0)
    pds_pool=sum(1 for r in own if r['journal']=='Polymer Degradation and Stability')
    pds_pool_abs=sum(1 for r in own if r['journal']=='Polymer Degradation and Stability' and r['has_abs'])
    rows.append(dict(community=NAME[f],server_inclusion_pool=len(own),pool_with_abstract=len(own)-len(noabs),pool_no_abstract=len(noabs),
       local_inclusion_pass=len(inc),excluded=len(inc)-len(qual),qualifying=len(qual),qualifying_title_only_no_abstract=len(noabs_q),
       qualifying_outside_own_server_pool=sum(1 for r in qual if f not in r['pools']),
       pds_in_qualifying=pds,pds_share=round(pds/len(qual),4),pds_in_server_pool=pds_pool,pds_in_server_pool_with_abstract=pds_pool_abs,
       duplicates_removed=dup_removed,duplicates_removed_angewandte=dup_angew,sample_n=n,seed=SEED,exclusion_breakdown=';'.join(f'{k}={v}' for k,v in exc.most_common())))
    summ[f]=dict(top25=jc.most_common(25),years=sorted(collections.Counter(r['year'] for r in qual).items()),
       checks={j:jc.get(j,0) for j in ['Polymer Degradation and Stability','Polymer','Macromolecules','European Polymer Journal','Polymer Chemistry','ACS Macro Letters']})
    with open(OUT/f'qualifying_{f}.csv','w',newline='') as fh:
        w=csv.writer(fh); w.writerow(['openalex_id','doi','year','journal','publisher','cited_by_count','abstract_served','in_sample','title'])
        for r in sorted(qual,key=lambda r:r['id']): w.writerow([r['id'],r['doi'],r['year'],r['journal'],r['publisher'],r['cited'],int(r['has_abs']),int(r['id'] in samp),r['title']])
    pick=random.Random(SEED+1).sample(sorted(samp),30)
    byid={r['id']:r for r in qual}
    # 30-record precision draw; the grade column is filled in by hand (on-topic / off-topic)
    with open(OUT/f'spotcheck_{f}.tsv','w',newline='') as fh:
        w=csv.writer(fh,delimiter='\t'); w.writerow(['no','openalex_id','journal','title','grade'])
        for k,i in enumerate(pick,1): w.writerow([k,i,byid[i]['journal'],byid[i]['title'],''])
pairs=[('aging','catalytic'),('aging','battery'),('catalytic','battery')]
ov=dict(inclusion_only={f'{a}&{b}':sum(1 for r in R if r['inc'][a] and r['inc'][b]) for a,b in pairs},
        three_way=sum(1 for r in R if all(r['inc'][f] for f in FIELDS)),
        after_exclusions={f'{a}&{b}':sum(1 for r in R if r['q'][a] and r['q'][b]) for a,b in pairs})
with open(OUT/'counts.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(OUT/'top_journals.csv','w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['community','rank','journal','n','share'])
    for f in FIELDS:
        tot=sum(1 for r in R if r['q'][f])
        for k,(j,c) in enumerate(summ[f]['top25'],1): w.writerow([NAME[f],k,j,c,round(c/tot,4)])
with open(OUT/'year_distribution.csv','w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['year']+[NAME[f] for f in FIELDS])
    for y in range(2020,2027): w.writerow([y]+[dict(summ[f]['years']).get(y,0) for f in FIELDS])
csv.DictWriter(open(OUT/'duplicates_removed.csv','w',newline=''),fieldnames=list(DUPS[0])).writerows([dict(zip(DUPS[0],DUPS[0]))]+DUPS)
json.dump(dict(rows=rows,overlaps=ov,summary=summ),open(OUT/'summary.json','w'),indent=1,ensure_ascii=False)
for r in rows: print(r)
print(ov)
for f in FIELDS:
    tot=sum(1 for r in R if r['q'][f]); print(NAME[f],summ[f]['checks'],summ[f]['years'])
    print('  ',[(j,c,round(100*c/tot,1)) for j,c in summ[f]['top25'][:12]])
