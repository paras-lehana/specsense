"""SpecSense v2 data design: what we ask Adaption's Invent a Dataset to generate, and the shared labelling policy.

The design (why each part exists) is written up in docs/general/02_invent_data_design.md (private) and summarised in
README "Data". In short, the invented data is planned along six dimensions so the model learns skills, not a list of
products:

  1. industry     35 marketplace verticals, each with leaf categories (INDUSTRIES below)
  2. query style  how buyers actually type: head term, specs, implicit product, part numbers, enquiry sentences,
                  seller titles, Hinglish, typos, ranges and cue words (STYLES)
  3. spec count   0 to 6 specs, so the model learns restraint as well as extraction
  4. language     English, Hinglish (Hindi in Latin script), a little Devanagari
  5. difficulty   ambiguous numbers, implied products, multi-unit values, negation, cue words (PHENOMENA)
  6. register     B2B (bulk, supplier, city) and B2C (consumer brand, budget)

Every generated row carries a `_meta` object (industry, style, difficulty, lang) inside its completion; the pipeline
strips it before training and keeps it for per-slice evaluation.
"""
from __future__ import annotations

SCHEMA_AND_POLICY = """COMPLETION = ONE minified JSON object, no code fences, no prose:
{"product": "<generic product name the buyer wants: lowercase, singular, never a brand or a spec>", "category": "<Top category > Leaf category>", "specs": [{"rank": 1, "key": "<canonical spec name>", "value": "<normalised value>", "match": "must|near|prefer", "also_called": ["<other names sellers use for this spec, most common first, max 3>"]}], "qty": "<only if an order quantity is stated>", "city": "<only if a city or place is stated>", "_meta": {"industry": "<industry>", "style": "<style>", "difficulty": "easy|medium|hard", "lang": "en|hinglish|hi"}}

Labelling rules (follow exactly):
1. Extract ONLY what the query states. Never invent specs, values, brands or model numbers. A query with no specs has "specs": []. Words that name the kind of product stay in product ("submersible pump", "led bulb"); properties a seller lists as specs become specs ("cotton t shirt" -> product "t-shirt", spec fabric "Cotton").
2. match = how unwilling the buyer is to accept a different value:
   must  = it decides fit, identity or compliance: voltage, phase, size, dimensions, bore, thread, ratio, frame, poles, mounting, material or grade of construction (SS 304, 316), industrial capacity (HP, kW, kVA, ton, head, Ah), model or part number, RAM/storage, apparel size, certification asked for (ISI, BIS, FDA), purity, any colour that is not the product's default colour, consumer brand the buyer typed on purpose (phones, laptops, appliances, cosmetics, vehicles).
   near  = a close value is acceptable: consumer wattage, star/efficiency rating, GSM, thickness tolerance, battery mAh, values written with approx/around/or above/minimum/upto/below.
   prefer = nice to have: industrial or commodity brands, default colours, pack size, warranty, finish details, packaging type.
   Words "only", "original", "genuine", "exactly", "must be" make that spec must.
3. Order specs must first, then near, then prefer; inside a tier put the spec that most decides fit first. Ranks 1, 2, 3 ... no gaps.
4. key = ONE canonical, lowercase, human-readable spec name, the one most sellers in that category use ("power" not "hp"; "speed" not "rpm"; "colour" not "color"; "brand" not "make"; "model number"; "material"; "size"; "capacity"; "grade"). Context decides the name: on a phone "8gb" is "ram" and "128gb" is "internal storage"; on an AC "1.5 ton" is "capacity"; on a pump "40m" is "head"; on a bulb "9w" is "wattage"; on a light "warm white", "cool white" or "6500k" is "colour temperature" while a coloured light (red, blue) is "colour". also_called lists the other names for the SAME spec.
5. Normalise values with units and title case: "5hp" -> "5 HP", "3.7kw" -> "3.7 kW", "1440rpm" -> "1440 RPM", "415v" -> "415 V", "3 phase" -> "Three Phase", "ss304" -> "SS 304", "1.5ton" -> "1.5 Ton", "75gsm" -> "75 GSM". Keep model and part numbers as written, upper case. Two units of one quantity are ONE spec: "7.5kw 10hp" -> "7.5 kW (10 HP)". Ranges and bounds keep their words: "10-15 hp" -> "10-15 HP", "above 5000 mah" -> "5000 mAh or above".
6. Hindi or Hinglish words (chahiye, wala, ka, ki, sasta, achha, chahie, dena) are not specs; translate colour and material words to English (laal -> Red, peetal -> Brass). Price or budget words are not specs.
7. qty = how much the buyer wants to buy: a count ("100 pcs", "50 bags", "4 pcs") or an amount with buying words ("need 500 kg", "2 ton chahiye", "1000 litre per month"). A weight or volume that describes the pack the product is sold in ("rice 25 kg", "oil 15 litre", "churna 100g", "50 kg bag", "1 ltr bottle") is the spec "pack size" (prefer), not qty. Never invent a qty ("1 kit") the query does not state. city = a city, state or place name only. qty and city are not specs."""

