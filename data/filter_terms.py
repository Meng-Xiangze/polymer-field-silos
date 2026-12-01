"""Stage-1 v2 (v4 rules = v3 plus a stricter Battery aging rule: the polymer battery component must be named in the title). Local qualification on served title+abstract; identical logic shape for all three communities:
qualify = class a (material) AND class b (community context) AND class c (aging/degradation) AND no shared exclusion AND no community exclusion."""
import re
I=re.I
# ---- (a) polymer material cue ----
POLY_WORD = re.compile(r"\b(?:polymers?|polymeric|co-?polymers?|homopolymers?|plastics?|bioplastics?|elastomers?|elastomeric|"
  r"thermoplastics?|thermosets?|thermosetting|vitrimers?|polyethylenes?|polypropylenes?|polystyrenes?|polyurethanes?|polyolefins?|"
  r"polyamides?|nylons?|polycarbonates?|polyesters?|polyimides?|polyvinyl\w*|poly\s?\((?:ethylene|propylene|styrene|vinyl\w*|lactic|lactide|"
  r"methyl|butylene|ethylene|carbonate|ether|ester|amide|imide|urethane|acryl\w*|dimethylsiloxane|vinylidene|caprolactone|hydroxy\w*|ε-caprolactone)\w*|"
  r"polylactide|polysiloxanes?|polyacryl\w*|polyacrylonitrile|polyketones?|polyethers?|polysulfones?|polyoxymethylene|polyisoprene|"
  r"polybutadiene|epoxy|epoxies|silicone rubbers?|silicones?|natural rubbers?|synthetic rubbers?|rubbers?|resins?)\b", I)
ACR = re.compile(r"\b(PE|PP|PS|PU|ABS|PA|PA6|PA66|PET|PLA|PMMA|PVC|LDPE|HDPE|LLDPE|UHMWPE|XLPE|EPDM|NBR|SBR|SBS|PBAT|PBS|PHA|PHB|PEEK|PTFE|PDMS|PBT|PEF|PEO|PAN|PVA|PVDF|PCL|POM|EVA|TPU)\b")  # case-sensitive
RUBBER_AGRI = re.compile(r"(rubber (?:trees?|plantations?|clones?|seedlings?|leaves|yield|cultivation|farm\w*)|hevea|latex yield|tapping panel|rubber-based agroforestry)", I)
PLASTIC_ADJ = re.compile(r"\bplastic (?:responses?|changes?|deformation|zones?|strains?|flow|hinges?|surgery|surgeons?|behaviou?r|traits?|phenotypes?|regions?|collapse|work|yield|limit|dissipation)", I)
def poly_cue(t):
    t2=PLASTIC_ADJ.sub(' ', t)
    words=[m.group(0).lower() for m in POLY_WORD.finditer(t2)]
    if RUBBER_AGRI.search(t): words=[w for w in words if not w.startswith('rubber')]
    words=[w for w in words if not w.startswith('resin')]  # 'resin' only counts with another cue (ion-exchange resins etc.)
    acr={m.group(0) for m in ACR.finditer(t)}
    return bool(words) or len(acr)>=2
# ---- Polymer aging ----
PA_AGE = re.compile(r"(\baging\b|\bageing\b|\b(?:uv|photo|thermal(?:ly)?|heat|artificially|naturally|hygrothermally|oxidatively|thermo-?oxidatively|radiation|gamma)[- ]aged\b|"
  r"\baged (?:samples?|specimens?|films?|polymers?|plastics?|materials?|cables?|insulation|rubbers?|composites?)\b|"
  r"weathering|weathered|photo-?oxidat\w*|thermo-?oxidat\w*|thermal[- ]oxidat\w*|oxidative degradation|"
  r"photo-?degrad(?!ab)\w*|\buv[- ]degrad\w*|hygrothermal|embrittle\w*|carbonyl index|service[- ]life|lifetime prediction)", I)
