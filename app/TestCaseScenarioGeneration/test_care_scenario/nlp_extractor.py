import spacy
from spacy.tokens import Doc
from typing import List, Dict, Any

# Load spaCy model (English) from correct relative path
import os
# Use a relative path for the spaCy model
model_dir = os.path.join(os.path.dirname(__file__), "..", "..", "..", "en_core_web_sm-3.7.1", "en_core_web_sm-3.7.1", "en_core_web_sm", "en_core_web_sm-3.7.1")
nlp = spacy.load(model_dir)

def extract_entities_and_relations(text: str) -> Dict[str, Any]:
    """
    Extract entities, actions, endpoints, and relationships from text using spaCy.
    Returns a dictionary with lists of entities, actions, endpoints, and relations.
    """
    doc = nlp(text)
    entities = []
    actions = []
    endpoints = []
    relations = []

    # Named Entity Recognition
    for ent in doc.ents:
        entities.append({"text": ent.text, "label": ent.label_})

    # Extract verbs (actions)
    for token in doc:
        if token.pos_ == "VERB":
            actions.append(token.lemma_)

    # Simple endpoint extraction (look for patterns like /api, /accounts, etc.)
    for token in doc:
        if token.text.startswith("/") and len(token.text) > 1:
            endpoints.append(token.text)

    # Dependency parsing for relations
    for token in doc:
        if token.dep_ in ("nsubj", "dobj", "prep"):
            relations.append({
                "text": token.text,
                "dep": token.dep_,
                "head": token.head.text
            })

    return {
        "entities": entities,
        "actions": actions,
        "endpoints": endpoints,
        "relations": relations
    }

# Example usage:
if __name__ == "__main__":
    sample_text = "A third-party service provider calls the /accounts endpoint to retrieve account details using OAuth 2.0 authentication."
    result = extract_entities_and_relations(sample_text)
    print(result)
