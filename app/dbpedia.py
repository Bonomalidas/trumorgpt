"""Stage 2: pull medical facts out of DBpedia (a knowledge graph built from Wikipedia) with SPARQL."""
import json
import re
import time

import requests
from tqdm import tqdm

ENDPOINT = "https://dbpedia.org/sparql"
MEDICAL_TYPES = ["Disease", "Drug"]


def sparql(query):
    r = requests.get(
        ENDPOINT,
        params={"query": query, "format": "application/sparql-results+json"},
        headers={"User-Agent": "trumorgpt-student-project"},
        timeout=180,
    )
    r.raise_for_status()
    return r.json()["results"]["bindings"]


def clean_name(uri):
    """http://dbpedia.org/resource/Lung_cancer -> 'lung cancer'; ontology/hasSymptom -> 'has symptom'."""
    s = uri.rsplit("/", 1)[-1].replace("_", " ")
    s = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", s)          # camelCase -> camel case
    return re.sub(r"\s+", " ", s).strip().lower()


def find_health_entities(limit=2000, page=500):
    """Pages that DBpedia itself types as a Disease or a Drug."""
    types = " ".join(f"dbo:{t}" for t in MEDICAL_TYPES)
    entities = []
    for offset in range(0, limit, page):
        query = f"""
        SELECT DISTINCT ?s WHERE {{
          VALUES ?t {{ {types} }}
          ?s a ?t .
          FILTER(STRSTARTS(STR(?s), "http://dbpedia.org/resource/"))
        }} ORDER BY ?s LIMIT {min(page, limit - offset)} OFFSET {offset}"""
        rows = sparql(query)
        if not rows:
            break
        entities += [row["s"]["value"] for row in rows]
    return entities


def fetch_triples(entities, batch=40):
    """For each entity, links to any other Wikipedia page. Generic page links become 'related to'."""
    types = " ".join(f"dbo:{t}" for t in MEDICAL_TYPES)
    triples = set()
    for i in tqdm(range(0, len(entities), batch), desc="DBpedia facts"):
        values = " ".join(f"<{e}>" for e in entities[i:i + batch])
        query = f"""
        SELECT ?s ?p ?o WHERE {{
          VALUES ?s {{ {values} }}
          ?s ?p ?o .
          FILTER(STRSTARTS(STR(?p), "http://dbpedia.org/ontology/"))
          FILTER(isIRI(?o) && STRSTARTS(STR(?o), "http://dbpedia.org/resource/"))
        }}"""
        for row in sparql(query):
            rel = clean_name(row["p"]["value"])
            if rel == "wiki page wiki link":
                rel = "related to"
            triples.add((clean_name(row["s"]["value"]), rel, clean_name(row["o"]["value"])))
        time.sleep(0.3)                                  # be polite to a free public server
    return sorted(triples)


def save_triples(triples, path):
    path.write_text("\n".join(json.dumps(t) for t in triples), encoding="utf-8")


def load_triples(path):
    return [tuple(json.loads(line)) for line in path.read_text(encoding="utf-8").splitlines()]

