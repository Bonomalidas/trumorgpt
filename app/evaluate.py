"""Stage 4c: run claims through a checker and measure accuracy. Resumable: finished claims are kept."""
import pandas as pd
from tqdm import tqdm

from app.llm import chat
from app.triples import parse_json

BASELINE_PROMPT = """You are a careful health fact-checker.
Claim: {claim}
Use your own medical knowledge.
Answer with JSON only: {{"verdict": "True" or "False" or "Undetermined", "reason": "one short sentence"}}"""


def llm_only(claim):
    data = parse_json(chat(BASELINE_PROMPT.format(claim=claim), max_tokens=2000)) or {}
    v = str(data.get("verdict", "Undetermined")).strip().capitalize()
    return {"verdict": v if v in ("True", "False", "Undetermined") else "Undetermined",
            "reason": data.get("reason", "")}


def run(claims_csv, checker, out_csv):
    df = pd.read_csv(claims_csv, dtype=str)
    done = {}
    if out_csv.exists():
        old = pd.read_csv(out_csv, dtype=str, keep_default_na=False)
        done = {r.claim: r for r in old.itertuples() if r.verdict != "Error"}
    rows = []
    for r in tqdm(df.itertuples(), total=len(df), desc="claims"):
        if r.claim in done:
            rows.append({"claim": r.claim, "label": r.label, "verdict": done[r.claim].verdict,
                         "reason": done[r.claim].reason})
            continue
        try:
            res = checker(r.claim)
            rows.append({"claim": r.claim, "label": r.label, "verdict": res["verdict"], "reason": res["reason"]})
        except Exception as e:                           # rate limit, network... keep going, retry on next run
            rows.append({"claim": r.claim, "label": r.label, "verdict": "Error", "reason": str(e)[:100]})
        pd.DataFrame(rows).to_csv(out_csv, index=False)
    out = pd.DataFrame(rows)
    out.to_csv(out_csv, index=False)
    return out


def summarize(df):
    pred = df["verdict"].str.lower()
    ok = pred == df["label"].str.lower()
    decided = pred.isin(["true", "false"])
    return {
        "claims": len(df),
        "errors": int((pred == "error").sum()),
        "undetermined": int((pred == "undetermined").sum()),
        "accuracy": round(float(ok.mean()), 3),
        "accuracy_when_decided": round(float(ok[decided].mean()), 3) if decided.any() else None,
        "true_claims_right": round(float(ok[df["label"] == "true"].mean()), 3),
        "false_claims_right": round(float(ok[df["label"] == "false"].mean()), 3),
    }

