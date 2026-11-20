"""Stage 4a: claim -> triples -> graph evidence -> LLM verdict (True / False / Undetermined)."""
from app.kb import KB
from app.llm import chat
from app.triples import extract_triples, parse_json

PROMPT = """You are a careful health fact-checker.
Claim: {claim}

Evidence from a Wikipedia knowledge graph. A direct link means the two topics are connected on
Wikipedia, which shows they are related but does NOT by itself show the claim is true.
No link is a weak sign the claim is unsupported.
{evidence}

Use the evidence together with your own medical knowledge.
Answer with JSON only: {{"verdict": "True" or "False" or "Undetermined", "reason": "one short sentence"}}"""

_kb = None


def get_kb():
    global _kb
    if _kb is None:
        _kb = KB.load()
    return _kb


def describe(head, rel, tail, s):
    if not s["known"]:
        return f"- ({head}) -- {rel} -- ({tail}): at least one of these is missing from the graph."
    link = f"directly linked ({s['relation']})" if s["direct"] else "NO direct link"
    shared = ", ".join(s["shared"][:6]) or "none"
    return f"- ({head}) -- {rel} -- ({tail}): {link}; overlap {s['jaccard']}; shared topics: {shared}"


def check_claim(claim, kb=None):
    kb = kb or get_kb()
    extracted = extract_triples(claim)
    scores = [kb.score(h, t) for h, r, t in extracted["triples"]]
    lines = [describe(h, r, t, s) for (h, r, t), s in zip(extracted["triples"], scores)]
    if extracted["polarity"] == "negated":
        lines.append("Note: the claim is NEGATED. It says the relation does NOT hold.")
    evidence = "\n".join(lines) or "- no usable facts were found in the claim."
    data = parse_json(chat(PROMPT.format(claim=claim, evidence=evidence), max_tokens=2000)) or {}
    verdict = str(data.get("verdict", "Undetermined")).strip().capitalize()
    if verdict not in ("True", "False", "Undetermined"):
        verdict = "Undetermined"
    return {"claim": claim, "verdict": verdict, "reason": data.get("reason", ""),
            "triples": extracted["triples"], "polarity": extracted["polarity"],
            "evidence": evidence}
