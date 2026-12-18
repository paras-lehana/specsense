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
   near  = a close value is acceptable: consumer wattage, star/efficiency rating, GSM, thickness tolerance, pack volume, battery mAh, values written with approx/around/or above/minimum/upto/below.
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
