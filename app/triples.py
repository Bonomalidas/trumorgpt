"""Stage 1: turn a claim into knowledge-graph triples (subject, relation, object)."""
import json
import re

from app.llm import chat

PROMPT = """Convert the health claim into knowledge-graph triples (head, relation, tail).
Rules: short canonical entity names; a short present-tense relation phrase (e.g. "prevents", "causes", "treats");
at most 4 triples. If the claim is negated ("X does not prevent Y"), output the POSITIVE triple (X, prevents, Y)
and set polarity to "negated". Output JSON only, nothing else.

Examples
CLAIM: Moderna's vaccine prevents COVID and Pfizer's treats cancer.
{"triples": [["Moderna vaccine","prevents","COVID-19"],["Pfizer vaccine","treats","cancer"]], "polarity": "affirmed"}
CLAIM: Face masks do not protect against COVID-19.
{"triples": [["face masks","protect against","COVID-19"]], "polarity": "negated"}
CLAIM: Smoking is a leading cause of lung cancer.
{"triples": [["smoking","causes","lung cancer"]], "polarity": "affirmed"}

CLAIM: """


def parse_json(text):
    """LLMs sometimes wrap JSON in prose or leave a trailing comma. Be forgiving."""
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    for candidate in (m.group(0), re.sub(r",\s*([}\]])", r"\1", m.group(0))):
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass
    return {}


def extract_triples(claim):
    data = parse_json(chat(PROMPT + claim.replace("\n", " ")))
    triples = []
    for t in data.get("triples", []):
        if isinstance(t, (list, tuple)) and len(t) == 3 and all(isinstance(x, str) for x in t):
            triples.append(tuple(x.strip().lower() for x in t))
    return {"triples": list(dict.fromkeys(triples)),       # drop duplicates, keep order
            "polarity": str(data.get("polarity", "affirmed")).lower()}