INDUSTRIES = {
    "electrical & power": "induction motor, single phase motor, distribution transformer, servo stabilizer, mcb, rccb, house wire, armoured cable, distribution board, silent dg set, changeover switch, capacitor bank, earthing electrode, cable lug, motor starter",
    "lighting": "led bulb, led tube light, flood light, street light, panel light, emergency light, high bay light, led strip light, garden bollard light, decorative jhoomar, solar lamp, led driver, track light",
    "electronic components": "relay, smps, proximity sensor, plc, electrolytic capacitor, terminal connector, led driver, arduino board, temperature controller, timer relay, ssr, pcb assembly, rotary encoder",
    "test & measurement": "digital multimeter, clamp meter, pressure gauge, flow meter, platform weighing scale, ir thermometer, tds meter, lux meter, insulation tester, vernier caliper, hygrometer, energy meter, ph meter",
    "pumps & valves": "submersible pump, monoblock pump, openwell pump, pressure booster pump, ball valve, gate valve, solenoid valve, butterfly valve, check valve, dosing pump, sewage pump, hand pump, fire pump",
    "pipes & fittings": "gi pipe, upvc pipe, cpvc pipe, hdpe pipe, ss pipe, ms pipe, pvc elbow, flange, pipe clamp, garden hose, swr pipe, ppr pipe, copper pipe for ac",
    "industrial machinery": "packaging machine, cnc lathe, injection moulding machine, atta chakki, paper plate machine, plastic extruder, air compressor, oil expeller, rice mill, dal mill, laser cutting machine, hydraulic press, concrete mixer",
    "tools & hardware": "angle grinder, drill machine, welding machine, spanner set, anchor bolt, self tapping screw, door hinge, measuring tape, chain pulley block, pipe wrench, soldering iron, tower bolt, wire rope",
    "building materials": "opc cement, tmt bar, vitrified tiles, plywood, roofing sheet, wall putty, fly ash bricks, ready mix concrete, aac blocks, granite slab, gypsum board, river sand, waterproofing chemical",
    "paints & adhesives": "emulsion paint, enamel paint, primer, epoxy floor coating, wood adhesive, silicone sealant, wood polish, spray paint, road marking paint, tile adhesive, texture paint, anti rust coating, m seal",
    "chemicals": "caustic soda, hydrochloric acid, isopropyl alcohol, sodium hypochlorite, reactive dye, citric acid, hydrogen peroxide, soda ash, sulphuric acid, bleaching powder, glycerine, sodium silicate, acetone",
    "plastics & polymers": "hdpe granules, pp granules, pvc resin, masterbatch, plastic crate, water tank, plastic drum, pet preform, frp sheet, nylon granules, ldpe film roll, plastic pallet, abs sheet",
    "metals": "ss sheet, aluminium sheet, ms angle, copper wire, brass rod, gi wire, ms channel, ss coil, aluminium section, ms plate, ss round bar, ms beam, copper strip",
    "packaging": "corrugated box, bopp tape, stretch film, ldpe bag, stand up pouch, barcode label, bubble wrap, pp woven sack, shrink film, paper cup, aluminium foil container, courier bag, honeycomb pallet",
    "textiles & yarn": "cotton fabric, polyester yarn, denim fabric, non woven fabric, rayon fabric, viscose yarn, linen fabric, georgette fabric, lycra fabric, terry towel fabric, jute yarn, silk fabric, canvas fabric",
    "apparel": "t-shirt, kurti, saree, school uniform, formal shirt, jeans, hoodie, sports jersey, salwar suit, leggings, lehenga, nightwear, track pant",
    "footwear & bags": "safety shoes, sports shoes, school bag, jute bag, laptop bag, ladies handbag, gumboots, chappal, trolley bag, leather belt, wallet, kolhapuri chappal, backpack",
    "agriculture": "vegetable seeds, urea fertilizer, pesticide, battery sprayer, drip irrigation kit, tractor tyre, poultry feed, cattle feed, power tiller, chaff cutter, mulching sheet, shade net, organic manure",
    "food & grocery wholesale": "basmati rice, turmeric powder, cashew nuts, mustard oil, ctc tea, sugar, desi ghee, wheat flour, red chilli powder, almonds, jaggery, toor dal, cumin seeds",
    "medical supplies & devices": "nitrile gloves, n95 mask, bp monitor, oxygen concentrator, wheelchair, hospital bed, surgical instruments, pulse oximeter, glucometer, nebulizer, examination table, adult diapers, crepe bandage",
    "pharma & nutraceuticals": "paracetamol tablet, vitamin c tablet, ayurvedic churna, whey protein, hand sanitizer, cough syrup, ors powder, multivitamin capsule, calcium tablet, ashwagandha capsule, antiseptic liquid, herbal tea, chyawanprash",
    "lab & scientific": "compound microscope, centrifuge, borosilicate beaker, micropipette, hot air oven, ph meter, magnetic stirrer, laboratory incubator, test tube, burette, water bath, fume hood, digital balance",
    "automotive": "car tyre, bike tyre, car battery, engine oil, brake pad, bike helmet, car seat cover, e-rickshaw battery, spark plug, clutch plate, car led headlight, alloy wheel, wiper blade",
    "computers & it": "laptop, desktop computer, laser printer, toner cartridge, cctv camera, wifi router, online ups, nvme ssd, monitor, keyboard mouse combo, network switch, rack server, barcode scanner",
    "mobiles & consumer electronics": "smartphone, earbuds, led tv, power bank, smartwatch, bluetooth speaker, mobile charger, tablet, home theatre, dslr camera, neckband, mobile cover, usb cable",
    "home appliances": "air conditioner, refrigerator, washing machine, ro water purifier, geyser, mixer grinder, air cooler, ceiling fan, microwave oven, induction cooktop, vacuum cleaner, room heater, electric iron",
    "kitchen & commercial kitchen": "gas stove, pressure cooker, commercial tandoor, deep fryer, ss utensils, chapati making machine, kadai, dosa tawa, commercial mixer, bain marie, juicer, non stick cookware, dough kneader",
    "furniture & office": "office chair, steel almirah, modular kitchen, office workstation, sofa set, plastic chair, wooden bed, dining table, school desk bench, conference table, bookshelf, filing cabinet, recliner",
    "safety & security": "fire extinguisher, safety helmet, safety harness, digital door lock, reflective jacket, fire alarm panel, safety goggles, ear plugs, smoke detector, boom barrier, metal detector, fire hose, cut resistant gloves",
    "solar & energy": "solar panel, solar inverter, lithium battery, solar water heater, solar street light, inverter battery, solar pump, mppt charge controller, solar mounting structure, ev charger, wind turbine, biogas plant, on grid solar system",
    "hvac & refrigeration": "cooling tower, water chiller, cold room, exhaust fan, industrial air cooler, deep freezer, ahu, visi cooler, water dispenser, ice cube machine, ductable ac, refrigerant gas, condensing unit",
    "beauty & personal care": "shampoo, face cream, hair oil, perfume, bath soap, face wash, sunscreen, lipstick, hair dye, body lotion, beard oil, nail polish, kajal",
    "home decor, gifts & jewellery": "artificial jewellery, brass idol, wall clock, photo frame, corporate gift set, curtains, artificial flowers, wall painting, gold plated necklace, silver anklet, diwali diya, bedsheet, carpet",
    "stationery & printing": "a4 paper, notebook, ball pen, visiting card printing, flex banner printing, paper bag, marker pen, file folder, sticky notes, letterhead printing, id card printing, whiteboard, calculator",
    "sports, fitness & toys": "treadmill, dumbbells, cricket bat, yoga mat, kids toy car, badminton racket, football, gym bench, cycle, skipping rope, board game, soft toy, table tennis table",
}

