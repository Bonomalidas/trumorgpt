import sys

from app.triples import extract_triples

claim = " ".join(sys.argv[1:]) or "Vitamin C cures COVID-19"
print(claim)
print(extract_triples(claim))
