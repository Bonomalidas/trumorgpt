"""Stage 3: the knowledge base in memory, plus the graph-overlap score."""
import json
from collections import defaultdict
from urllib.parse import quote

from app import config
from app.dbpedia import clean_name, load_triples, sparql

KB_FILE = config.DATA_DIR / "kb_triples.jsonl"
LIVE_FILE = config.DATA_DIR / "live_cache.json"


def _candidates(name):
    """'covid-19' -> page names to try, because Wikipedia titles are case-sensitive."""
    base = name.strip()
    forms = dict.fromkeys([base, base.capitalize(), base.title(), base.upper()])
    return ["http://dbpedia.org/resource/" + quote(f.replace(" ", "_"), safe="_-()") for f in forms]


class KB:
    def __init__(self, triples=(), live_file=LIVE_FILE):
        self.heads = set()
        self.nbrs = defaultdict(set)              # entity -> names of everything linked to it
        self.rels = {}                            # (a, b) -> relation name
        self.live_file = live_file
        self.live = {}                            # entity -> [[relation, other], ...] fetched live
        for h, r, t in triples:
            self.heads.add(h)
            self._add(h, r, t)
        if live_file and live_file.exists():
            self.live = json.loads(live_file.read_text(encoding="utf-8"))
            for h, pairs in self.live.items():
                for r, t in pairs:
                    self._add(h, r, t)

    @classmethod
    def load(cls, path=KB_FILE, live_file=LIVE_FILE):
        return cls(load_triples(path) if path.exists() else [], live_file)

    def _add(self, h, r, t):
        self.nbrs[h].add(t)
        self.nbrs[t].add(h)
        self.rels[(h, t)] = r

    def ensure(self, entity):
        """If the KB knows nothing about this entity, ask DBpedia once and remember the answer."""
        if entity in self.live or entity in self.heads:
            return
        values = " ".join(f"<{u}>" for u in _candidates(entity))
        rows = sparql(f"""
            SELECT DISTINCT ?p ?o WHERE {{
              VALUES ?s0 {{ {values} }}
              ?s0 dbo:wikiPageRedirects? ?s . ?s ?p ?o .
              FILTER(STRSTARTS(STR(?p), "http://dbpedia.org/ontology/"))
              FILTER(isIRI(?o) && STRSTARTS(STR(?o), "http://dbpedia.org/resource/"))
            }} LIMIT 5000""")
        pairs = []
        for row in rows:
            rel = clean_name(row["p"]["value"])
            if rel in ("wiki page redirects", "wiki page disambiguates"):
                continue
            pairs.append([("related to" if rel == "wiki page wiki link" else rel),
                          clean_name(row["o"]["value"])])
        self.live[entity] = pairs
        for r, t in pairs:
            self._add(entity, r, t)
        if self.live_file:
            self.live_file.write_text(json.dumps(self.live), encoding="utf-8")

    def score(self, head, tail):
        """How strongly does the knowledge graph connect these two things?"""
        self.ensure(head)
        self.ensure(tail)
        nh, nt = self.nbrs.get(head, set()), self.nbrs.get(tail, set())
        union = nh | nt
        shared = nh & nt
        return {
            "known": bool(nh) and bool(nt),
            "direct": tail in nh or head in nt,
            "relation": self.rels.get((head, tail)) or self.rels.get((tail, head)),
            "jaccard": round(len(shared) / len(union), 3) if union else 0.0,
            "shared": sorted(shared)[:8],
        }

