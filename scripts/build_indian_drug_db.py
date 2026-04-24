import pandas as pd
import re
import json

INPUT_FILE = "app/data/updated_indian_medicine_data.csv"
OUTPUT_FILE = "app/data/indian_drug_map.json"
def normalize(text):
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_generic(salt):
    if not isinstance(salt, str):
        return None

    # take first salt only (important for combos)
    parts = salt.split("+")
    first = parts[0]

    # remove dosage (500mg etc)
    first = re.sub(r'\(.*?\)', '', first)

    return normalize(first)

def extract_brand(name):
    if not isinstance(name, str):
        return None

    name = normalize(name)

    # remove strength like 650, 500, etc
    name = re.sub(r'\b\d+\b', '', name)

    # remove forms
    name = re.sub(r'\b(tablet|tab|capsule|syrup|injection|cream)\b', '', name)

    return name.strip()

def build_db():
    df = pd.read_csv(INPUT_FILE)

    brand_to_generic = {}

    for _, row in df.iterrows():
        brand = extract_brand(row.get("name"))
        generic = extract_generic(row.get("salt_composition"))

        if not brand or not generic:
            continue

        # keep shortest clean brand (avoid duplicates like "dolo 650 tablet")
        if brand not in brand_to_generic:
            brand_to_generic[brand] = generic

    print("✅ Total brands:", len(brand_to_generic))

    # save
    with open(OUTPUT_FILE, "w") as f:
        json.dump(brand_to_generic, f, indent=2)

    print("✅ Saved to", OUTPUT_FILE)


if __name__ == "__main__":
    build_db()