import pandas as pd

from app import config

a = pd.read_csv(config.DATA_DIR / "results_llm.csv", dtype=str, keep_default_na=False)
b = pd.read_csv(config.DATA_DIR / "results_graph.csv", dtype=str, keep_default_na=False)
m = a.merge(b, on=["claim", "label"], suffixes=("_llm", "_graph"))
m["llm_ok"] = m["verdict_llm"].str.lower() == m["label"]
m["graph_ok"] = m["verdict_graph"].str.lower() == m["label"]

print("both right:", int((m.llm_ok & m.graph_ok).sum()), "| only LLM right:", int((m.llm_ok & ~m.graph_ok).sum()),
      "| only graph right:", int((~m.llm_ok & m.graph_ok).sum()), "| both wrong:", int((~m.llm_ok & ~m.graph_ok).sum()))
print("\nGraph verdict by true label:\n", pd.crosstab(m["label"], m["verdict_graph"]).to_string())
print("\nLLM-only verdict by true label:\n", pd.crosstab(m["label"], m["verdict_llm"]).to_string())

print("\n--- claims where only the LLM was right (graph hurt) ---")
for r in m[m.llm_ok & ~m.graph_ok].head(12).itertuples():
    print(f"\n[{r.label}] {r.claim[:110]}\n   LLM: {r.verdict_llm}   GRAPH: {r.verdict_graph}  - {r.reason_graph[:110]}")
print("\n--- claims where only the graph was right ---")
for r in m[~m.llm_ok & m.graph_ok].head(5).itertuples():
    print(f"\n[{r.label}] {r.claim[:110]}\n   LLM: {r.verdict_llm}   GRAPH: {r.verdict_graph}")
