# raw_v2 — OpenAlex pulls for the symmetric v2 sampling design (Stage 1)

Retrieved: 2026-12-01 (Asia/Shanghai, UTC+8); per-page timestamps in each file's `_retrieval` block.
Endpoint: https://api.openalex.org/works (keyless, mailto=meng_xz@yeah.net). Paging: `page=` (cursor paging needs an API key),
partitioned by publication year (2025/2026 by half-year for the inclusion pools) so each partition stays under the 10,000-result page cap.
Common filter: `publication_year:2020-2026,type:article|review,language:en` plus `title_and_abstract.search:<query>`.
Field `title_and_abstract.search` is stemmed; quoted terms are exact phrases. No journal seeding, no citation snowball.

Files
- `<field>_full_<part>_pNNN.json`: full records of the INCLUSION pool (classes only, no exclusions); query = Q below.
- `<field>_q2ids_y<year>_pNNN.json`: IDs of the FINAL definition (all classes AND exclusions); query = Q2 below. Authoritative membership.
- `<field>_groupby_year.json`: server group_by year counts of Q.
- `_tests/`: probe calls, not used.
Field keys: aging = Polymer aging, catalytic = Chemical recycling, battery = Battery aging.

## Inclusion queries (Q)

### aging
```
(polymer OR polymers OR polymeric OR plastic OR plastics OR elastomer OR rubber OR polyethylene OR polypropylene OR polyurethane OR polyolefin OR epoxy OR polyamide OR nylon OR polycarbonate OR polystyrene OR polyester OR polyimide OR PVC OR "poly(vinyl chloride)" OR thermoplastic OR thermoset OR silicone OR PMMA OR "poly(methyl methacrylate)" OR polylactide OR "poly(lactic acid)" OR "polyethylene terephthalate" OR "poly(ethylene terephthalate)" OR HDPE OR LDPE OR XLPE OR EPDM) AND ("aging" OR "ageing" OR "weathering" OR "weathered" OR "photo-oxidation" OR photooxidation OR "photo-oxidative" OR "thermo-oxidative" OR "thermo-oxidation" OR thermooxidative OR "thermal-oxidative" OR "thermal oxidative" OR "oxidative degradation" OR photodegradation OR "photo-degradation" OR "UV degradation" OR hygrothermal OR embrittlement OR "carbonyl index" OR "service life" OR "lifetime prediction")
```

### catalytic
```
(polymer OR polymers OR polymeric OR plastic OR plastics OR elastomer OR rubber OR polyethylene OR polypropylene OR polyurethane OR polyolefin OR epoxy OR polyamide OR nylon OR polycarbonate OR polystyrene OR polyester OR polyimide OR PVC OR "poly(vinyl chloride)" OR thermoplastic OR thermoset OR silicone OR PMMA OR "poly(methyl methacrylate)" OR polylactide OR "poly(lactic acid)" OR "polyethylene terephthalate" OR "poly(ethylene terephthalate)" OR HDPE OR LDPE OR XLPE OR EPDM) AND ("chemical recycling" OR "chemically recyclable" OR upcycling OR depolymerization OR depolymerisation OR solvolysis OR glycolysis OR methanolysis OR aminolysis OR alcoholysis OR hydrogenolysis OR hydrocracking OR "catalytic pyrolysis" OR ((pyrolysis OR "catalytic cracking") AND ("plastic waste" OR "waste plastic" OR "waste plastics" OR "plastic wastes")) OR "monomer recovery" OR "closed-loop recycling") AND (degradation OR depolymerization OR depolymerisation OR cleavage OR scission OR decomposition OR deconstruction OR conversion OR breakdown OR hydrolysis OR pyrolysis OR solvolysis OR glycolysis OR methanolysis OR hydrogenolysis OR upcycling)
```