PA_CTX = re.compile(r"(\buv\b|ultraviolet|sunlight|solar|xenon|outdoor|accelerated|thermal|\bheat|temperature|oxidati\w*|oxygen|ozone|humid\w*|"
  r"moisture|water|seawater|hygrothermal|radiation|irradiat\w*|gamma|in-service|service[- ]life|durab\w*|lifetime|long-term|stabili[sz]\w*|"
  r"antioxidant|weather\w*|photo-?oxidat\w*|photo-?degrad(?!ab)\w*)", I)
# ---- Chemical recycling ----
CR_CTX = re.compile(r"(chemical(?:ly)?[- ]recycl\w*|chemically recyclable|\bupcycl(?!ability)\w*|depolymeri[sz]\w*|solvolysis|glycolysis|"
  r"methanolysis|aminolysis|ammonolysis|alcoholysis|hydrogenolysis|hydrocracking|chemolysis|catalytic pyrolysis|"
  r"(?:pyrolysis|(?:catalytic|thermal|steam) cracking)\b[^.]{0,80}\b(?:plastic|polymer|polyolefin|polyethylene|polypropylene|polystyrene)|"
  r"(?:plastic|polyolefin|polyethylene|polypropylene|polystyrene)s?\b[^.]{0,60}\b(?:pyrolysis|(?:catalytic|thermal|steam) cracking)|"
  r"monomer recovery|closed-loop recycl\w*|plastics? (?:waste )?(?:to|into) (?:fuels?|chemicals?|monomers?|value-added))", I)
CR_DEG = re.compile(r"(degrad(?!ab)\w*|depolymeri[sz]\w*|cleav\w*|scission|decompos\w*|deconstruct\w*|conver\w*|breakdown|hydroly\w*|"
  r"pyroly\w*|solvoly\w*|glycoly\w*|methanoly\w*|aminoly\w*|alcoholy\w*|hydrogenoly\w*|crack\w*|upcycl\w*)", I)
# ---- Battery aging ----
BA_COMP_PHRASE = re.compile(r"(polymer(?:ic)? electrolytes?|gel polymer electrolytes?|solid polymer electrolytes?|polymer(?:ic)? binders?|"
  r"polymer(?:ic)? separators?|polymer-based (?:electrolyte|binder|separator)s?|poly\s?\(ethylene oxide\)|polyvinylidene fluoride|"
  r"poly\s?\(vinylidene fluoride|polyacrylonitrile|polyolefin separators?)", I)
BA_ACR = re.compile(r"\b(PEO|PVDF|PVDF-HFP|PAN|PP|PE|PI|CMC|SBR|PAA)\b")
BA_ROLE = re.compile(r"\b(electrolytes?|binders?|separators?)\b", I)
BA_CTX = re.compile(r"(batter(?:y|ies)|lithium[- ]ion|\bli[- ]ion|lithium[- ]metal|\bli[- ]metal|sodium[- ]ion|\bna[- ]ion|zinc[- ]ion|\bzn[- ]ion|"
  r"lithium[- ]sulfur|\bli[- ]s\b|potassium[- ]ion|solid-state batter)", I)
BA_AGE = re.compile(r"(\baging\b|\bageing\b|degrad(?!ab)\w*|decompos\w*|failures?\b|capacity (?:fad\w*|decay|loss)|side[- ]reactions?|"
  r"thermal runaway|chain scission)", I)
def ba_comp(t):
    if BA_COMP_PHRASE.search(t): return True
    return bool(BA_ACR.search(t) and BA_ROLE.search(t) and POLY_WORD.search(t))

