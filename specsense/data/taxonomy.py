"""Product types, their specs, canonical names and deal-breaker rules.

This is the SpecSense approach written down as data:
- every spec has one canonical key per category and a ranked list of other names (also_called);
- every spec has a rule that decides its match tier (must / near / prefer) for a buyer query;
- within a tier, `w` (weight) says how much the spec decides whether the product fits.

Rules
  fit     -> must    (does it physically / electrically fit: voltage, phase, size, base, poles, bearing no.)
  cap_i   -> must    (industrial sizing: kW/HP, kVA, tonnage, head, Ah)
  cap_c   -> near    (consumer capacity where a step up/down is fine: bulb watts, fan watts, mAh)
  ident   -> must    (identity the buyer typed on purpose: RAM, storage, processor, model)
  colour  -> must if the colour is not the product's default colour, else prefer
  brand_c -> must    (consumer brands people search for on purpose: phones, laptops)
  brand_i -> prefer  (industrial / commodity brands: an equivalent make is usually fine)
  grade   -> near    (efficiency class, star rating, pressure class: "this or better")
  nice    -> prefer  (pack size, warranty, finish details)
Cue words in the query override the rule: "only / original / genuine / exactly" -> must,
"approx / around / or above / minimum / min" -> near.
"""
from __future__ import annotations

RULE_TIER = {"fit": "must", "cap_i": "must", "cap_c": "near", "ident": "must", "brand_c": "must",
             "brand_i": "prefer", "grade": "near", "nice": "prefer"}

COLOURS = {  # normalised -> surface forms (English + Hinglish)
    "Red": ["red", "laal", "lal"], "Green": ["green", "hara"], "Blue": ["blue", "neela"],
    "Yellow": ["yellow", "peela"], "White": ["white", "safed"], "Black": ["black", "kala", "kaala"],
    "Pink": ["pink", "gulabi"], "Orange": ["orange", "narangi"], "Brown": ["brown"], "Grey": ["grey", "gray"],
    "Silver": ["silver"], "Gold": ["gold", "golden"], "Purple": ["purple"], "Ivory": ["ivory"],
    "Multicolour (RGB)": ["rgb", "multicolour", "multicolor", "multi colour"],
}


def num(norm_fmt, values, surfaces):
    """Numeric spec: norm_fmt like '{v} W'; surfaces like ['{v}w', '{v} watt']."""
    return {"kind": "num", "norm": norm_fmt, "values": values, "surfaces": surfaces}


def choice(options):
    """Categorical spec: options = [(normalised, [surface forms])]."""
    return {"kind": "choice", "options": options}


def colours(names):
    return choice([(n, COLOURS[n]) for n in names])


def brands(names):
    return choice([(n, [n.lower()]) for n in names])


def spec(key, also, gen, rule, w, label=""):
    """label: optional word that may follow a value in a query (e.g. 'ram', 'head')."""
    return {"key": key, "also_called": also, "gen": gen, "rule": rule, "w": w, "label": label}


BR_IND_MOTOR = ["Crompton", "Havells", "Kirloskar", "Siemens", "ABB", "Bharat Bijlee", "CG Power", "Remi", "Hindustan"]
BR_PUMP = ["Kirloskar", "Crompton", "Lubi", "Texmo", "CRI", "V-Guard", "Havells", "Shakti"]
HP_VALUES = [0.5, 1, 1.5, 2, 3, 5, 7.5, 10, 15, 20, 25, 30, 50]
KW_VALUES = [0.37, 0.75, 1.1, 1.5, 2.2, 3.7, 5.5, 7.5, 11, 15, 22, 30, 37]
HP_SURF = ["{v}hp", "{v} hp", "{v} HP", "{v} horse power", "{v}HP"]
KW_SURF = ["{v}kw", "{v} kw", "{v} KW", "{v} kilowatt"]
PHASE = choice([("Single Phase", ["single phase", "1 phase", "1ph", "1-phase", "single phase wala"]),
                ("Three Phase", ["three phase", "3 phase", "3ph", "3-phase", "3 phase wala"])])
V_IND = num("{v} V", [220, 230, 380, 415, 440], ["{v}v", "{v} v", "{v} volt", "{v}V"])
V_DC = num("{v} V DC", [12, 24, 36, 48], ["{v}v", "{v} v dc", "{v}vdc", "{v} volt"])
CITIES = ["Delhi", "Mumbai", "Pune", "Ahmedabad", "Surat", "Ludhiana", "Rajkot", "Coimbatore", "Chennai",
          "Kolkata", "Jaipur", "Hyderabad", "Bengaluru", "Indore", "Noida", "Faridabad", "Nagpur", "Vadodara"]

