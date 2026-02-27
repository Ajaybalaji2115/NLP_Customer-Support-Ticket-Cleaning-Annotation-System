"""
Module 3: Named Entity Recognition (NER)
=========================================
Extracts named entities from ticket text using spaCy.

Entity types extracted:
- ORG      : Organizations (PayPal, AWS, Stripe, etc.)
- PRODUCT  : Product/plan names
- DATE     : Dates and time references
- PERSON   : Customer or agent names
- MONEY    : Monetary amounts ($49.99, etc.)
- GPE      : Geopolitical entities (countries, cities)
- CARDINAL : Numbers that may be relevant (order numbers, etc.)
"""

import spacy

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    raise OSError(
        "spaCy model 'en_core_web_sm' not found.\n"
        "Run: python -m spacy download en_core_web_sm"
    )

# Entity types we care about
RELEVANT_ENTITY_TYPES = {"ORG", "PRODUCT", "DATE", "PERSON", "MONEY", "GPE", "CARDINAL", "TIME"}


def extract_entities(text: str) -> list:
    """
    Extract named entities from text using spaCy NER.

    Args:
        text: Cleaned ticket text

    Returns:
        List of dicts: [{"text": "PayPal", "label": "ORG"}, ...]
    """
    if not text:
        return []

    doc = nlp(text)
    entities = []
    seen = set()  # Avoid duplicates

    for ent in doc.ents:
        if ent.label_ in RELEVANT_ENTITY_TYPES:
            key = (ent.text.lower(), ent.label_)
            if key not in seen:
                seen.add(key)
                entities.append({
                    "text": ent.text,
                    "label": ent.label_,
                    "description": spacy.explain(ent.label_)
                })

    return entities


def format_entities(entities: list) -> str:
    """
    Format entities list as a readable string for CSV export.
    e.g. "PayPal(ORG) | January 5th(DATE) | $49.99(MONEY)"
    """
    if not entities:
        return "NONE"
    return " | ".join([f"{e['text']}({e['label']})" for e in entities])


def get_entity_summary(entities: list) -> dict:
    """
    Summarize entities by type.
    Returns dict: {"ORG": ["PayPal"], "DATE": ["January 5th"], ...}
    """
    summary = {}
    for e in entities:
        label = e["label"]
        if label not in summary:
            summary[label] = []
        summary[label].append(e["text"])
    return summary


def run_ner(text: str) -> dict:
    """
    Full NER pipeline for a single ticket.

    Returns:
        dict with:
            - entities: list of entity dicts
            - entities_str: formatted string for CSV
            - entity_summary: grouped by type
    """
    entities = extract_entities(text)
    return {
        "entities": entities,
        "entities_str": format_entities(entities),
        "entity_summary": get_entity_summary(entities)
    }


if __name__ == "__main__":
    sample = "i was charged 49.99 by paypal on january 5th for my order at amazon"
    result = run_ner(sample)
    print("Entities     :", result["entities"])
    print("Formatted    :", result["entities_str"])
    print("By Type      :", result["entity_summary"])
