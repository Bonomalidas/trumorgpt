from app.dbpedia import sparql

names = ["COVID-19", "Lung_cancer", "Smoking", "Vitamin_C", "Influenza", "Cancer", "Face_masks"]
values = " ".join("dbr:" + n for n in names)
rows = sparql("SELECT ?s ?t WHERE { VALUES ?s { " + values + " } "
              "OPTIONAL { ?s a ?t . FILTER(?t IN (dbo:Disease, dbo:Drug)) } }")
for r in rows:
    print(r["s"]["value"].rsplit("/", 1)[-1], "->", r["t"]["value"].rsplit("/", 1)[-1] if "t" in r else "not typed Disease/Drug")
