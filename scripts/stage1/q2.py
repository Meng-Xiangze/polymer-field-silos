"""Refined, authoritative server-side definitions (all three classes AND exclusions), v2 stage 1."""
from q import POLY, PA_AGE, CR_CTX, CR_DEG, BA_COMP, BA_AGE, BASE
PA_CTX = ('(UV OR ultraviolet OR sunlight OR solar OR light OR xenon OR outdoor OR natural OR accelerated OR artificial OR thermal '
          'OR heat OR temperature OR oxidation OR oxidative OR oxygen OR ozone OR humidity OR moisture OR water OR seawater OR hygrothermal '
          'OR radiation OR irradiation OR gamma OR service OR durability OR lifetime OR "long-term" OR stabilizer OR stabilization '
          'OR antioxidant OR weather OR environmental OR environment)')
PA_EXCL = (f'({CR_CTX[1:-1]} OR battery OR batteries OR "lithium-ion" OR "fuel cell" OR "fuel cells" OR electrolyzer OR supercapacitor '
           'OR "drug delivery" OR "drug release" OR "controlled release" OR "in vivo" OR "tissue engineering" OR scaffold OR patients OR clinical '
           'OR elderly OR "age-related" OR senescence OR cancer OR tumor OR mice OR rats OR photocatalytic OR photocatalysis OR photocatalyst '
           'OR "methylene blue" OR rhodamine OR "methyl orange" OR tetracycline OR asphalt OR bitumen OR bituminous OR wine OR beer OR cheese OR meat '
           'OR ((microplastic OR microplastics OR nanoplastic OR nanoplastics) AND (toxicity OR ecotoxicity OR adsorption OR sorption OR organisms '
           'OR zebrafish OR algae OR daphnia OR soil OR sediment OR pollutant OR pollutants OR "heavy metal" OR "heavy metals" OR antibiotic OR antibiotics)))')
SYNTH = ('(plastic OR plastics OR polyethylene OR polypropylene OR polystyrene OR polyolefin OR "polyethylene terephthalate" '
         'OR "poly(ethylene terephthalate)" OR PET OR polyester OR polyamide OR nylon OR polyurethane OR polycarbonate OR PVC OR epoxy '
         'OR thermoset OR vitrimer OR "poly(lactic acid)" OR polylactide)')
BIO = ('(lignin OR lignocellulose OR lignocellulosic OR cellulose OR hemicellulose OR biomass OR chitin OR chitosan OR starch OR hyaluronic '
       'OR heparin OR alginate OR polysaccharide OR polysaccharides OR pectin OR actin OR microtubule OR microtubules OR tubulin OR DNA OR RNA OR protein)')
CR_EXCL = (f'(((battery OR batteries OR "lithium-ion" OR "Li-ion") AND (electrolyte OR binder OR separator)) '
           f'OR ({BIO} NOT {SYNTH}) '
           'OR (glycolysis AND (cancer OR tumor OR metabolic OR metabolism OR glucose OR mitochondrial)))')
BA_CTX = ('(battery OR batteries OR "lithium-ion" OR "Li-ion" OR "lithium metal" OR "Li metal" OR "sodium-ion" OR "Na-ion" OR "zinc-ion" '
          'OR "Zn-ion" OR "lithium-sulfur" OR "Li-S" OR "potassium-ion")')
BA_EXCL = ('(("fuel cell" OR "fuel cells" OR electrolyzer OR electrolyser OR "water electrolysis" OR "water splitting" OR "chlor-alkali") '
           'NOT (battery OR batteries))')
Q2 = {
 'aging': f'{POLY} AND {PA_AGE} AND {PA_CTX} NOT {PA_EXCL}',
 'catalytic': f'{POLY} AND {CR_CTX} AND {CR_DEG} NOT {CR_EXCL}',
 'battery': f'{BA_COMP} AND {BA_CTX} AND {BA_AGE} NOT {BA_EXCL}',
}
