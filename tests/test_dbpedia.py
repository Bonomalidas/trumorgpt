from app import dbpedia


def test_clean_name():
    assert dbpedia.clean_name("http://dbpedia.org/resource/Lung_cancer") == "lung cancer"
    assert dbpedia.clean_name("http://dbpedia.org/ontology/hasSymptom") == "has symptom"


def test_fetch_triples_dedupes_and_cleans(monkeypatch):
    def fake_sparql(query):
        row = {"s": {"value": "http://dbpedia.org/resource/Smoking"},
               "p": {"value": "http://dbpedia.org/ontology/cause"},
               "o": {"value": "http://dbpedia.org/resource/Lung_cancer"}}
        return [row, row]
    monkeypatch.setattr(dbpedia, "sparql", fake_sparql)
    monkeypatch.setattr(dbpedia.time, "sleep", lambda s: None)
    assert dbpedia.fetch_triples(["http://dbpedia.org/resource/Smoking"]) == [("smoking", "cause", "lung cancer")]


def test_save_and_load_roundtrip(tmp_path):
    t = [("a", "b", "c"), ("d", "e", "f")]
    dbpedia.save_triples(t, tmp_path / "kb.jsonl")
    assert dbpedia.load_triples(tmp_path / "kb.jsonl") == t
