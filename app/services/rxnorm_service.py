import requests

def get_rxnorm(drug):
    try:
        res = requests.get(f"https://rxnav.nlm.nih.gov/REST/rxcui.json?name={drug}").json()
        rx_id = res.get("idGroup", {}).get("rxnormId", [None])[0]
        return rx_id, drug
    except:
        return None, drug
