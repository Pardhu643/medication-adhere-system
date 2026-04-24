import importlib
import numpy as np
import re
import easyocr
import requests
import json
from rapidfuzz import process, fuzz

# ================= INIT =================
try:
    cv2 = importlib.import_module("cv2")
except ImportError:
    raise ImportError("opencv-python is required")

reader = easyocr.Reader(['en'], gpu=False)

# ================= LOAD INDIAN DB =================
try:
    with open("app/data/indian_drug_map.json", "r") as f:
        BRAND_TO_GENERIC = json.load(f)
    print(f"✅ Loaded Indian DB: {len(BRAND_TO_GENERIC)} brands")
except:
    BRAND_TO_GENERIC = {}
    print("⚠️ Indian drug DB not loaded")

# ================= RXNORM CACHE =================
RX_CACHE = {}

# ================= OCR FIXES =================
OCR_FIXES = {
    "do": "dolo",
    "dol": "dolo",
    "doloo": "dolo",
    "do?": "dolo",
    "grlinctus": "grilinctus",
    "getinctus": "grilinctus",
}

# ================= PREPROCESS =================
def preprocess_image(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    gray = clahe.apply(gray)
    gray = cv2.resize(gray, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    return gray

# ================= OCR =================
def extract_text(image):
    try:
        results = reader.readtext(image)
        results = sorted(results, key=lambda x: x[0][0][1])

        lines, current, last_y = [], [], None

        for (bbox, text, prob) in results:
            if prob < 0.35:
                continue

            y = bbox[0][1]

            if last_y is None or abs(y - last_y) < 25:
                current.append(text)
            else:
                lines.append(" ".join(current))
                current = [text]

            last_y = y

        if current:
            lines.append(" ".join(current))

        return "\n".join(lines)

    except Exception as e:
        print("OCR ERROR:", e)
        return ""

# ================= CLEAN =================
def clean_text(text):
    text = text.lower()

    for k, v in OCR_FIXES.items():
        text = text.replace(k, v)

    text = re.sub(r'[^a-zA-Z0-9\s\n]', '', text)
    return text

# ================= MED LINES =================
def get_med_lines(text):
    return [
        line.strip()
        for line in text.split("\n")
        if re.search(r'\b(tab|cap|syp|sup|inj|sp)\b', line)
    ]

# ================= DOSAGE =================
def extract_dosage(line):
    match = re.search(r'(\d+)\s*(mg|ml)', line)
    return f"{match.group(1)} {match.group(2)}" if match else None

# ================= FREQUENCY =================
def extract_frequency(line):
    if "tds" in line:
        return "3 times a day"
    if "bd" in line:
        return "2 times a day"
    if "od" in line:
        return "once a day"
    if "hs" in line:
        return "at bedtime"
    return "unknown"

# ================= DURATION =================
def extract_duration(line):
    d = re.search(r'(\d+)\s*day', line)
    w = re.search(r'(\d+)\s*week', line)

    if d:
        return f"{d.group(1)} days"
    if w:
        return f"{w.group(1)} weeks"

    return "not specified"

# ================= SCHEDULE =================
def build_schedule(freq):
    if freq == "once a day":
        return ["09:00"]
    elif freq == "2 times a day":
        return ["09:00", "21:00"]
    elif freq == "3 times a day":
        return ["09:00", "15:00", "21:00"]
    elif freq == "at bedtime":
        return ["22:00"]
    return []

# ================= CANDIDATES =================
def extract_candidates(line):
    words = line.split()

    noise = {
        "tab", "cap", "syp", "sup", "inj", "sp",
        "tds", "od", "hs", "bd", "dsr", "ds", "bm"
    }

    words = [w for w in words if w not in noise]

    candidates = []

    for i in range(len(words)):
        candidates.append(words[i])
        if i + 1 < len(words):
            candidates.append(words[i] + " " + words[i + 1])

    return candidates

# ================= RXNORM =================
def get_rxnorm_data(drug):
    if drug in RX_CACHE:
        return RX_CACHE[drug]

    try:
        url = f"https://rxnav.nlm.nih.gov/REST/rxcui.json?name={drug}"
        res = requests.get(url, timeout=3)

        ids = res.json().get("idGroup", {}).get("rxnormId")
        if not ids:
            return None

        rx_id = ids[0]

        prop_url = f"https://rxnav.nlm.nih.gov/REST/rxcui/{rx_id}/properties.json"
        name_res = requests.get(prop_url, timeout=3)

        name = drug
        if name_res.status_code == 200:
            name = name_res.json()["properties"]["name"]

        RX_CACHE[drug] = (rx_id, name)
        return rx_id, name

    except:
        return None

# ================= MATCH =================
def match_drug(line):
    candidates = extract_candidates(line)

    best_brand, best_generic, best_score = None, None, 0

    for cand in candidates:
        match = process.extractOne(
            cand,
            BRAND_TO_GENERIC.keys(),
            scorer=fuzz.WRatio
        )

        if match:
            brand, score, _ = match

            if score > best_score:
                best_brand = brand
                best_generic = BRAND_TO_GENERIC[brand]
                best_score = score

    if best_score > 85:
        return best_brand, best_generic, best_score

    return None, None, 0

# ================= MAIN =================
def process_prescription(image_bytes):
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            return {"error": "Invalid image"}

        image = preprocess_image(image)

        raw_text = extract_text(image)
        print("\nOCR:\n", raw_text)

        if not raw_text.strip():
            return {"error": "OCR failed"}

        cleaned = clean_text(raw_text)
        med_lines = get_med_lines(cleaned)

        print("MED LINES:", med_lines)

        meds = []

        for line in med_lines:
            brand, generic, score = match_drug(line)
            if not generic:
                continue

            rx = get_rxnorm_data(generic)

            meds.append({
                "brand": brand,
                "generic": rx[1] if rx else generic,
                "rxnorm_id": rx[0] if rx else None,
                "dosage": extract_dosage(line),
                "frequency": extract_frequency(line),
                "duration": extract_duration(line),
                "schedule": build_schedule(extract_frequency(line)),
                "confidence": score
            })

        # ================= DEDUP =================
        unique = {}
        for m in meds:
            key = m["generic"]
            if key not in unique or m["confidence"] > unique[key]["confidence"]:
                unique[key] = m

        final_meds = list(unique.values())

        # ================= DEBUG OUTPUT =================
        print("\n========== FINAL OUTPUT ==========")
        print(json.dumps(final_meds, indent=2))

        return {
            "extracted_text": raw_text,
            "medicines": final_meds,
            "warnings": []
        }

    except Exception as e:
        print("PIPELINE ERROR:", e)
        return {"error": str(e)}