# ---- v4 Battery aging rule (adopted 2026-12-01): polymer battery component named in the TITLE ----
BA_COMP_TITLE = re.compile(BA_COMP_PHRASE.pattern + r"|\b(?:binders?|separators?|PEO|PVD[Ff]|PTFE|PAN|gel(?:[- ]polymer)? electrolytes?|polymers?|polymeric|poly\s?\(|poly[a-z]+)\b", I)
BA_SPAN = re.compile(r"sulfuri[sz]ed polyacrylonitrile|\bSPAN\b", I)
# ---- Shared exclusions (identical for all three) ----
SHARED = {
 'biomedical_human': re.compile(r"\b(drug delivery|drug release|controlled release|in vivo|tissue engineering|scaffolds?|cell viability|nanomedicine|"
   r"wound (?:healing|dressings?|care)|patients?|clinical|nurs(?:e|es|ing)|hospitals?|catheters?|elderly|older adults|age-related|senescen\w*|alzheimer\w*|mice|rats?|"
   r"skin aging|facial|maxillofacial|photoaging of (?:the )?skin|cosmetics?|anti-?aging (?:purposes?|effects?|activity|agents? for skin)|leaf extracts?|plant extracts?|phytochemical\w*|drosophila|fitness costs?|lifespan|longevity|"
   r"prosthe\w*|animal feed\w*|feeding|cancer|tumou?rs?|dental|dentistry|dentures?|orthodontic|teeth|tooth|bones?|implant\w*|biocompatib\w*)\b", I),
 'agriculture': re.compile(r"\b(seed coatings?|seeds?|crop yields?|crops?|plantations?|fertili[sz]\w*|postharvest|fruits?|vegetables?|"
   r"rubber trees?|hevea|agroforestry|irrigation)\b", I),
 'metal_alloy_aging': re.compile(r"(precipitation[- ]harden\w*|age[- ]harden\w*|\bT6\b|solution treatment|aging treatment|artificial ageing of al|"
   r"(?:alumin(?:i)?um|magnesium|titanium|nickel|copper|zinc|al|mg|ti|ni|cu)[- ]based alloys?|(?:alumin(?:i)?um|magnesium|titanium|nickel|copper|high-entropy|shape memory|al|mg|ti|ni|cu)\s+alloys?|"
   r"\balumin(?:i)?um\b(?! hydroxide| trihydrate| oxide| foil)|alsi\w+|superalloy|\bsteels?\b|martensit\w*|austenit\w*|intermetallic|precipitates)", I),
 'cement_construction': re.compile(r"\b(cement\w*|concrete|mortars?|asphalt|bitumen|bituminous|masonry|bricks?|earthen|clay plaster|pavements?|ceramics?\b|kaolin|building envelopes?|wall systems?|airtightness|siltstone|sandstones?|mudstone|rocks?|rock mass|geotechnical|tunnels?|soil mechanics|landslides?)", I),
 'heritage_stone': re.compile(r"(cultural heritage|heritage|stone conservation|sandstone|limestone|marble|monuments?|historic(?:al)? buildings?|archaeolog\w*|museum|paintings?\b)", I),
 'electronics_rf': re.compile(r"(antennas?\b|perovskite|organic solar cells?|polymer solar cells?|\bOLEDs?\b|light-emitting diodes?|transistors?|photodetectors?)", I),
 'remote_sensing': re.compile(r"(remote sensing|satellite|land cover|land use|mapping of)", I),
 'photocatalysis_water_treatment': re.compile(r"(photocataly\w*|g-C3N4|carbon nitride|pesticides?|sulfa\w+|methylene blue|rhodamine|methyl orange|dye degradation|tetracycline|organic pollutants?|photo-?degradation of (?:formaldehyde|\w+ dyes?|dyes?|antibiotics?|pharmaceutic\w*|pollutants?|drugs?|pesticides?|VOCs?|organic compounds?)|desalination|solar evaporat\w*|evaporators?\b|wastewater treatment)", I),
 'organic_photochem_h2': re.compile(r"(o-nitrobenzyl|photosensiti[sz]ers?|boronic acids?|photolabile|photocleavable|photoremovable|protecting groups?|borohydride|ammonia borane|hydrogen generation)", I),
 'solution_sol_aging': re.compile(r"((?:solution|sol|precursor|suspension|gel|slurry|dope)s? (?:aging|ageing)|(?:aging|ageing) (?:time|period)s? of (?:the )?(?:[\w-]+ ){0,3}(?:solutions?|sols?|precursors?|suspensions?|slurr(?:y|ies)|dopes?))", I),
 'food_beverage': re.compile(r"\b(wines?|whisk(?:e)?y|beers?|cheeses?|meat|spirits|coffee|tea)\b", I),
 'biology_molecular': re.compile(r"(\bactin\b|microtubul\w*|tubulin|cytoskelet\w*|chromatin|\bDNA\b|\bRNA\b|gene expression|protein aggregat\w*|amyloid)", I),
}
# ---- Community exclusions ----
EX_BATT_FC = re.compile(r"(batter(?:y|ies)|lithium[- ]ion|\bli[- ]ion|fuel cells?|electroly[sz]er|electrolysis|supercapacitor)", I)
EX_MICRO = re.compile(r"(microplastics?|nanoplastics?)", I)
EX_TOX = re.compile(r"(toxic\w*|contaminants?|remediation|fenton|plastisphere|wastewater|cytotox\w*|intestin\w*|\bgut\b|oxidative stress|barrier damage|exposure to|ecotox\w*|adsor\w*|sorption|organisms?|zebrafish|algae|daphnia|bioaccum\w*|soil|sediment|pollutants?|heavy metals?|antibiotics?|earthworm|phytoplankton|ingestion)", I)
EX_PHOTOCAT = re.compile(r"(photocataly\w*|diesel|oil spills?|methylene blue|rhodamine|methyl orange|dye degradation|tetracycline|organic pollutants?)", I)
EX_BIOPOLY = re.compile(r"(lignin|lignocellul\w*|cellulose|hemicellul\w*|biomass|chitin|chitosan|starch|hyaluron\w*|heparin|alginate|polysaccharides?|pectin|protein)", I)
SYNTH = re.compile(r"(plastics?|polyethylene|polypropylene|polystyrene|polyolefin|\bPET\b|polyester|polyamide|nylon|polyurethane|polycarbonate|"
  r"\bPVC\b|epoxy|thermoset|vitrimer|poly\s?\((?:ethylene|propylene|styrene|lactic|methyl|vinyl|butylene|carbonate))", I)
