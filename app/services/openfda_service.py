import requests

def get_drug_info(drug):
    try:
        res = requests.get(f"https://api.fda.gov/drug/label.json?search={drug}&limit=1").json()
        result = res["results"][0]
        return {
            "use": result.get("purpose", ["N/A"])[0],
            "side_effects": result.get("warnings", ["N/A"])[0]
        }
    except:
        return {"use": "N/A", "side_effects": "N/A"}
