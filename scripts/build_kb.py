import sys

from app import config
from app.dbpedia import fetch_triples, find_health_entities, save_triples

limit = int(sys.argv[1]) if len(sys.argv) > 1 else 200      # start small, then raise it
entities = find_health_entities(limit=limit)
print(len(entities), "health entities found; first five:", entities[:5])

triples = fetch_triples(entities)
out = config.DATA_DIR / "kb_triples.jsonl"
save_triples(triples, out)
print(len(triples), "triples saved to", out)
print("sample:", triples[:5])
