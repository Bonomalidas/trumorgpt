import sys
import time

from app import config
from app.decisive import judge_graph, judge_plain
from app.evaluate import run, summarize

mode = sys.argv[1] if len(sys.argv) > 1 else "plain"      # plain = LLM only, graph = LLM + knowledge graph
base = judge_graph if mode == "graph" else judge_plain


def fn(claim, tries=6):
    for i in range(tries):
        try:
            out = base(claim)
            time.sleep(2.5)                  # stay under the rate limit
            return out
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 ** (i + 1))         # wait 2, 4, 8, 16, 32 seconds


out = run(config.DATA_DIR / "eval_claims.csv", fn, config.DATA_DIR / f"results_v3_{mode}.csv")
print(f"\nRESULT v3 {mode} (forced True/False)")
for k, v in summarize(out).items():
    print(f"  {k}: {v}")
