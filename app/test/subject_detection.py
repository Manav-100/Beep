import spacy

# Load transformer-based model
nlp = spacy.load("en_core_web_trf")

def has_subject(sentence: str) -> bool:
    doc = nlp(sentence)
    for token in doc:
        if token.dep_ in ("nsubj", "nsubjpass"):
            return True
    return False

# Test cases
examples = [
    "The user submitted a request.",      # ✅ has subject
    "Please submit your request now.",    # ❌ no subject
    "The file was deleted by the system." # ✅ passive subject
]

for sent in examples:
    print(f"'{sent}' → Subject Present? {has_subject(sent)}")
