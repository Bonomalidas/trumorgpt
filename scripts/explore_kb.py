from app.dbpedia import sparql

for cls in ["Disease", "Drug"]:
    n = sparql(f"SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE {{ ?s a dbo:{cls} }}")[0]["n"]["value"]
    print(f"\n{cls}: {n} pages in DBpedia. Most common links from them:")
    rows = sparql(f"""
        SELECT ?p (COUNT(*) AS ?n) WHERE {{
          ?s a dbo:{cls} . ?s ?p ?o .
          FILTER(STRSTARTS(STR(?p), "http://dbpedia.org/ontology/") && isIRI(?o)
                 && STRSTARTS(STR(?o), "http://dbpedia.org/resource/"))
        }} GROUP BY ?p ORDER BY DESC(?n) LIMIT 25""")
    for r in rows:
        print(f"  {r['n']['value']:>8}  {r['p']['value'].rsplit('/', 1)[-1]}")
