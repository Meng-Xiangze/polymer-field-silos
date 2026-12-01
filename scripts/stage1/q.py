POLY = ('(polymer OR polymers OR polymeric OR plastic OR plastics OR elastomer OR rubber OR polyethylene OR polypropylene OR polyurethane '
        'OR polyolefin OR epoxy OR polyamide OR nylon OR polycarbonate OR polystyrene OR polyester OR polyimide '
        'OR PVC OR "poly(vinyl chloride)" OR thermoplastic OR thermoset OR silicone OR PMMA OR "poly(methyl methacrylate)" OR polylactide OR "poly(lactic acid)" OR "polyethylene terephthalate" OR "poly(ethylene terephthalate)" OR HDPE OR LDPE OR XLPE OR EPDM)')
PA_AGE = ('("aging" OR "ageing" OR "weathering" OR "weathered" OR "photo-oxidation" OR photooxidation OR "photo-oxidative" '
          'OR "thermo-oxidative" OR "thermo-oxidation" OR thermooxidative OR "thermal-oxidative" OR "thermal oxidative" '
          'OR "oxidative degradation" OR photodegradation OR "photo-degradation" OR "UV degradation" OR hygrothermal '
          'OR embrittlement OR "carbonyl index" OR "service life" OR "lifetime prediction")')
CR_CTX = ('("chemical recycling" OR "chemically recyclable" OR upcycling OR depolymerization OR depolymerisation OR solvolysis '
          'OR glycolysis OR methanolysis OR aminolysis OR alcoholysis OR hydrogenolysis OR hydrocracking OR "catalytic pyrolysis" '
          'OR ((pyrolysis OR "catalytic cracking") AND ("plastic waste" OR "waste plastic" OR "waste plastics" OR "plastic wastes")) '
          'OR "monomer recovery" OR "closed-loop recycling")')
BA_COMP = ('(("polymer electrolyte" OR "polymer electrolytes" OR "gel polymer" OR "solid polymer" OR "polymeric electrolyte" '
           'OR "polymer binder" OR "polymer binders" OR "polymeric binder" OR "polymer separator" OR "polymer separators" '
           'OR PEO OR "poly(ethylene oxide)" OR PVDF OR "polyvinylidene fluoride" OR "PVDF-HFP" OR polyacrylonitrile) '
           'AND (electrolyte OR binder OR separator))')
BA_CTX = ('(battery OR batteries OR "lithium-ion" OR "Li-ion" OR "lithium metal" OR "sodium-ion" OR "zinc-ion" OR "lithium-sulfur" OR "solid-state")')
BA_AGE = ('("aging" OR "ageing" OR degradation OR decomposition OR failure OR "capacity fade" OR "capacity fading" OR "capacity decay" '
          'OR "capacity loss" OR "side reaction" OR "side reactions" OR "thermal runaway" OR "chain scission")')
CR_DEG = ('(degradation OR depolymerization OR depolymerisation OR cleavage OR scission OR decomposition OR deconstruction '
          'OR conversion OR breakdown OR hydrolysis OR pyrolysis OR solvolysis OR glycolysis OR methanolysis OR hydrogenolysis OR upcycling)')
Q = {
 'aging': f'{POLY} AND {PA_AGE}',
 'catalytic': f'{POLY} AND {CR_CTX} AND {CR_DEG}',
 'battery': f'{BA_COMP} AND {BA_CTX} AND {BA_AGE}',
}
BASE = 'publication_year:2020-2026,type:article|review,language:en'
