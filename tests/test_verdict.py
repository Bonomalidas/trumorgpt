from app import kb as kbmod
from app import verdict
from app.kb import KB


def test_verdict_pipeline_with_fake_llm(monkeypatch):
    monkeypatch.setattr(kbmod, "sparql", lambda q: [])
    monkeypatch.setattr(verdict, "extract_triples",
                        lambda c: {"triples": [("smoking", "causes", "lung cancer")], "polarity": "affirmed"})
    seen = {}

    def fake_chat(prompt, **kw):
        seen["prompt"] = prompt
        return '```json\n{"verdict": "true", "reason": "well established"}\n```'
    monkeypatch.setattr(verdict, "chat", fake_chat)
    kb = KB([("smoking", "related to", "lung cancer")], live_file=None)
    r = verdict.check_claim("Smoking causes lung cancer", kb=kb)
    assert r["verdict"] == "True"
    assert "directly linked" in seen["prompt"]


def test_garbage_llm_answer_becomes_undetermined(monkeypatch):
    monkeypatch.setattr(verdict, "extract_triples", lambda c: {"triples": [], "polarity": "affirmed"})
    monkeypatch.setattr(verdict, "chat", lambda p, **kw: "I cannot say")
    assert verdict.check_claim("x", kb=KB([], live_file=None))["verdict"] == "Undetermined"