EX_GLYCO = re.compile(r"(cancer|tumou?r|metabol\w*|glucose|mitochond\w*)", I)
EX_FC_ONLY = re.compile(r"(fuel cells?|electroly[sz]ers?|water electrolysis|water splitting|chlor-alkali|membrane electrolysis)", I)

def _score(rx, title, abstract):
    return 2*len(rx.findall(title)) + len(rx.findall(abstract))
POLY_ANY = re.compile(POLY_WORD.pattern+"|"+ACR.pattern[2:-2].join([r"\b(?:",r")\b"]) if False else POLY_WORD.pattern, I)
BA_COMP_ANY = re.compile(BA_COMP_PHRASE.pattern+r"|\b(?:binders?|separators?)\b", I)
DEF_MIN_ABS = 3  # defining class (aging term / recycling term / battery-aging term): in title or >=3 abstract mentions
MIN_SCORE = 2   # salience: each class must appear in the title (counts 2) or at least twice in the abstract
def classes(t, title=None, abstract=None):
    if title is None: title, abstract = t, ''
    a = poly_cue(t) and _score(POLY_WORD, title, abstract) >= MIN_SCORE
    S=lambda rx: _score(rx, title, abstract) >= MIN_SCORE
    D=lambda rx: bool(rx.search(title)) or len(rx.findall(abstract)) >= DEF_MIN_ABS   # community-defining class
    return ({'a':a,'b':S(PA_CTX),'c':D(PA_AGE)},
            {'a':a,'b':D(CR_CTX),'c':S(CR_DEG)},
            {'a':ba_comp(t) and S(BA_COMP_ANY),'b':S(BA_CTX),'c':D(BA_AGE)})
