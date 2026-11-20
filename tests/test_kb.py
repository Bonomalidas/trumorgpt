from app import kb as kbmod
from app.kb import KB


def test_direct_link_and_overlap():
    kb = KB([("smoking", "related to", "lung cancer"), ("smoking", "related to", "tobacco"),
             ("lung cancer", "related to", "tobacco")], live_file=None)
    s = kb.score("smoking", "lung cancer")
    assert s["direct"] and s["known"] and s["shared"] == ["tobacco"]
    assert s["jaccard"] == 0.333


def test_unrelated_entities_score_zero():
    kb = KB([("a", "x", "b"), ("c", "x", "d")], live_file=None)
    s = kb.score("a", "c")
    assert not s["direct"] and s["jaccard"] == 0.0


def test_live_lookup_fills_gap_once(monkeypatch, tmp_path):
    calls = []

    def fake(query):
        calls.append(query)
        return [{"p": {"value": "http://dbpedia.org/ontology/wikiPageWikiLink"},
                 "o": {"value": "http://dbpedia.org/resource/Lung_cancer"}}]
    monkeypatch.setattr(kbmod, "sparql", fake)
    kb = KB([("lung cancer", "x", "cancer")], live_file=tmp_path / "live.json")
    assert kb.score("smoking", "lung cancer")["direct"]
    kb.score("smoking", "lung cancer")
    assert len(calls) == 1                                  # asked DBpedia only once
    assert KB([], live_file=tmp_path / "live.json").score("smoking", "lung cancer")["direct"]  # remembered on disk


def test_entity_seen_only_as_target_still_gets_live_lookup(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(kbmod, "sparql", lambda q: calls.append(q) or [])
    kb = KB([("drug x", "related to", "lung cancer")], live_file=tmp_path / "l.json")
    kb.score("smoking", "lung cancer")
    assert len(calls) == 2                                  # both smoking AND lung cancer were looked up
