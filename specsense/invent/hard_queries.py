"""SpecSense-Hard: hand-written benchmark queries (not invented, not templated).

Written by hand on 2026-12-17 to test what the invented training data claims to teach, across all 35 industries.
Each query carries its industry and the phenomena it tests. Labels are produced by a two-model committee on the
Adaption Responses API and then reviewed by hand (specsense/invent/label.py, docs/general/02_invent_data_design.md).

tags: amb (a number whose spec depends on the product), impl (product implied), unit2 (two units of one quantity),
neg (negation), cue (only/original/approx/minimum...), colour (default vs non-default colour), cert (grade or
certification), app (application words), hing (Hinglish), deva (Devanagari), typo, title (seller title),
enq (enquiry with qty/city), head (product only), part (part or model number), range (range or bound), long (long tail)
"""
Q = [
    # electrical & power
    ("electrical & power", "3 phase wala 7.5kw 10hp motor chahiye 1440 rpm", "hing unit2"),
    ("electrical & power", "100 kva servo stabilizer oil cooled", ""),
    ("electrical & power", "4 core 16 sqmm armoured cable aluminium", ""),
    ("electrical & power", "32a 4 pole mcb c curve schneider", ""),
    ("electrical & power", "125 kva silent dg set cummins only", "cue"),
    ("electrical & power", "rccb 63a 30ma", ""),
    ("electrical & power", "11kv 500kva transformer", "long"),
    ("electrical & power", "Havells 1.5 sq mm FR PVC Insulated House Wire, 90 m, Red", "title colour"),
    ("electrical & power", "single phase motor for atta chakki 3hp", "app"),
    ("electrical & power", "changeover switch 100amp 4 pole", "typo"),
    # lighting
    ("lighting", "laal 9w led bulb b22", "hing colour"),
    ("lighting", "50w flood light ip66 cool white", ""),
    ("lighting", "street light 90 watt with pole", "long"),
    ("lighting", "warm white 2x2 panel light 36w", ""),
    ("lighting", "led tubelite 20w 4 feet", "typo"),
    # electronic components
    ("electronic components", "12v 10a smps metal body", ""),
    ("electronic components", "omron my2n relay 24vdc", "part"),
    ("electronic components", "delta plc dvp14ss2", "part impl"),
    ("electronic components", "1000uf 25v capacitor 100 pcs", "enq"),
    ("electronic components", "proximity sensor npn 8mm m12", ""),
    # test & measurement
    ("test & measurement", "fluke 17b+ multimeter", "part"),
    ("test & measurement", "pressure gauge 0-10 bar 4 inch dial glycerine filled", "range amb"),
    ("test & measurement", "platform weighing scale 300 kg 600x600", ""),
    ("test & measurement", "tds meter for ro", "app"),
    ("test & measurement", "clamp meter ac dc 1000a", ""),
    # pumps & valves
    ("pumps & valves", "1hp openwell pump approx 30m head", "cue amb"),
    ("pumps & valves", "v4 submersible 1.5 hp 20 stage", "impl"),
    ("pumps & valves", "pressure booster pump for 3 floor building", "app"),
    ("pumps & valves", "1 inch brass ball valve ISI", "cert"),
    ("pumps & valves", "solenoid valve 1/2 inch 24v dc normally closed", ""),
    ("pumps & valves", "butterfly valve 150nb pn16 ci body", "long"),
    ("pumps & valves", "monoblok pump 2hp 3 phse", "typo"),
    # pipes & fittings
    ("pipes & fittings", "gi pipe 2 inch medium class", ""),
    ("pipes & fittings", "upvc pipe 4 inch 6 kg/cm2", ""),
    ("pipes & fittings", "ss 316 pipe sch 40 1.5 inch seamless", "cert"),
    ("pipes & fittings", "hdpe pipe 110mm pn 6", ""),
    ("pipes & fittings", "cpvc elbow 3/4 astro", ""),
    # industrial machinery
    ("industrial machinery", "fully automatic paper plate machine 4 die", ""),
    ("industrial machinery", "screw air compressor 15hp 7.5 bar", "amb"),
    ("industrial machinery", "oil expeller 6 bolt", "long"),
    ("industrial machinery", "injection moulding machine 150 ton", "amb"),
    ("industrial machinery", "pouch packing machine for namkeen 1kg", "app"),
    ("industrial machinery", "atta chakki 2hp domestic", "hing"),
    # tools & hardware
    ("tools & hardware", "bosch gws 600 angle grinder 4 inch", "part"),
    ("tools & hardware", "arc welding machine 200a inverter", ""),
    ("tools & hardware", "ss 304 self tapping screw 8x1 inch", "cert"),
    ("tools & hardware", "cordless drill 18v 2 battery", "neg"),
    ("tools & hardware", "measuring tape 5 mtr stanley", ""),
    ("tools & hardware", "anchor fastener m12 x 100", "impl"),
    # building materials
    ("building materials", "53 grade opc cement ultratech 50 bags", "cert enq"),
    ("building materials", "fe 500d tmt bar 12mm", "cert impl"),
    ("building materials", "600x1200 glossy vitrified tiles", "impl"),
    ("building materials", "18mm bwp marine plywood", "cert"),
    ("building materials", "0.45 mm colour coated roofing sheet blue", "colour"),
    ("building materials", "fly ash bricks 9x4x3 in hyderabad", "enq"),
    # paints & adhesives
    ("paints & adhesives", "asian paints apex weatherproof 20 ltr white", "colour"),
    ("paints & adhesives", "red oxide primer 4 litre", ""),
    ("paints & adhesives", "fevicol sh 1kg", "part"),
    ("paints & adhesives", "epoxy floor coating anti static", "long"),
    # chemicals
    ("chemicals", "caustic soda flakes 99% 50 kg bag", ""),
    ("chemicals", "ipa 99.9% lab grade 2.5 l", "cert"),
    ("chemicals", "hydrochloric acid 33% commercial", ""),
    ("chemicals", "sodium hypochlorite 12% for water treatment", "app"),
    ("chemicals", "reactive dye red for cotton", "colour long"),
    # plastics & polymers
    ("plastics & polymers", "hdpe granules blow moulding grade", "cert"),
    ("plastics & polymers", "1000 ltr water tank sintex triple layer", ""),
    ("plastics & polymers", "black masterbatch for pipe", "colour app"),
    ("plastics & polymers", "plastic crate 20 kg capacity", "amb"),
    # metals
    ("metals", "ss 304 sheet 2mm 2b finish", "cert"),
    ("metals", "aluminium sheet 1mm 8x4", ""),
    ("metals", "ms angle 50x50x5", "impl"),
    ("metals", "copper wire 1.5 mm enamelled", ""),
    ("metals", "brass rod 12 mm hex", ""),
    # packaging
    ("packaging", "5 ply corrugated box 18x12x12", "amb"),
    ("packaging", "bopp tape 2 inch 65 mtr brown", "colour"),
    ("packaging", "stretch film 23 micron 500mm", ""),
    ("packaging", "stand up pouch with zipper 500g", "neg"),
    ("packaging", "bubble wrap roll 1 meter x 100 meter", ""),
    # textiles & yarn
    ("textiles & yarn", "100% cotton fabric 60 inch width 140 gsm", ""),
    ("textiles & yarn", "polyester yarn 150 denier", ""),
    ("textiles & yarn", "non woven fabric 70 gsm red", "colour neg"),
    ("textiles & yarn", "rayon printed fabric for kurti", "app"),
    ("textiles & yarn", "denim fabric 12 oz", ""),
    # apparel
    ("apparel", "mens round neck tshirt xl black cotton", "colour"),
    ("apparel", "school uniform shirt white size 32", "colour amb"),
    ("apparel", "rayon kurti for ladies wholesale 500 pcs", "enq"),
    ("apparel", "banarasi silk saree red", "colour"),
    ("apparel", "hoodie without zip oversized", "neg"),
    # footwear & bags
    ("footwear & bags", "safety shoes steel toe size 9 isi", "cert"),
    ("footwear & bags", "jute bag with handle 14x16", ""),
    ("footwear & bags", "school bag 35 litre waterproof", ""),
    ("footwear & bags", "ladies handbag pu leather", "long"),
    # agriculture
    ("agriculture", "neem coated urea 45 kg", ""),
    ("agriculture", "battery sprayer 16 litre 12v", ""),
    ("agriculture", "hybrid tomato seeds 10 gm", ""),
    ("agriculture", "drip irrigation kit for 1 acre", "app"),
    ("agriculture", "13.6-28 tractor tyre", "impl"),
    ("agriculture", "broiler starter feed 50kg", ""),
    ("agriculture", "pesticide for cotton bollworm", "app long"),
    # food & grocery wholesale
    ("food & grocery wholesale", "1121 basmati rice sella 25 kg", "impl"),
    ("food & grocery wholesale", "kaju w320 10 kg tin", "hing impl"),
    ("food & grocery wholesale", "cold pressed groundnut oil 15 litre", ""),
    ("food & grocery wholesale", "sugar free biscuits", "neg"),
    ("food & grocery wholesale", "haldi powder salem 3% curcumin", "hing"),
    ("food & grocery wholesale", "assam ctc tea 1 kg", ""),
    ("food & grocery wholesale", "desi cow ghee a2 1 litre", "long"),
    # medical supplies & devices
    ("medical supplies & devices", "powder free nitrile gloves medium 100 pcs", "neg"),
    ("medical supplies & devices", "omron hem 7120 bp machine", "part"),
    ("medical supplies & devices", "5 litre oxygen concentrator", ""),
    ("medical supplies & devices", "3 function manual hospital bed", ""),
    ("medical supplies & devices", "n95 mask isi marked 50 pcs", "cert enq"),
    ("medical supplies & devices", "folding wheelchair with commode", "long"),
    # pharma & nutraceuticals
    ("pharma & nutraceuticals", "paracetamol 650 mg tablet", ""),
    ("pharma & nutraceuticals", "whey protein 2 kg chocolate", ""),
    ("pharma & nutraceuticals", "hand sanitizer 70% alcohol 5 litre", ""),
    ("pharma & nutraceuticals", "ashwagandha churna 100g", "long"),
    # lab & scientific
    ("lab & scientific", "borosil beaker 250 ml", ""),
    ("lab & scientific", "binocular microscope led", ""),
    ("lab & scientific", "hot air oven 18x18x18 ss chamber", "impl"),
    ("lab & scientific", "micropipette 100-1000 ul variable", "range"),
    # automotive
    ("automotive", "185/65 r15", "impl"),
    ("automotive", "mrf zlx 100/90-17 tubeless", "impl part"),
    ("automotive", "exide 35ah car battery", ""),
    ("automotive", "castrol 20w40 engine oil 1 ltr", "impl"),
    ("automotive", "brake pad for swift dzire", "app"),
    ("automotive", "e rickshaw battery 120ah 4 pcs", "enq"),
    ("automotive", "isi helmet full face black", "cert colour"),
    # computers & it
    ("computers & it", "hp 88a toner", "impl part"),
    ("computers & it", "i5 12th gen 16gb 512gb laptop", "amb"),
    ("computers & it", "4mp ip camera hikvision", ""),
    ("computers & it", "1kva online ups", ""),
    ("computers & it", "1tb nvme ssd", "amb"),
    ("computers & it", "dell 24 inch monitor ips", ""),
    # mobiles & consumer electronics
    ("mobiles & consumer electronics", "8gb 128gb samsung phone", "amb"),
    ("mobiles & consumer electronics", "iphone 15 128gb blue", "part colour"),
    ("mobiles & consumer electronics", "power bank 20000mah fast charging", ""),
    ("mobiles & consumer electronics", "above 5000 mah phone under 15000", "range cue"),
    ("mobiles & consumer electronics", "43 inch smart led tv 4k", ""),
    ("mobiles & consumer electronics", "boat earbuds black", "colour"),
    # home appliances
    ("home appliances", "1.5 ton 5 star inverter split ac", "amb"),
    ("home appliances", "double door fridge 340 l", ""),
    ("home appliances", "7 kg front load washing machine", "amb"),
    ("home appliances", "ro uv uf water purifier 10 litre", ""),
    ("home appliances", "15 ltr geyser 5 star", ""),
    ("home appliances", "mixer grinder 750 watt 3 jar", ""),
    ("home appliances", "1200 mm ceiling fan brown", "colour amb"),
    # kitchen & commercial kitchen
    ("kitchen & commercial kitchen", "3 burner gas stove glass top", ""),
    ("kitchen & commercial kitchen", "pressure cooker 5 litre hawkins", ""),
    ("kitchen & commercial kitchen", "commercial tandoor ss gas", ""),
    ("kitchen & commercial kitchen", "automatic chapati making machine 1000 per hour", "long"),
    # furniture & office
    ("furniture & office", "mesh office chair with headrest", ""),
    ("furniture & office", "godrej steel almirah 4 shelf", ""),
    ("furniture & office", "plastic chair without arms 50 pcs", "neg enq"),
    ("furniture & office", "l shape office workstation 4 seater", "long"),
    # safety & security
    ("safety & security", "abc fire extinguisher 6 kg isi", "cert"),
    ("safety & security", "full body safety harness double lanyard", ""),
    ("safety & security", "digital door lock with fingerprint", ""),
    ("safety & security", "reflective jacket orange 100 pcs", "colour enq"),
    # solar & energy
    ("solar & energy", "540w mono perc solar panel", ""),
    ("solar & energy", "5kw on grid solar inverter", ""),
    ("solar & energy", "150ah tubular battery luminous", ""),
    ("solar & energy", "200 lpd solar water heater", "impl"),
    ("solar & energy", "48v 100ah lithium battery", ""),
    # hvac & refrigeration
    ("hvac & refrigeration", "100 tr cooling tower frp", "impl"),
    ("hvac & refrigeration", "24 inch exhaust fan 1400 rpm", ""),
    ("hvac & refrigeration", "deep freezer 300 litre double door", ""),
    ("hvac & refrigeration", "cold room for potato storage", "app long"),
    # beauty & personal care
    ("beauty & personal care", "anti dandruff shampoo 1 litre", ""),
    ("beauty & personal care", "herbal face wash for oily skin", "app"),
    ("beauty & personal care", "coconut hair oil 500 ml", ""),
    ("beauty & personal care", "perfume 100ml long lasting for men", ""),
    # home decor, gifts & jewellery
    ("home decor, gifts & jewellery", "oxidised jhumka earrings", "hing"),
    ("home decor, gifts & jewellery", "brass ganesh idol 6 inch", ""),
    ("home decor, gifts & jewellery", "corporate gift set with diary and pen", "long"),
    ("home decor, gifts & jewellery", "blackout curtains 7 feet", ""),
    # stationery & printing
    ("stationery & printing", "a4 paper 75 gsm jk", ""),
    ("stationery & printing", "visiting card printing 1000 pcs", "enq"),
    ("stationery & printing", "flex banner printing 10x4", ""),
    ("stationery & printing", "kraft paper bag with handle", ""),
    # sports, fitness & toys
    ("sports, fitness & toys", "motorised treadmill 2hp", ""),
    ("sports, fitness & toys", "english willow cricket bat size 6", ""),
    ("sports, fitness & toys", "yoga mat 6mm", ""),
    ("sports, fitness & toys", "kids battery operated car", ""),
    # Devanagari and mixed
    ("electrical & power", "5 एचपी मोटर तीन फेज", "deva"),
    ("lighting", "लाल एलईडी बल्ब 9 वाट", "deva colour"),
    ("agriculture", "धान के बीज 10 किलो", "deva"),
    ("food & grocery wholesale", "सरसों का तेल 15 लीटर", "deva"),
    # head terms (product only)
    ("hvac & refrigeration", "chiller", "head"),
    ("pumps & valves", "cooler pump", "head"),
    ("packaging", "carton box", "head"),
    ("medical supplies & devices", "pulse oximeter", "head"),
    ("industrial machinery", "ro plant", "head"),
]
