"""Cross-citation from each community sample to the full qualifying pools (v2)."""
import json, csv, statistics
from pathlib import Path
R = Path(__file__).resolve().parent.parent; P = R / "data" / "snapshot"
F = ["aging", "catalytic", "battery"]
pool = {f: {json.loads(l)["id"] for l in open(P / f"pool_{f}.jsonl")} for f in F}
samp = {f: [json.loads(l) for l in open(P / f"works_{f}.jsonl")] for f in F}
# references to removed duplicates are remapped to the kept record (stage-1 deduplication)
DUP = {r["dropped"]: r["kept"] for r in csv.DictReader(open(R / "results" / "stage1" / "duplicates_removed.csv", encoding="utf-8"))}
rows = []
for a in F:
    refs_n = [len({DUP.get(r, r) for r in (w.get("referenced_works") or [])}) for w in samp[a]]
    tot = sum(refs_n)
    for b in F:
        citing = 0; m = 0
        for w in samp[a]:
            k = len({DUP.get(r, r) for r in (w.get("referenced_works") or [])} & pool[b] - {w["id"]})
            m += k; citing += k > 0
        rows.append({"citing_sample": a, "cited_pool": b, "n_citing_papers": len(samp[a]), "pool_size": len(pool[b]),
                     "papers_citing": citing, "paper_frac": citing / len(samp[a]), "matching_refs": m, "total_refs": tot,
                     "ref_frac": m / tot if tot else 0, "median_refs_per_paper": statistics.median(refs_n)})
with open(R / "results/cross_citation_to_pools.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r["citing_sample"], "->", r["cited_pool"], r["papers_citing"], f"{100*r['paper_frac']:.1f}%", r["matching_refs"], f"{100*r['ref_frac']:.2f}%", r["median_refs_per_paper"])
