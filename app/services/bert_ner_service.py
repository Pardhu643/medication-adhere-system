from transformers import pipeline

ner_pipeline = pipeline("ner", model="d4data/biomedical-ner-all", aggregation_strategy="simple")

def extract_medicines_bert(text):
    entities = ner_pipeline(text)
    return list(set([e['word'].lower() for e in entities if e['entity_group'] in ['DRUG','CHEMICAL']]))