STYLES = {
    "head":       "product only, 1-3 words (\"cooler motor\", \"ro plant\", \"jute bag\")",
    "specs":      "product with 1-4 specs in any order (\"3 phase 5hp motor 1440 rpm\")",
    "implicit":   "specs or a part/model number without the product noun; the product is implied (\"185/65 r15\", \"6205 zz\", \"hp 88a\", \"8gb 128gb\")",
    "part_model": "brand plus model or part number, maybe with a spec (\"skf 6205 2rs bearing\", \"siemens 1la7 motor\")",
    "enquiry":    "a buyer sentence with intent words, often qty and city (\"need 500 pcs 9w led bulb in surat\", \"looking for supplier of hdpe pipe 110mm\")",
    "title":      "a seller listing title: long, Title Case, commas, many specs (\"Crompton 5 HP 3 Phase Induction Motor, 1440 RPM, IP55, Cast Iron Body\")",
    "hinglish":   "Hindi in Latin script mixed with English (\"3 phase wala 2hp motor chahiye\", \"laal rang ka 9 watt bulb\", \"sasta ss ka bartan\")",
    "noisy":      "typos, missing spaces, abbreviations, glued units (\"moter 1hp singal phase\", \"pvc pip 4inch\", \"1.5tr ac\")",
    "bounds":     "ranges, bounds and cue words (\"approx 40m head pump\", \"above 5000 mah phone\", \"only original bosch battery\", \"10-15 hp\")",
    "devanagari": "Hindi in Devanagari script, maybe mixed with English units (\"5 एचपी मोटर\", \"लाल एलईडी बल्ब 9w\")",
}

