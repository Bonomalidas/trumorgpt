"""Stage 4a: claim -> triples -> graph evidence -> LLM verdict (True / False / Undetermined)."""
from app.kb import KB
from app.llm import chat
from app.triples import extract_triples, parse_json

PROMPT = """You are a careful health fact-checker.
Claim: {claim}

Background from a Wikipedia knowledge graph. It is incomplete: news events and specific facts
usually have no entry. A missing link is NOT evidence against a claim. A direct link only shows
the two topics are related, not that the claim is true. Use it as a minor hint.
{evidence}

Decide mainly from your own knowledge. Answer True or False whenever you can judge;
use Undetermined only if you truly cannot.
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
    link = f"directly linked ({s['relation']})" if s["direct"] else "no direct link (says nothing either way)"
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