def shared_excl(t): return [k for k,r in SHARED.items() if r.search(t)]
PHYS_AGING = re.compile(r"(physical (?:aging|ageing)|hollow fib(?:er|re) membranes?|thermo-?oxidatively crosslinked|glass[- ]formers?|glass-forming|thermal quench\w*|polymer glass(?:es)?|non-equilibrium glass\w*|enthalpy (?:relaxation|recovery)|structural relaxation|gas separation membranes?|glassy polymer membranes?)", I)
MP_ANALYTICS = re.compile(r"(misidentif\w*|screening of polymer types?|polymer type identification|beach(?:es)?\b|identification of (?:\w+ )?(?:micro|nano)plastics?|(?:micro|nano)plastics? (?:identification|analysis|detection|quantification|characteri[sz]ation methods?)|spectral librar\w*)", I)
PROCESSING = re.compile(r"(3D[- ]print\w*|additive(?:ly)? manufactur\w*|processing parameters|printing parameters|fused (?:deposition|filament))", I)
BIO_ROUTE = re.compile(r"(enzym\w*|PETase|cutinase|hydrolases?|engineered (?:strains?|bacteria|microbes?|\w+ sp\.)|microorganisms?|microb\w*|bacteri\w*|fung(?:i|al|us)|biodegrad\w*|biocataly\w*|whole-cell|halomonas|pseudomonas|ideonella|yarrowia|consorti\w*|bio-?upcycl\w*|biological upcycl\w*|biotechnolog\w*|ferment\w*)", I)
def excl(f,t,title=''):
    r=shared_excl(t)
    if f=='aging':
        if CR_CTX.search(t): r.append('recycling_intent')
        if EX_BATT_FC.search(t): r.append('battery_fuelcell')
        if EX_MICRO.search(t) and EX_TOX.search(t): r.append('microplastic_env_toxicity')
        if re.search(r"(diesel|oil spills?)",t,I): r.append('oil_pollutant')
        if re.search(r'direct air capture|CO2 capture|carbon capture|amine sorbents?', t, I): r.append('co2_capture')
        if re.search(r'ablat\w*|thermal protection', t, I): r.append('ablation_thermal_protection')
        if PHYS_AGING.search(title) or len(PHYS_AGING.findall(t))>=2: r.append('physical_aging')
        if MP_ANALYTICS.search(t): r.append('microplastic_analytics')
        if PROCESSING.search(title) and not PA_AGE.search(title): r.append('processing_without_aging_title')
    elif f=='catalytic':
        if BA_CTX.search(t) and ba_comp(t): r.append('battery_component')
        if EX_BIOPOLY.search(t) and not SYNTH.search(t): r.append('biopolymer_only')
        if re.search(r'glycolysis',t,I) and EX_GLYCO.search(t): r.append('biological_glycolysis')
        if EX_BIOPOLY.search(title) and not SYNTH.search(title): r.append('biopolymer_substrate_title')
        if re.search(r'self-immolative|triggered depolymeri|demicelli', t, I): r.append('self_immolative')
        if BIO_ROUTE.search(title) or len(BIO_ROUTE.findall(t))>=2: r.append('biological_enzymatic_route')
        if re.search(r'(lignin|cellulose|biomass)\W+(?:\w+\W+){0,3}(?:depolymeri|oil)|depolymeri[sz]ed lignin',t,I): r.append('biopolymer_feedstock')
    elif f=='battery':
        if EX_FC_ONLY.search(t) and not re.search(r"batter(?:y|ies)", t, I): r.append('fuelcell_electrolyzer')
        if re.search(r"(battery recycling|recycling of (?:spent|end-of-life|waste) (?:lithium|batter)|spent (?:lithium-ion )?batter|end-of-life (?:lithium-ion )?batter)", t, I): r.append('battery_recycling')
        if not BA_COMP_TITLE.search(title): r.append('no_polymer_component_in_title')
        if BA_SPAN.search(title): r.append('pan_active_material_title')
        if re.search(r"capacitors?", title, I) and not re.search(r"batter", title, I): r.append('capacitor_only_title')
    return r