PHENOMENA = [
    "the same number means different specs by product: 8gb/128gb on a phone (ram/storage), 1.5 ton on an AC (capacity) vs a hoist, 40 on a pump (head m) vs a pipe (mm), 2 ply box, 220 gsm, 18 inch fan sweep",
    "the product is implied by a spec or part number (tyre size, bearing number, toner model)",
    "two units of one quantity (7.5kw 10hp, 1 inch 25mm)",
    "negation or absence (without remote, non woven, sugar free, cordless)",
    "cue words that change how strict the buyer is (only, original, genuine, exactly / approx, around, minimum, upto)",
    "a non-default colour that is a deal-breaker vs a default colour that is not",
    "certifications and grades (isi mark, bis, ss 316, food grade, fe 500d, 53 grade cement)",
    "application words that are specs (pump for 3 floor building, motor for atta chakki, gloves for food handling)",
]


def batch_prompt(industries: list[str], styles: dict[str, float], n_hint: int, extra: str = "") -> str:
    """The dataset_prompt for one Invent batch: QUERIES ONLY (Invent's completions are free-text answers, so labels
    come from Adaptive Data + the SpecSense Blueprint afterwards). A slice of industries with explicit product lists,
    a style mix, the hard phenomena and anti-repetition rules."""
    per = 6 if len(industries) > 10 else 99   # many industries: fewer examples each (10,000-char limit)
    ind = "\n".join(f"- {k}: {', '.join(INDUSTRIES[k].split(', ')[:per])}" for k in industries)
    sty = "\n".join(f"- {k} (~{int(round(100 * w))}%): {STYLES[k]}" for k, w in styles.items())
    phen = "\n".join(f"- {p}" for p in PHENOMENA)
    nprod = sum(len(INDUSTRIES[k].split(", ")) for k in industries)
    each = max(2, round(n_hint / max(1, nprod)))
    return f"""Generate realistic PRODUCT SEARCH QUERIES typed by buyers on a large Indian B2B + B2C marketplace (like a wholesale marketplace where shops, factories, contractors, hospitals and consumers search for products and suppliers).

PROMPT = exactly one raw search query as typed into the search box: 1-20 words, no greeting, no instruction, no quotes, no explanation. Mostly lowercase.
COMPLETION = one short sentence saying what the buyer wants (it is not used).

PRODUCTS: spread rows evenly over these industries and products, about {each} rows per listed product, plus some rare long-tail products of the same industries. NEVER more than {each + 2} rows for the same product; every row must differ in product, specs, numbers, brand or wording:
{ind}

QUERY STYLES (share of rows; the quoted examples show the STYLE only - never copy them, write queries for the listed products):
{sty}

Spec count: 0 specs ~15%, 1 spec ~25%, 2-3 specs ~40%, 4+ specs ~20%. Use real specs a buyer of that product cares about (sizes, ratings, grades, materials, capacities, certifications, model numbers, colours, pack sizes) with realistic Indian values and units, and real brands sold in India.
Hinglish must vary: chahiye, chaiye, wala, wali, ka rate, kitne ka, milega, sasta, achha quality, dena, bhejo, ke liye, wholesale mein (not "chahiye" in every row).
About 15% of rows state an order quantity (50 pcs, 2 ton, 10 box, 500 kg) and 12% a city or place. Prices, if any, only in rupees (rs, rupees, under 5000); never USD or FOB.

HARD rows (~25%) use these phenomena:
{phen}
{extra}"""