### battery
```
(("polymer electrolyte" OR "polymer electrolytes" OR "gel polymer" OR "solid polymer" OR "polymeric electrolyte" OR "polymer binder" OR "polymer binders" OR "polymeric binder" OR "polymer separator" OR "polymer separators" OR PEO OR "poly(ethylene oxide)" OR PVDF OR "polyvinylidene fluoride" OR "PVDF-HFP" OR polyacrylonitrile) AND (electrolyte OR binder OR separator)) AND (battery OR batteries OR "lithium-ion" OR "Li-ion" OR "lithium metal" OR "sodium-ion" OR "zinc-ion" OR "lithium-sulfur" OR "solid-state") AND ("aging" OR "ageing" OR degradation OR decomposition OR failure OR "capacity fade" OR "capacity fading" OR "capacity decay" OR "capacity loss" OR "side reaction" OR "side reactions" OR "thermal runaway" OR "chain scission")
```

## Final queries with exclusions (Q2, authoritative)

### aging
```
(polymer OR polymers OR polymeric OR plastic OR plastics OR elastomer OR rubber OR polyethylene OR polypropylene OR polyurethane OR polyolefin OR epoxy OR polyamide OR nylon OR polycarbonate OR polystyrene OR polyester OR polyimide OR PVC OR "poly(vinyl chloride)" OR thermoplastic OR thermoset OR silicone OR PMMA OR "poly(methyl methacrylate)" OR polylactide OR "poly(lactic acid)" OR "polyethylene terephthalate" OR "poly(ethylene terephthalate)" OR HDPE OR LDPE OR XLPE OR EPDM) AND ("aging" OR "ageing" OR "weathering" OR "weathered" OR "photo-oxidation" OR photooxidation OR "photo-oxidative" OR "thermo-oxidative" OR "thermo-oxidation" OR thermooxidative OR "thermal-oxidative" OR "thermal oxidative" OR "oxidative degradation" OR photodegradation OR "photo-degradation" OR "UV degradation" OR hygrothermal OR embrittlement OR "carbonyl index" OR "service life" OR "lifetime prediction") AND (UV OR ultraviolet OR sunlight OR solar OR light OR xenon OR outdoor OR natural OR accelerated OR artificial OR thermal OR heat OR temperature OR oxidation OR oxidative OR oxygen OR ozone OR humidity OR moisture OR water OR seawater OR hygrothermal OR radiation OR irradiation OR gamma OR service OR durability OR lifetime OR "long-term" OR stabilizer OR stabilization OR antioxidant OR weather OR environmental OR environment) NOT ("chemical recycling" OR "chemically recyclable" OR upcycling OR depolymerization OR depolymerisation OR solvolysis OR glycolysis OR methanolysis OR aminolysis OR alcoholysis OR hydrogenolysis OR hydrocracking OR "catalytic pyrolysis" OR ((pyrolysis OR "catalytic cracking") AND ("plastic waste" OR "waste plastic" OR "waste plastics" OR "plastic wastes")) OR "monomer recovery" OR "closed-loop recycling" OR battery OR batteries OR "lithium-ion" OR "fuel cell" OR "fuel cells" OR electrolyzer OR supercapacitor OR "drug delivery" OR "drug release" OR "controlled release" OR "in vivo" OR "tissue engineering" OR scaffold OR patients OR clinical OR elderly OR "age-related" OR senescence OR cancer OR tumor OR mice OR rats OR photocatalytic OR photocatalysis OR photocatalyst OR "methylene blue" OR rhodamine OR "methyl orange" OR tetracycline OR asphalt OR bitumen OR bituminous OR wine OR beer OR cheese OR meat OR ((microplastic OR microplastics OR nanoplastic OR nanoplastics) AND (toxicity OR ecotoxicity OR adsorption OR sorption OR organisms OR zebrafish OR algae OR daphnia OR soil OR sediment OR pollutant OR pollutants OR "heavy metal" OR "heavy metals" OR antibiotic OR antibiotics)))
```