POWER_ALSO = ["motor power", "horsepower", "power rating", "rated power"]

PRODUCT_TYPES = [
    # ---------------- industrial motors, pumps, drives (the original ProductGemma domain) ----------
    {"id": "induction_motor", "product": "induction motor", "category": "Electric Motors > Induction Motors",
     "names": ["induction motor", "electric motor", "motor", "ac motor", "squirrel cage motor", "induction moter"],
     "specs": [spec("power", POWER_ALSO, num("{v} HP", HP_VALUES, HP_SURF), "cap_i", 10),
               spec("phase", ["phase type", "number of phase"], PHASE, "fit", 9),
               spec("voltage", ["operating voltage", "supply voltage", "rated voltage"], V_IND, "fit", 9),
               spec("speed", ["rpm", "motor speed", "rated speed"], num("{v} RPM", [720, 960, 1440, 2880], ["{v} rpm", "{v}rpm", "{v} RPM"]), "fit", 8),
               spec("mounting type", ["mounting", "mounting style"], choice([("Foot Mounted", ["foot mounted", "foot mount", "b3"]), ("Flange Mounted", ["flange mounted", "flange", "b5"]), ("Foot cum Flange", ["foot cum flange", "b35"])]), "fit", 7),
               spec("frame size", ["frame", "size"], choice([(f, [f.lower(), "frame " + f.lower()]) for f in ["80", "90S", "100L", "112M", "132S", "160M"]]), "fit", 7),
               spec("number of poles", ["poles", "no of poles"], choice([("2 Pole", ["2 pole", "2p"]), ("4 Pole", ["4 pole", "4p"]), ("6 Pole", ["6 pole", "6p"])]), "fit", 6),
               spec("efficiency class", ["ie class", "efficiency", "energy efficiency grade"], choice([("IE2", ["ie2"]), ("IE3", ["ie3", "ie-3"]), ("IE4", ["ie4"])]), "grade", 5),
               spec("brand", ["make", "manufacturer", "company"], brands(BR_IND_MOTOR), "brand_i", 6)]},
    {"id": "induction_motor_kw", "product": "induction motor", "category": "Electric Motors > Induction Motors",
     "names": ["induction motor", "three phase motor", "crane duty motor", "motor"],
     "specs": [spec("power", POWER_ALSO, num("{v} kW", KW_VALUES, KW_SURF), "cap_i", 10),
               spec("speed", ["rpm", "motor speed", "rated speed"], num("{v} RPM", [720, 960, 1440, 2880], ["{v} rpm", "{v}rpm"]), "fit", 8),
               spec("voltage", ["operating voltage", "supply voltage", "rated voltage"], V_IND, "fit", 9),
               spec("efficiency class", ["ie class", "efficiency"], choice([("IE2", ["ie2"]), ("IE3", ["ie3"])]), "grade", 5),
               spec("brand", ["make", "manufacturer", "company"], brands(BR_IND_MOTOR), "brand_i", 6)]},
    {"id": "gear_motor", "product": "gear motor", "category": "Electric Motors > Geared Motors",
     "names": ["gear motor", "geared motor", "gearmotor", "helical gear motor", "worm gear motor"],
     "specs": [spec("power", POWER_ALSO, num("{v} HP", [0.25, 0.5, 1, 2, 3, 5], HP_SURF), "cap_i", 10),
               spec("output speed", ["rpm", "speed", "output rpm"], num("{v} RPM", [10, 20, 30, 50, 60, 100, 150], ["{v} rpm", "{v}rpm"]), "fit", 9),
               spec("gear ratio", ["ratio", "reduction ratio"], choice([(f"1:{r}", [f"1:{r}", f"ratio {r}", f"{r}:1"]) for r in [10, 15, 20, 30, 40, 60]]), "fit", 9),
               spec("gear type", ["type", "gearbox type"], choice([("Helical", ["helical"]), ("Worm", ["worm"]), ("Planetary", ["planetary"])]), "fit", 8),
               spec("phase", ["phase type"], PHASE, "fit", 8),
               spec("brand", ["make", "manufacturer"], brands(["Bonfiglioli", "Elecon", "Rotomotive", "Siemens", "Premium"]), "brand_i", 5)]},
    {"id": "dc_motor", "product": "dc motor", "category": "Electric Motors > DC Motors",
     "names": ["dc motor", "dc gear motor", "pmdc motor", "bldc motor", "12v motor"],
     "specs": [spec("voltage", ["operating voltage", "rated voltage"], V_DC, "fit", 10),
               spec("power", ["wattage", "rated power"], num("{v} W", [30, 60, 100, 250, 350, 500, 750, 1000], ["{v}w", "{v} watt", "{v}W"]), "cap_i", 9),
               spec("speed", ["rpm", "motor speed"], num("{v} RPM", [60, 100, 300, 1000, 1500, 3000], ["{v} rpm", "{v}rpm"]), "fit", 8),
               spec("shaft type", ["shaft"], choice([("Side Shaft", ["side shaft"]), ("Center Shaft", ["center shaft", "centre shaft"])]), "fit", 6),
               spec("brand", ["make", "manufacturer"], brands(["Orange", "Rhino", "Bosch", "Johnson"]), "brand_i", 4)]},
    {"id": "vibration_motor", "product": "vibration motor", "category": "Electric Motors > Vibration Motors",
     "names": ["vibration motor", "vibrator motor", "vibratory motor", "unbalance motor"],
     "specs": [spec("centrifugal force", ["force", "vibrating force"], num("{v} kg", [100, 250, 500, 1000, 1500], ["{v} kg", "{v}kg", "{v} kg force"]), "cap_i", 10),
               spec("power", POWER_ALSO, num("{v} kW", [0.18, 0.37, 0.75, 1.1], KW_SURF), "cap_i", 8),
               spec("number of poles", ["poles"], choice([("2 Pole", ["2 pole"]), ("4 Pole", ["4 pole"]), ("6 Pole", ["6 pole"])]), "fit", 7),
               spec("phase", ["phase type"], PHASE, "fit", 8),
               spec("brand", ["make", "manufacturer"], brands(["MVE", "Vibromech", "Oli", "Electro Vibro"]), "brand_i", 4)]},
    {"id": "submersible_pump", "product": "submersible pump", "category": "Pumps > Submersible Pumps",
     "names": ["submersible pump", "borewell pump", "submersible motor pump", "openwell submersible", "submersable pump"],
     "specs": [spec("power", POWER_ALSO, num("{v} HP", [0.5, 1, 1.5, 2, 3, 5, 7.5, 10], HP_SURF), "cap_i", 10),
               spec("borewell size", ["bore size", "suitable bore"], choice([(f'{s} inch', [f'{s} inch', f'{s}"', f'{s} inch bore']) for s in [3, 4, 5, 6]]), "fit", 9),
               spec("head", ["total head", "max head", "lift"], num("{v} m", [30, 45, 60, 90, 120, 150], ["{v}m head", "{v} meter head", "{v} mtr head"]), "cap_i", 8),
               spec("phase", ["phase type"], PHASE, "fit", 9),
               spec("number of stages", ["stages", "stage"], num("{v} Stage", [5, 8, 10, 15, 20], ["{v} stage", "{v} stages"]), "grade", 5),
               spec("outlet size", ["delivery size", "outlet"], choice([('1.25 inch', ['1.25 inch outlet', '1.25"']), ('1.5 inch', ['1.5 inch outlet', '1.5"']), ('2 inch', ['2 inch outlet', '2"'])]), "fit", 7),
               spec("brand", ["make", "manufacturer"], brands(BR_PUMP), "brand_i", 6)]},
    {"id": "monoblock_pump", "product": "monoblock pump", "category": "Pumps > Monoblock Pumps",
     "names": ["monoblock pump", "mono block pump", "centrifugal monoblock pump", "water pump", "monoblock"],
     "specs": [spec("power", POWER_ALSO, num("{v} HP", [0.5, 1, 2, 3, 5, 7.5, 10], HP_SURF), "cap_i", 10),
               spec("pipe size", ["suction x delivery", "port size"], choice([("25 x 25 mm", ["25x25", "1x1 inch"]), ("50 x 50 mm", ["50x50", "2x2 inch"]), ("65 x 50 mm", ["65x50"]), ("80 x 80 mm", ["80x80", "3x3 inch"])]), "fit", 9),
               spec("head", ["total head", "max head"], num("{v} m", [10, 15, 20, 30, 40], ["{v}m head", "{v} meter head"]), "cap_i", 8),
               spec("phase", ["phase type"], PHASE, "fit", 9),
               spec("brand", ["make", "manufacturer"], brands(BR_PUMP), "brand_i", 6)]},
    {"id": "motor_starter", "product": "motor starter", "category": "Motor Control > Motor Starters",
     "names": ["motor starter", "starter", "pump starter", "motor starter panel"],
     "specs": [spec("starter type", ["type", "starting method"], choice([("DOL", ["dol", "direct online"]), ("Star Delta", ["star delta", "star-delta"]), ("Soft Starter", ["soft starter"])]), "fit", 10),
               spec("motor rating", ["rating", "suitable motor", "power"], num("{v} HP", [1, 2, 3, 5, 7.5, 10, 15, 20], HP_SURF), "cap_i", 9),
               spec("phase", ["phase type"], PHASE, "fit", 9),
               spec("operation", ["automation grade", "mode"], choice([("Automatic", ["automatic", "auto"]), ("Manual", ["manual"]), ("Mobile Control", ["mobile starter", "gsm"])]), "fit", 6),
               spec("brand", ["make", "manufacturer"], brands(["L&T", "Siemens", "Schneider", "Havells", "BCH"]), "brand_i", 5)]},
    {"id": "gearbox", "product": "gearbox", "category": "Power Transmission > Gearboxes",
     "names": ["gearbox", "gear box", "reduction gearbox", "worm gearbox", "speed reducer"],
     "specs": [spec("gear ratio", ["ratio", "reduction ratio"], choice([(f"1:{r}", [f"1:{r}", f"ratio {r}"]) for r in [5, 10, 20, 30, 40, 50, 60]]), "fit", 10),
               spec("gear type", ["type", "gearbox type"], choice([("Worm", ["worm"]), ("Helical", ["helical"]), ("Bevel", ["bevel"]), ("Planetary", ["planetary"])]), "fit", 9),
               spec("input power", ["power", "motor power"], num("{v} HP", [0.5, 1, 2, 3, 5, 10], HP_SURF), "cap_i", 8),
               spec("mounting type", ["mounting", "mounting position"], choice([("Foot Mounted", ["foot mounted"]), ("Flange Mounted", ["flange mounted"])]), "fit", 7),
               spec("brand", ["make", "manufacturer"], brands(["Elecon", "Bonfiglioli", "Shanthi", "Premium"]), "brand_i", 5)]},
    # ---------------- electrical -------------------------------------------------------------------
    {"id": "led_bulb", "product": "led bulb", "category": "Lighting > LED Bulbs", "default_colours": ["White"],
     "names": ["led bulb", "bulb", "led lamp", "led bulb light", "led bulp"],
     "specs": [spec("colour", ["color", "light colour"], colours(["Red", "Green", "Blue", "Yellow", "Pink", "White", "Multicolour (RGB)"]), "colour", 9),
               spec("base type", ["cap type", "holder type", "base"], choice([("B22", ["b22", "pin type", "b22 base"]), ("E27", ["e27", "screw type", "e27 base"])]), "fit", 8),
               spec("wattage", ["power", "watt"], num("{v} W", [3, 5, 6, 7, 9, 10, 12, 15, 18, 20], ["{v}w", "{v} watt", "{v}W", "{v} watts", "{v}-watt"]), "cap_c", 7),
               spec("colour temperature", ["light colour", "cct"], choice([("Cool Day Light (6500K)", ["cool day light", "6500k", "cool white"]), ("Warm White (3000K)", ["warm white", "3000k", "yellow light"]), ("Natural White (4000K)", ["natural white", "4000k"])]), "fit", 8),
               spec("brand", ["make", "manufacturer"], brands(["Syska", "Philips", "Wipro", "Havells", "Bajaj", "Halonix", "Orient"]), "brand_i", 5),
               spec("pack size", ["pack", "quantity per pack"], choice([("Pack of 2", ["pack of 2"]), ("Pack of 4", ["pack of 4"]), ("Pack of 10", ["pack of 10"])]), "nice", 2)]},
    {"id": "cable", "product": "electric wire", "category": "Wires & Cables > House Wires",
     "names": ["electric wire", "house wire", "wire", "pvc wire", "copper wire", "electrical cable"],
     "specs": [spec("conductor size", ["size", "cross section", "sq mm"], num("{v} sq mm", [0.75, 1, 1.5, 2.5, 4, 6, 10], ["{v} sqmm", "{v} sq mm", "{v}mm", "{v} sq.mm"]), "fit", 10),
               spec("conductor material", ["material", "conductor"], choice([("Copper", ["copper", "cu"]), ("Aluminium", ["aluminium", "aluminum", "al"])]), "fit", 9),
               spec("number of cores", ["cores", "core"], choice([("1 Core", ["single core", "1 core"]), ("2 Core", ["2 core", "twin core"]), ("3 Core", ["3 core"]), ("4 Core", ["4 core"])]), "fit", 9),
               spec("insulation", ["insulation type", "sheath"], choice([("PVC", ["pvc"]), ("FR", ["fr"]), ("FRLS", ["frls"]), ("HFFR", ["hffr", "zhfr"])]), "grade", 6),
               spec("length", ["coil length", "roll length"], num("{v} m", [45, 90, 100, 180], ["{v} m", "{v} mtr", "{v} meter", "{v}m coil"]), "nice", 4),
               spec("brand", ["make", "manufacturer"], brands(["Polycab", "Finolex", "Havells", "KEI", "RR Kabel", "Anchor"]), "brand_i", 6)]},
    {"id": "mcb", "product": "mcb", "category": "Switchgear > Miniature Circuit Breakers",
     "names": ["mcb", "miniature circuit breaker", "circuit breaker", "mcb switch"],
     "specs": [spec("current rating", ["rating", "rated current", "ampere"], num("{v} A", [6, 10, 16, 20, 25, 32, 40, 63], ["{v}a", "{v} amp", "{v}A", "{v} ampere"]), "fit", 10),
               spec("number of poles", ["poles", "pole"], choice([("SP", ["sp", "single pole", "1 pole"]), ("DP", ["dp", "double pole", "2 pole"]), ("TP", ["tp", "triple pole", "3 pole"]), ("FP", ["fp", "four pole", "4 pole"])]), "fit", 10),
               spec("tripping curve", ["curve", "trip curve"], choice([("B Curve", ["b curve", "b-curve"]), ("C Curve", ["c curve", "c-curve"]), ("D Curve", ["d curve"])]), "fit", 8),
               spec("breaking capacity", ["kA rating", "short circuit capacity"], num("{v} kA", [6, 10], ["{v}ka", "{v} ka"]), "grade", 6),
               spec("brand", ["make", "manufacturer"], brands(["Schneider", "Legrand", "Havells", "Siemens", "L&T", "Hager"]), "brand_i", 6)]},
    {"id": "solar_panel", "product": "solar panel", "category": "Solar > Solar Panels",
     "names": ["solar panel", "solar module", "solar plate", "pv module"],
     "specs": [spec("power", ["wattage", "peak power", "wp"], num("{v} Wp", [40, 100, 165, 335, 440, 540, 550], ["{v}w", "{v} watt", "{v}wp", "{v} wp"]), "cap_i", 10),
               spec("cell type", ["technology", "type"], choice([("Mono PERC", ["mono perc", "mono", "monocrystalline"]), ("Polycrystalline", ["poly", "polycrystalline"]), ("Bifacial", ["bifacial"]), ("TOPCon", ["topcon"])]), "fit", 8),
               spec("voltage", ["system voltage", "nominal voltage"], num("{v} V", [12, 24], ["{v}v", "{v} volt"]), "fit", 7),
               spec("brand", ["make", "manufacturer"], brands(["Waaree", "Adani", "Tata Power", "Vikram", "Loom", "Luminous"]), "brand_i", 6)]},
    {"id": "inverter_battery", "product": "inverter battery", "category": "Batteries > Inverter Batteries",
     "names": ["inverter battery", "battery", "tubular battery", "inverter batery"],
     "specs": [spec("capacity", ["battery capacity", "ah rating"], num("{v} Ah", [100, 120, 150, 165, 180, 200, 220], ["{v}ah", "{v} ah", "{v} Ah"]), "cap_i", 10),
               spec("battery type", ["type", "plate type"], choice([("Tall Tubular", ["tall tubular", "tubular"]), ("Flat Plate", ["flat plate"]), ("Short Tubular", ["short tubular"])]), "fit", 8),
               spec("voltage", ["nominal voltage"], num("{v} V", [12], ["{v}v", "{v} volt"]), "fit", 7),
               spec("warranty", ["warranty period", "guarantee"], num("{v} Months", [36, 48, 60, 72], ["{v} months warranty", "{v} month warranty"]), "nice", 3),
               spec("brand", ["make", "manufacturer"], brands(["Exide", "Luminous", "Amaron", "Livguard", "Okaya"]), "brand_i", 6)]},
    {"id": "ceiling_fan", "product": "ceiling fan", "category": "Fans > Ceiling Fans", "default_colours": ["White", "Brown", "Ivory"],
     "names": ["ceiling fan", "fan", "bldc fan", "ceiling pankha", "pankha"],
     "specs": [spec("sweep size", ["blade sweep", "size"], num("{v} mm", [600, 900, 1050, 1200, 1400], ["{v}mm", "{v} mm", "{v} mm sweep"]), "fit", 9),
               spec("motor type", ["type", "technology"], choice([("BLDC", ["bldc"]), ("Induction", ["induction", "normal"])]), "fit", 8),
               spec("colour", ["color", "body colour"], colours(["White", "Brown", "Ivory", "Black", "Silver", "Gold"]), "colour", 6),
               spec("power", ["wattage", "power consumption"], num("{v} W", [28, 35, 50, 75], ["{v}w", "{v} watt"]), "cap_c", 6),
               spec("brand", ["make", "manufacturer"], brands(["Crompton", "Havells", "Orient", "Usha", "Atomberg", "Bajaj"]), "brand_i", 6)]},
    {"id": "air_conditioner", "product": "air conditioner", "category": "Appliances > Air Conditioners",
     "names": ["air conditioner", "ac", "split ac", "inverter ac"],
     "specs": [spec("capacity", ["tonnage", "cooling capacity", "ton"], num("{v} Ton", [0.8, 1, 1.5, 2], ["{v} ton", "{v}ton", "{v} tonne"]), "cap_i", 10),
               spec("ac type", ["type"], choice([("Split", ["split"]), ("Window", ["window"]), ("Cassette", ["cassette"])]), "fit", 9),
               spec("compressor", ["inverter", "compressor type"], choice([("Inverter", ["inverter"]), ("Fixed Speed", ["non inverter", "fixed speed"])]), "fit", 7),
               spec("energy rating", ["star rating", "bee rating"], choice([("3 Star", ["3 star"]), ("5 Star", ["5 star"])]), "grade", 6),
               spec("brand", ["make", "manufacturer"], brands(["Voltas", "LG", "Daikin", "Blue Star", "Samsung", "Lloyd"]), "brand_c", 7)]},
    {"id": "diesel_generator", "product": "diesel generator", "category": "Power Generation > Diesel Generators",
     "names": ["diesel generator", "dg set", "genset", "generator", "silent dg"],
     "specs": [spec("power", ["capacity", "kva rating", "rating"], num("{v} kVA", [7.5, 10, 15, 25, 62.5, 125, 250], ["{v} kva", "{v}kva", "{v} KVA"]), "cap_i", 10),
               spec("phase", ["phase type"], PHASE, "fit", 9),
               spec("enclosure", ["type", "canopy"], choice([("Silent", ["silent", "soundproof"]), ("Open", ["open", "open type"])]), "fit", 7),
               spec("brand", ["make", "engine make", "manufacturer"], brands(["Kirloskar", "Cummins", "Mahindra Powerol", "Eicher", "Ashok Leyland"]), "brand_i", 6)]},
    # ---------------- mechanical / plumbing ---------------------------------------------------------
    {"id": "ball_bearing", "product": "ball bearing", "category": "Bearings > Ball Bearings",
     "names": ["ball bearing", "bearing", "deep groove ball bearing", "bearings", "bearing ball"],
     "specs": [spec("bearing number", ["part number", "bearing no", "model number"], choice([(b, [b, f"no {b}"]) for b in ["6201", "6202", "6203", "6204", "6205", "6206", "6305", "6308"]]), "fit", 10),
               spec("seal type", ["shield", "seal"], choice([("ZZ", ["zz", "2z"]), ("2RS", ["2rs", "rs"]), ("Open", ["open"])]), "fit", 8),
               spec("brand", ["make", "manufacturer"], brands(["SKF", "FAG", "NBC", "Timken", "NTN", "ZKL"]), "brand_i", 7)]},
    {"id": "ball_valve", "product": "ball valve", "category": "Valves > Ball Valves",
     "names": ["ball valve", "valve", "ball cock", "ball valves"],
     "specs": [spec("size", ["nominal size", "pipe size", "valve size"], choice([(f"{s} inch", [f"{s} inch", f'{s}"', f"{s} inch"]) for s in ["1/2", "3/4", "1", "1.5", "2", "3", "4"]]), "fit", 10),
               spec("material", ["body material", "moc"], choice([("SS 304", ["ss304", "ss 304", "stainless steel"]), ("SS 316", ["ss316", "ss 316"]), ("Brass", ["brass"]), ("Cast Iron", ["ci", "cast iron"]), ("PVC", ["pvc", "upvc"])]), "fit", 9),
               spec("end connection", ["connection type", "ends"], choice([("Screwed", ["screwed", "threaded", "screw end"]), ("Flanged", ["flanged", "flange end"]), ("Socket Weld", ["socket weld"])]), "fit", 8),
               spec("pressure rating", ["pressure class", "rating"], choice([("PN16", ["pn16"]), ("Class 150", ["class 150", "150#"])]), "grade", 6),
               spec("brand", ["make", "manufacturer"], brands(["Zoloto", "L&T", "Audco", "Leader", "Sant"]), "brand_i", 5)]},
    {"id": "ms_pipe", "product": "ms pipe", "category": "Pipes > Mild Steel Pipes",
     "names": ["ms pipe", "mild steel pipe", "ms tube", "erw pipe", "steel pipe"],
     "specs": [spec("size", ["nominal bore", "pipe size", "diameter"], choice([(f"{s} inch", [f"{s} inch", f'{s}"']) for s in ["1/2", "1", "1.5", "2", "3", "4", "6"]]), "fit", 10),
               spec("wall thickness", ["thickness", "class"], num("{v} mm", [2, 2.9, 3.2, 3.6, 4.5], ["{v}mm thick", "{v} mm thickness", "{v}mm"]), "fit", 9),
               spec("pipe type", ["type", "manufacturing process"], choice([("ERW", ["erw"]), ("Seamless", ["seamless"])]), "fit", 8),
               spec("grade", ["standard", "class"], choice([("IS 1239 Medium", ["is 1239 medium", "medium class", "b class"]), ("IS 1239 Heavy", ["heavy class", "c class"])]), "grade", 6),
               spec("length", ["pipe length"], num("{v} m", [6], ["{v} mtr", "{v} m length"]), "nice", 3),
               spec("brand", ["make", "manufacturer"], brands(["Tata", "Jindal", "Surya", "APL Apollo"]), "brand_i", 5)]},
    # ---------------- consumer electronics ------------------------------------------------------------
    {"id": "smartphone", "product": "smartphone", "category": "Mobile Phones > Smartphones", "default_colours": ["Black", "Grey", "Silver"],
     "names": ["smartphone", "mobile phone", "phone", "mobile", "android phone", "5g phone"],
     "specs": [spec("brand", ["make", "manufacturer"], brands(["Samsung", "Redmi", "Vivo", "Oppo", "Realme", "OnePlus", "Motorola", "iQOO"]), "brand_c", 9),
               spec("ram", ["memory", "ram size"], num("{v} GB", [4, 6, 8, 10, 12, 16], ["{v}gb", "{v} gb", "{v}GB"]), "ident", 8, label="ram"),
               spec("internal storage", ["storage", "rom", "memory storage"], num("{v} GB", [64, 128, 256, 512], ["{v}gb", "{v} gb", "{v}GB"]), "ident", 8, label="storage"),
               spec("network", ["connectivity", "network type"], choice([("5G", ["5g"]), ("4G", ["4g", "4g volte"])]), "fit", 7),
               spec("battery capacity", ["battery", "mah"], num("{v} mAh", [5000, 6000, 7000], ["{v}mah", "{v} mah"]), "cap_c", 5),
               spec("colour", ["color", "body colour"], colours(["Black", "Blue", "Green", "Silver", "Gold", "Purple", "Pink"]), "colour", 4)]},
    {"id": "laptop", "product": "laptop", "category": "Computers > Laptops",
     "names": ["laptop", "notebook", "laptop computer", "gaming laptop"],
     "specs": [spec("brand", ["make", "manufacturer"], brands(["HP", "Dell", "Lenovo", "Asus", "Acer", "MSI"]), "brand_c", 8),
               spec("processor", ["cpu", "chipset"], choice([("Intel Core i3", ["i3", "core i3"]), ("Intel Core i5", ["i5", "core i5"]), ("Intel Core i7", ["i7", "core i7"]), ("AMD Ryzen 5", ["ryzen 5", "r5"]), ("AMD Ryzen 7", ["ryzen 7", "r7"])]), "ident", 9),
               spec("ram", ["memory", "ram size"], num("{v} GB", [8, 16, 32], ["{v}gb", "{v} gb", "{v}GB"]), "ident", 8, label="ram"),
               spec("storage", ["ssd", "hard disk", "storage capacity"], choice([("256 GB SSD", ["256gb ssd", "256 gb ssd"]), ("512 GB SSD", ["512gb ssd", "512gb", "512 gb"]), ("1 TB SSD", ["1tb ssd", "1tb", "1 tb"])]), "ident", 7),
               spec("screen size", ["display size", "screen"], choice([("14 inch", ["14 inch", '14"']), ("15.6 inch", ["15.6 inch", '15.6"']), ("16 inch", ["16 inch"])]), "cap_c", 5),
               spec("operating system", ["os"], choice([("Windows 11", ["windows 11", "win 11"]), ("DOS", ["dos", "without os"])]), "nice", 3)]},
    # ---------------- medical / safety ---------------------------------------------------------------
    {"id": "exam_gloves", "product": "examination gloves", "category": "Medical Supplies > Examination Gloves", "default_colours": ["Blue", "White"],
     "names": ["examination gloves", "medical gloves", "disposable gloves", "surgical gloves", "hand gloves"],
     "specs": [spec("material", ["glove material", "made of"], choice([("Nitrile", ["nitrile"]), ("Latex", ["latex"]), ("Vinyl", ["vinyl"])]), "fit", 10),
               spec("size", ["glove size", "hand size"], choice([("Small", ["small", "s size"]), ("Medium", ["medium", "m size"]), ("Large", ["large", "l size"])]), "fit", 9),
               spec("powder", ["powdered", "powder type"], choice([("Powder Free", ["powder free", "powderfree"]), ("Powdered", ["powdered"])]), "fit", 8),
               spec("sterility", ["sterile", "sterilisation"], choice([("Sterile", ["sterile"]), ("Non Sterile", ["non sterile", "non-sterile"])]), "fit", 8),
               spec("pack size", ["box quantity", "pieces per box"], choice([("100 pcs per box", ["box of 100", "100 pcs box"]), ("50 pairs per box", ["50 pairs"])]), "nice", 3),
               spec("colour", ["color"], colours(["Blue", "White", "Black", "Purple"]), "colour", 2)]},
    {"id": "bp_monitor", "product": "bp monitor", "category": "Medical Devices > Blood Pressure Monitors",
     "names": ["bp monitor", "blood pressure monitor", "bp machine", "digital bp machine", "bp apparatus"],
     "specs": [spec("monitor type", ["type", "measurement site"], choice([("Upper Arm", ["upper arm", "arm type"]), ("Wrist", ["wrist", "wrist type"])]), "fit", 10),
               spec("operation", ["mode"], choice([("Fully Automatic", ["fully automatic", "automatic", "digital"]), ("Manual (Aneroid)", ["manual", "aneroid"])]), "fit", 9),
               spec("cuff size", ["cuff"], choice([("22-32 cm", ["22-32 cm cuff", "standard cuff"]), ("22-42 cm", ["22-42 cm cuff", "large cuff", "wide range cuff"])]), "fit", 7),
               spec("brand", ["make", "manufacturer"], brands(["Omron", "Dr Trust", "BPL", "Rossmax", "Beurer"]), "brand_i", 7)]},
    {"id": "paint", "product": "wall paint", "category": "Paints > Interior Wall Paints",
     "names": ["wall paint", "paint", "emulsion paint", "interior paint"],
     "specs": [spec("colour", ["color", "shade"], colours(["White", "Ivory", "Blue", "Yellow", "Grey", "Pink", "Green"]), "colour", 10),
               spec("finish", ["sheen", "finish type"], choice([("Matt", ["matt", "matte"]), ("Satin", ["satin"]), ("Gloss", ["gloss", "glossy"])]), "fit", 8),
               spec("paint type", ["type", "base"], choice([("Emulsion", ["emulsion"]), ("Distemper", ["distemper"]), ("Enamel", ["enamel"])]), "fit", 9),
               spec("pack size", ["volume", "quantity"], num("{v} L", [1, 4, 10, 20], ["{v} ltr", "{v}l", "{v} litre", "{v}ltr"]), "cap_c", 5),
               spec("brand", ["make", "manufacturer"], brands(["Asian Paints", "Berger", "Nerolac", "Dulux", "Indigo"]), "brand_i", 6)],
     "colour_always_must": True},
    {"id": "tshirt", "product": "t-shirt", "category": "Apparel > T-Shirts",
     "names": ["t-shirt", "tshirt", "t shirt", "polo t-shirt", "round neck t-shirt"],
     "specs": [spec("size", ["garment size"], choice([("S", ["s", "small"]), ("M", ["m", "medium"]), ("L", ["l", "large"]), ("XL", ["xl"]), ("XXL", ["xxl", "2xl"])]), "fit", 10),
               spec("colour", ["color"], colours(["Black", "White", "Red", "Blue", "Green", "Yellow", "Grey"]), "colour", 9),
               spec("fabric", ["material"], choice([("Cotton", ["cotton", "100% cotton"]), ("Polyester", ["polyester", "dri fit"]), ("Cotton Blend", ["cotton blend"])]), "grade", 6),
               spec("sleeve", ["sleeve length"], choice([("Half Sleeve", ["half sleeve"]), ("Full Sleeve", ["full sleeve"])]), "fit", 7),
               spec("brand", ["make"], brands(["Puma", "Nike", "Allen Solly", "Jockey", "US Polo"]), "brand_c", 5)],
     "colour_always_must": True},
]

QTY = [("{n} pcs", "{n} pcs"), ("{n} nos", "{n} nos"), ("qty {n}", "{n} pcs"), ("{n} units", "{n} units"),
       ("{n} pieces", "{n} pcs"), ("{n} boxes", "{n} boxes")]