DOMAINS = ["product_advice", "science", "agriculture", "technology", "transportation", "fashion_beauty", "medical"]
SUBDOMAINS = ["product_advice.electronics_tech", "product_advice.home_appliances", "product_advice.home_improvement",
              "product_advice.automotive", "product_advice.food_grocery", "product_advice.health_personal_care",
              "product_advice.furniture_decor", "product_advice.sports_fitness_gear", "product_advice.toys_games_kids",
              "science.electrical_engineering", "science.mechanical_engineering", "science.chemical_engineering",
              "science.materials_science", "agriculture.agribusiness", "agriculture.crop_farming",
              "technology.hardware", "technology.consumer_electronics", "transportation.automotive",
              "fashion_beauty.fashion_industry", "fashion_beauty.skincare", "medical.healthcare_navigation"]


# ---------------------------------------------------------------- v3 (19 Dec): the whole universe of products
# v2's invented data was mostly B2B/industrial. v3 adds one Invent batch per consumer + long-tail industry, each built
# around the specs that get confused in that industry (the owner's example: RAM vs storage on phones).
UNIVERSE = {
    "phones & tablets": ("smartphone, 5g phone, refurbished phone, feature phone, tablet, phone case, tempered glass, "
                         "power bank, fast charger, wireless earbuds, smartwatch, fitness band, phone gimbal",
                         "RAM vs internal storage written as 8/128, 8+128, 12 256, 6gb 128gb; mAh vs W on power banks; "
                         "charger watts vs port type; case or glass compatible with a phone model; watch size in mm"),
    "computers & accessories": ("laptop, gaming laptop, desktop pc, monitor, graphics card, ram module, nvme ssd, "
                                "external hard disk, mechanical keyboard, gaming mouse, wifi router, ink cartridge, ups",
                                "laptop RAM vs SSD (16 512), processor generation (i5 12th gen), screen inch vs "
                                "refresh rate (27 144hz), GPU model vs VRAM (rtx 4060 8gb), DDR type and speed, cartridge "
                                "model for a printer model, router speed class (ax3000)"),
    "tv, audio & cameras": ("smart tv, soundbar, bluetooth speaker, headphones, mirrorless camera, camera lens, "
                            "memory card, projector, action camera, cctv camera, dvr, microphone, home theatre",
                            "tv inch vs resolution (55 4k), soundbar watts vs channels (5.1), lens focal length vs "
                            "aperture (50mm f1.8), card capacity vs speed class (128gb v30), cctv MP vs channels"),
    "large appliances": ("split ac, window ac, refrigerator, washing machine, microwave oven, water purifier, geyser, "
                         "kitchen chimney, air cooler, dishwasher, inverter battery, home inverter, air purifier",
                         "AC ton vs star rating vs inverter; fridge litres vs door type; washer kg vs front/top load; "
                         "oven litres vs convection; purifier RO+UV vs litres; battery Ah vs inverter VA"),
    "fashion & footwear": ("t-shirt, jeans, formal shirt, saree, kurti, lehenga, running shoes, sneakers, sandals, "
                           "bra, wrist watch, handbag, sunglasses, school uniform",
                           "size systems (uk 9, us 10, eu 43; s m l xl; 32 waist 30 length; 34b; chest 40); fabric vs "
                           "fit vs sleeve; colour that is a deal-breaker; saree length in m; lens width vs polarised"),
    "home, kitchen & furniture": ("mattress, bedsheet, sofa set, pressure cooker, non stick pan, mixer grinder, "
                                  "dinner set, curtains, office chair, led bulb, ceiling fan, water bottle, storage box",
                                  "mattress size vs thickness (6x6 8 inch); bedsheet size vs thread count; cooker litres "
                                  "vs induction base; mixer watts vs jars; bulb watts vs equivalent watts (9w 60w "
                                  "equivalent) vs base b22/e27; fan sweep mm vs watts; set of N pieces"),
    "beauty, health & baby": ("shampoo, face serum, sunscreen, perfume, lipstick, hair dryer, diapers, baby formula, "
                              "whey protein, bp monitor, glucometer strips, multivitamin, sanitary pads",
                              "ml vs pack of N; serum % of an ingredient; SPF vs PA; EDP vs EDT; diaper size vs count; "
                              "formula stage vs grams; protein kg vs flavour vs scoops; strips count vs meter model"),
    "grocery & food": ("basmati rice, cooking oil, wheat atta, tea, coffee beans, cashew nuts, almonds, spices, honey, "
                       "ghee, biscuits, dry fruits gift box, frozen food",
                       "pack size vs unit size (12 x 500 ml, 5 kg x 2, pack of 4); grade codes (w240 cashew, 1121 "
                       "sella); organic or cold pressed as must; brand vs variety; per kg vs per piece"),
    "auto & mobility": ("car tyre, bike tyre, car battery, engine oil, helmet, car seat cover, electric scooter, "
                        "electric cycle, dash cam, brake pads, car charger, alloy wheels, wiper blades",
                        "tyre size codes (185/65 r15, 90/90-17) with tubeless; battery Ah vs model; oil grade (5w-30) "
                        "vs litres; parts for a vehicle model and year; scooter range km vs motor W vs battery Ah"),
    "tools, hardware & diy": ("drill machine, cordless drill, angle grinder, screws, wall paint, wall putty, floor "
                              "tiles, plywood, cpvc pipe, modular switch, electrical wire, door lock, water tank",
                              "drill chuck mm vs watts; cordless V vs Ah; paint litres vs finish vs colour code; tile "
                              "size 2x2 ft vs 600x600 mm; plywood mm vs grade (bwp, mr); wire sq mm vs metres; tank litres vs layers"),
    "sports, toys, books, pets & office": ("cricket bat, football, yoga mat, treadmill, bicycle, kids toy, board game, "
                                           "book, dog food, cat litter, printer paper, ball pen, school bag",
                                           "bat willow vs size number; ball size 5; mat thickness mm; treadmill HP vs "
                                           "max user kg; cycle wheel inch vs gears; toy age range; book title vs author "
                                           "vs edition vs language; pet food kg vs life stage; paper gsm vs sheets"),
    "industrial long tail": ("ball bearing, v belt, hydraulic hose, welding electrode, plc, geared motor, conveyor belt, "
                             "safety shoes, lab beaker, corrugated box, gas cylinder regulator, stainless steel sheet, "
                             "solar panel",
                             "bearing numbers (6205 2rs) vs bore mm; belt section + length (b 52); hose size vs pressure "
                             "bar; electrode mm vs class (e6013); box ply vs inch size; sheet thickness vs grade vs finish; "
                             "panel watts vs mono/poly vs volts"),
}


