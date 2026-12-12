import math

import pandas as pd

from app import config

g = pd.read_csv(config.DATA_DIR / "results_graph_100.csv", dtype=str, keep_default_na=False)
b = pd.read_csv(config.DATA_DIR / "results_llm_v2_100.csv", dtype=str, keep_default_na=False)
m = g.merge(b, on=["claim", "label"], suffixes=("_graph", "_llm"))
print(f"claims in graph file: {len(g)}, in LLM file: {len(b)}, matching claims: {len(m)}")
if len(m) < len(g):
    print("WARNING: the two files are NOT on the same claims, so this comparison is not valid.")
gr = m["verdict_graph"].str.lower() == m["label"]
lr = m["verdict_llm"].str.lower() == m["label"]
both, g_only, l_only = int((gr & lr).sum()), int((gr & ~lr).sum()), int((~gr & lr).sum())
neither = int((~gr & ~lr).sum())
print(f"both right: {both} | only graph right: {g_only} | only LLM right: {l_only} | both wrong: {neither}")
print(f"graph accuracy: {gr.mean():.3f} | LLM-only accuracy: {lr.mean():.3f}")
n, k = g_only + l_only, min(g_only, l_only)
p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0
print(f"sign test p-value (two-sided): {p:.3f}  ({'significant' if p < 0.05 else 'NOT significant'} at 0.05)")
