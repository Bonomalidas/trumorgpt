import sys

from app import config
from app.evaluate import llm_only, run, summarize

mode = sys.argv[1] if len(sys.argv) > 1 else "graph"          # graph = our system, llm = baseline without the graph
limit = int(sys.argv[2]) if len(sys.argv) > 2 else None
if mode == "graph":
    from app.verdict import check_claim as checker
else:
    checker = llm_only

claims = config.DATA_DIR / "eval_claims.csv"
if limit:                                                      # quick trial on the first N claims
    import pandas as pd
    small = config.DATA_DIR / "eval_claims_small.csv"
    pd.read_csv(claims, dtype=str).head(limit).to_csv(small, index=False)
    claims = small
out = run(claims, checker, config.DATA_DIR / f"results_{mode}{'_small' if limit else ''}.csv")
print("\nRESULT", mode)
for k, v in summarize(out).items():
    print(f"  {k}: {v}")

