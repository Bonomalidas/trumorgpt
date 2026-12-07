from app import config
from app.evaluate import run, summarize
from app.llm import chat
from app.triples import parse_json

PROMPT = """You are a careful health fact-checker.
Claim: {claim}

Decide from your own knowledge. Answer True or False whenever you can judge;
use Undetermined only if you truly cannot.
Answer with JSON only: {{"verdict": "True" or "False" or "Undetermined", "reason": "one short sentence"}}"""


def judge(claim):
    data = parse_json(chat(PROMPT.format(claim=claim), max_tokens=2000)) or {}
    verdict = str(data.get("verdict", "Undetermined")).strip().capitalize()
    if verdict not in ("True", "False", "Undetermined"):
        verdict = "Undetermined"
    return {"verdict": verdict, "reason": data.get("reason", "")}


df = run(config.DATA_DIR / "eval_claims.csv", judge, config.DATA_DIR / "results_llm_v2.csv")
print("\nRESULT llm_v2 (same wording, no graph)")
for k, v in summarize(df).items():
    print(f"  {k}: {v}")
