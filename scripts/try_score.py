import sys

from app.kb import KB
from app.triples import extract_triples

claim = " ".join(sys.argv[1:]) or "Vitamin C cures COVID-19"
print(claim)
kb = KB.load()
result = extract_triples(claim)
print("claim as triples:", result)
for h, r, t in result["triples"]:
    print(f"\n({h}) -- {r} -- ({t})")
    for k, v in kb.score(h, t).items():
        print(f"  {k}: {v}")
