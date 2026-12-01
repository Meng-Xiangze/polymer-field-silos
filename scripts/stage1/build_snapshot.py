"""Build the frozen snapshot: sampled works (seed 20261201) plus all qualifying-pool records, from data/raw."""
import json, csv, pathlib, re
ROOT=pathlib.Path(__file__).resolve().parents[2]; RAW=ROOT/'data'/'raw'; R2=ROOT/'results'/'stage1'; OUT=ROOT/'data'/'snapshot'; OUT.mkdir(parents=True,exist_ok=True)
F=['aging','catalytic','battery']
KEEP=['id','doi','display_name','publication_year','publication_date','cited_by_count','type','language','primary_location','authorships','referenced_works','abstract_inverted_index','primary_topic']
want={}; samp={}
for f in F:
    for r in csv.DictReader(open(R2/f'qualifying_{f}.csv')):
        want[r['openalex_id']]=f
        if r['in_sample']=='1': samp.setdefault(f,set()).add(r['openalex_id'])
recs={}
for p in sorted(RAW.glob('*_full*_p*.json')):
    for w in json.loads(p.read_text())['results']:
        if w['id'] in want and w['id'] not in recs:
            recs[w['id']]={k:w.get(k) for k in KEEP}
print('pool records found',len(recs),'of',len(want))
for f in F:
    with open(OUT/f'pool_{f}.jsonl','w') as fp, open(OUT/f'works_{f}.jsonl','w') as fs:
        for i,ff in sorted(want.items()):
            if ff!=f: continue
            w=dict(recs[i]); w['field']=f; w['in_sample']=i in samp[f]
            fp.write(json.dumps(w,ensure_ascii=False)+'\n')
            if w['in_sample']: fs.write(json.dumps(w,ensure_ascii=False)+'\n')
    print(f,sum(1 for _ in open(OUT/f'works_{f}.jsonl')))

# Angewandte rule: the German edition (ISSN-L 0044-8249) and the International Edition (1433-7851)
# are one journal. Duplicate EN/DE records were already removed in Stage 1. Any remaining German-edition
# record is relabelled to the International Edition so journal-level statistics count one journal.
ANG_DE, ANG_INT = "0044-8249", {"id": "https://openalex.org/S67393510", "display_name": "Angewandte Chemie International Edition", "issn_l": "1433-7851", "type": "journal"}
for f in F:
    for kind in ("pool", "works"):
        p = OUT / f"{kind}_{f}.jsonl"; rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]; n = 0
        for w in rows:
            src = (w.get("primary_location") or {}).get("source") or {}
            if src.get("issn_l") == ANG_DE:
                src2 = dict(src); src2.update(ANG_INT); src2["issn"] = ["1433-7851", "1521-3773"]
                w["primary_location"]["source"] = src2; w["_journal_normalized_from"] = "Angewandte Chemie (0044-8249)"; n += 1
        p.write_text("".join(json.dumps(w, ensure_ascii=False) + "\n" for w in rows))
        print("angewandte relabel", kind, f, n)
