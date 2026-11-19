from app import triples


def test_parse_json_handles_chatty_output_and_trailing_comma():
    text = 'Sure! Here you go:\n{"triples": [["a","b","c"],], "polarity": "negated"}\nHope that helps.'
    assert triples.parse_json(text)["polarity"] == "negated"


def test_parse_json_returns_empty_on_garbage():
    assert triples.parse_json("no json here") == {}


def test_extract_triples_cleans_and_dedupes(monkeypatch):
    fake = '{"triples": [["Vitamin C","cures","COVID-19"], ["vitamin c","cures","covid-19"], ["bad"]], "polarity": "Affirmed"}'
    monkeypatch.setattr(triples, "chat", lambda prompt: fake)
    out = triples.extract_triples("Vitamin C cures COVID-19")
    assert out == {"triples": [("vitamin c", "cures", "covid-19")], "polarity": "affirmed"}