# v3 round 2 (19 Dec): eight more families that neither v2's 35 industries nor the first 12 batches list
UNIVERSE2 = {
    "jewellery, watches & eyewear": ("gold chain, diamond ring, silver anklet, mangalsutra, lab grown diamond earrings, "
                                     "gold coin, wrist watch strap, spectacle frame, contact lens, reading glasses, "
                                     "blue light glasses, kids sunglasses",
                                     "gold purity written as 22k, 22 carat, 916, 18kt; weight in grams vs size; ring size "
                                     "number vs mm; diamond carat vs cents vs clarity (vvs, si); lens power -2.5 vs "
                                     "cylinder vs axis; frame size 52-18-140; strap width mm vs watch model"),
    "musical instruments & pro audio": ("acoustic guitar, electric guitar, digital piano, keyboard, tabla, harmonium, "
                                        "drum kit, violin, guitar strings, condenser microphone, audio interface, "
                                        "pa speaker, guitar amplifier, ukulele",
                                        "guitar body size 38 vs 40 vs 41 inch vs 3/4; 61 vs 76 vs 88 keys, weighted or "
                                        "not; string gauge 10-46 vs 11-52; speaker watts rms vs pmpo vs woofer inch; "
                                        "harmonium reeds and scale changer; violin size 4/4 vs 1/2; interface inputs"),
    "garden, outdoor & pets": ("lawn mower, plant pot, potting mix, grow bag, aquarium tank, fish food, dog collar, "
                               "dog harness, cat food, bird cage, garden chair, sprinkler, pet bed",
                               "pot inch vs litres vs gallon; grow bag 12x12 vs 15x15 inch; mower cc vs cutting width "
                               "cm vs electric; aquarium litres vs feet; collar size vs neck inch vs breed; pet food kg "
                               "vs life stage (puppy, adult); bird cage feet vs bar spacing"),
    "baby, kids & maternity": ("baby stroller, baby car seat, baby carrier, feeding bottle, breast pump, baby crib, "
                               "baby walker, kids bicycle, sippy cup, baby wipes, maternity pillow, kids school shoes",
                               "age in months vs max kg; bottle ml vs nipple flow stage; cycle wheel inch vs age; wipes "
                               "count vs pack of N; car seat group 0+ vs isofix; shoe kids size vs uk size; manual vs "
                               "electric pump"),
    "fasteners, seals & power transmission": ("hex bolt, allen bolt, nut, o ring, oil seal, spur gear, sprocket, "
                                              "roller chain, jaw coupling, v pulley, compression spring, rivet, "
                                              "spring washer, circlip, timing belt",
                                              "M10 x 50 as diameter x length vs thread pitch 1.25; o ring id x cross "
                                              "section; oil seal 35x52x7; sprocket teeth vs pitch 08B / 1/2 inch; bolt "
                                              "grade 8.8 vs ss 304; chain 40 vs 50 vs 60; timing belt htd 5m vs length"),
    "smart home & consumer electricals": ("smart plug, smart bulb, wifi cctv camera, video doorbell, extension board, "
                                          "mini ups for router, voltage stabilizer, rgb led strip, smart switch, usb "
                                          "hub, emergency light, door sensor",
                                          "smart bulb watts vs lumens vs colour; extension sockets vs cable metres vs "
                                          "6A / 16A; stabilizer kVA vs appliance (for 1.5 ton ac, for 300 l fridge); "
                                          "camera MP vs sd card gb; strip metres vs 12v / 5v; router ups 12v 2a"),
    "health & wellness devices": ("digital thermometer, body massager, knee brace, walking stick, adult diapers, "
                                  "hearing aid, orthopedic pillow, posture corrector, weighing scale, heating pad, "
                                  "pulse oximeter, foot massager",
                                  "brace size s/m/l vs knee circumference cm; adult diaper size vs waist inch vs count; "
                                  "scale max kg vs body fat; hearing aid channels vs rechargeable; pillow cervical vs "
                                  "inch; massager watts vs speed settings"),
    "vehicle spares & ev": ("e-rickshaw, ev charger, bike chain sprocket kit, android car stereo, car horn, side "
                            "mirror, headlight bulb, car body cover, tyre inflator, bike battery, ev battery pack, "
                            "car floor mat",
                            "H4 vs H7 bulb type vs watts vs led; battery 12v 7ah vs model; android stereo inch vs "
                            "ram/storage (2+32, 4/64); ev charger kW vs type 2 vs 15A socket; part for a vehicle model "
                            "and year (swift 2019, splendor plus); e-rickshaw battery 48v vs ah"),
}