### catalytic
```
(polymer OR polymers OR polymeric OR plastic OR plastics OR elastomer OR rubber OR polyethylene OR polypropylene OR polyurethane OR polyolefin OR epoxy OR polyamide OR nylon OR polycarbonate OR polystyrene OR polyester OR polyimide OR PVC OR "poly(vinyl chloride)" OR thermoplastic OR thermoset OR silicone OR PMMA OR "poly(methyl methacrylate)" OR polylactide OR "poly(lactic acid)" OR "polyethylene terephthalate" OR "poly(ethylene terephthalate)" OR HDPE OR LDPE OR XLPE OR EPDM) AND ("chemical recycling" OR "chemically recyclable" OR upcycling OR depolymerization OR depolymerisation OR solvolysis OR glycolysis OR methanolysis OR aminolysis OR alcoholysis OR hydrogenolysis OR hydrocracking OR "catalytic pyrolysis" OR ((pyrolysis OR "catalytic cracking") AND ("plastic waste" OR "waste plastic" OR "waste plastics" OR "plastic wastes")) OR "monomer recovery" OR "closed-loop recycling") AND (degradation OR depolymerization OR depolymerisation OR cleavage OR scission OR decomposition OR deconstruction OR conversion OR breakdown OR hydrolysis OR pyrolysis OR solvolysis OR glycolysis OR methanolysis OR hydrogenolysis OR upcycling) NOT (((battery OR batteries OR "lithium-ion" OR "Li-ion") AND (electrolyte OR binder OR separator)) OR ((lignin OR lignocellulose OR lignocellulosic OR cellulose OR hemicellulose OR biomass OR chitin OR chitosan OR starch OR hyaluronic OR heparin OR alginate OR polysaccharide OR polysaccharides OR pectin OR actin OR microtubule OR microtubules OR tubulin OR DNA OR RNA OR protein) NOT (plastic OR plastics OR polyethylene OR polypropylene OR polystyrene OR polyolefin OR "polyethylene terephthalate" OR "poly(ethylene terephthalate)" OR PET OR polyester OR polyamide OR nylon OR polyurethane OR polycarbonate OR PVC OR epoxy OR thermoset OR vitrimer OR "poly(lactic acid)" OR polylactide)) OR (glycolysis AND (cancer OR tumor OR metabolic OR metabolism OR glucose OR mitochondrial)))
```

### battery
```
(("polymer electrolyte" OR "polymer electrolytes" OR "gel polymer" OR "solid polymer" OR "polymeric electrolyte" OR "polymer binder" OR "polymer binders" OR "polymeric binder" OR "polymer separator" OR "polymer separators" OR PEO OR "poly(ethylene oxide)" OR PVDF OR "polyvinylidene fluoride" OR "PVDF-HFP" OR polyacrylonitrile) AND (electrolyte OR binder OR separator)) AND (battery OR batteries OR "lithium-ion" OR "Li-ion" OR "lithium metal" OR "Li metal" OR "sodium-ion" OR "Na-ion" OR "zinc-ion" OR "Zn-ion" OR "lithium-sulfur" OR "Li-S" OR "potassium-ion") AND ("aging" OR "ageing" OR degradation OR decomposition OR failure OR "capacity fade" OR "capacity fading" OR "capacity decay" OR "capacity loss" OR "side reaction" OR "side reactions" OR "thermal runaway" OR "chain scission") NOT (("fuel cell" OR "fuel cells" OR electrolyzer OR electrolyser OR "water electrolysis" OR "water splitting" OR "chlor-alkali") NOT (battery OR batteries))
```

Local regex audit definitions: stage1_v2/terms.py (applied to title + reconstructed abstract where OpenAlex serves one).

## UPDATE (11:5x UTC+8): qualification rule changed
Server hits are NOT the qualifying pool (stemmed search leaks). Qualifying = local regex pass on the served title+abstract
(three classes + salience + no exclusion), records with no served abstract qualify only if the title alone passes.
Rules: local_filter_terms_v3.py (copy of stage1_v2/terms3.py); driver stage1_v2/stage1b.py; derived_records.jsonl = deduplicated inputs.
The q2ids files are retained only as a record of the earlier server-side definition.
