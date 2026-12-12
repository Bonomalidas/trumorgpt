"""Stage 8a: force a True/False decision, because the ground truth only has True and False."""
from app.llm import chat
from app.triples import extract_triples, parse_json
from app.verdict import describe, get_kb

RULES = """The claim may be a medical statement or a news report. Answer True if it is consistent with
medical consensus or credible reporting, and False if it is contradicted, exaggerated, a known myth,
or a hoax. You must choose True or False, even if unsure: pick the more likely one."""

PROMPT_PLAIN = """You are a careful health fact-checker.
Claim: {claim}

""" + RULES + """
Answer with JSON only: {{"verdict": "True" or "False", "reason": "one short sentence"}}"""

PROMPT_GRAPH = """You are a careful health fact-checker.
Claim: {claim}

Background from a Wikipedia knowledge graph. It is incomplete, and a missing link is NOT evidence
against a claim. A direct link only shows the topics are related. Use it as a minor hint.
{evidence}

""" + RULES + """
Answer with JSON only: {{"verdict": "True" or "False", "reason": "one short sentence"}}"""


def _parse(text):
    data = parse_json(text) or {}
    v = str(data.get("verdict", "")).strip().capitalize()
    return {"verdict": v if v in ("True", "False") else "Undetermined", "reason": data.get("reason", "")}


def judge_plain(claim):
    return _parse(chat(PROMPT_PLAIN.format(claim=claim), max_tokens=2000))


def judge_graph(claim, kb=None):
    kb = kb or get_kb()
    ex = extract_triples(claim)
    lines = [describe(h, r, t, kb.score(h, t)) for h, r, t in ex["triples"]]
    if ex["polarity"] == "negated":
        lines.append("Note: the claim is NEGATED. It says the relation does NOT hold.")
    evidence = "\n".join(lines) or "- no usable facts were found in the claim."
    return _parse(chat(PROMPT_GRAPH.format(claim=claim, evidence=evidence), max_tokens=2000))