def universe_prompt(industry: str, n_hint: int) -> str:
    """One v3 Invent batch: one industry, its products and the specs that get confused there."""
    products, confusions = {**UNIVERSE, **UNIVERSE2}[industry]
    nprod = len(products.split(", "))
    each = max(4, round(n_hint / nprod))
    return f"""Generate realistic PRODUCT SEARCH QUERIES typed by shoppers on a large online marketplace that sells everything (India first, also global shoppers): consumers, shops and small businesses searching for one product.

PROMPT = exactly one raw search query as typed into the search box: 1-18 words, no greeting, no instruction, no quotes, no explanation. Mostly lowercase.
COMPLETION = one short sentence saying what the buyer wants (it is not used).

INDUSTRY: {industry}
PRODUCTS (about {each} rows each, plus a few rare long-tail products of the same industry; never more than {each + 3} rows for one product; every row must differ in product, specs, numbers, brand or wording):
{products}

THE POINT OF THIS BATCH: queries where specs are easy to confuse in this industry. At least half of the rows must contain one of these:
{confusions}

Also use, across the batch:
- real brands and real model names sold in India and worldwide; some rows with no brand
- 0 specs ~10%, 1 spec ~20%, 2-3 specs ~45%, 4+ specs ~25%
- units written many ways (gb, g.b, gig; inch, in, ", inches; ltr, l, litre); numbers with and without units; typos in ~10%
- cue words that change strictness (only, original, exactly, approx, minimum, upto, under rs 20000) in ~15%
- a colour, finish or material that is a deal-breaker in ~15%; negation (without, non, no, not refurbished) in ~5%
- Hinglish in ~12% (chahiye, wala, ke liye, kitne ka, sasta, achha) and Devanagari script in ~4%
- prices only in rupees; order quantity in ~8%; a city in ~5%
Never copy wording between rows; vary word order (spec first, brand first, product last)."""


def devanagari_prompt(n_hint: int) -> str:
    """v3 run X (19 Dec): Hindi queries in Devanagari across the whole universe. v2's Hindi misses were transliterated
    names the model had not seen (a brand or product written in Devanagari), so every row is Devanagari and most name
    a brand, a unit or a technical word in Devanagari."""
    held = ("drill", "tablet", "soundbar", "lens", "shoe", "jean", "mattress", "bedsheet", "serum", "diaper", "honey",
            "flour", "atta", "scooter", "keyboard", "v belt", "hydraulic hose", "tempered glass")  # round-1 test products
    prods = [p for v in INDUSTRIES.values() for p in v.split(", ")[:2]]
    prods += [p for v, _ in {**UNIVERSE, **UNIVERSE2}.values() for p in v.split(", ")[2:5]]
    prods = list(dict.fromkeys(p for p in prods if not any(h in p for h in held)))
    each = max(3, round(n_hint / len(prods)))
    return f"""Generate realistic PRODUCT SEARCH QUERIES typed in HINDI, in DEVANAGARI script, by shoppers, shops and business buyers on a large Indian online marketplace that sells everything (consumer goods and industrial supplies).

PROMPT = exactly one raw search query as typed into the search box: 2-16 words, written in Devanagari script. No greeting, no instruction, no quotes, no explanation.
COMPLETION = one short sentence in English saying what the buyer wants (it is not used).

THE POINT OF THIS BATCH: in real Hindi queries, brand names, product names, units and technical words are TRANSLITERATED into Devanagari, and a model that only knows them in English misses them. Examples of the kind of words (never copy whole queries): ब्रांड जैसे क्रॉम्पटन, हैवेल्स, किर्लोस्कर, सैमसंग, बजाज, फिलिप्स, एशियन पेंट्स, बोट, नाइकी; units and terms जैसे एचपी, वॉट, किलोवाट, जीबी, एमएएच, एमएम, इंच, लीटर, किलो, टन, सिंगल फेज़, थ्री फेज़, स्टेनलेस स्टील, कॉपर, फाइव स्टार, इन्वर्टर, टाइप सी.
- at least 60% of rows name a real brand sold in India, written in Devanagari (vary the brands; Indian and global)
- about 40% write the unit or technical word in Devanagari (५ एचपी, २ टन, १२८ जीबी); about 40% keep the unit in Latin (5 hp, 2 ton); about 20% mix in one Latin token (a model number such as 6205 2rs, a52, rtx 4060)
- numbers mostly in Latin digits; Devanagari digits (५, १२८, ३२) in about 15% of rows
- Hindi words vary: चाहिए, चाहिये, वाला, वाली, के लिए, कितने का, रेट, सस्ता, अच्छा, ओरिजिनल, असली, नया; colours लाल, पीला, सफेद, काला, नीला, हरा; materials पीतल, तांबा, लोहे का, प्लास्टिक का
- cue words that change strictness in about 15%: सिर्फ, केवल, असली, ओरिजिनल, लगभग, कम से कम, तक, से ज्यादा
- spec count: 0 specs ~10%, 1 spec ~25%, 2-3 specs ~45%, 4+ specs ~20%; an order quantity in ~8%, a city in ~5%, prices only in rupees (रुपये, रु)

PRODUCTS: spread rows evenly, about {each} rows per product, never more than {each + 2} for one product; every row must differ in product, specs, numbers, brand or wording:
{", ".join(prods)}

Never copy wording between rows; vary word order (spec first, brand first, product last)."""
