import pandas as pd

from app.evaluate import run, summarize


def test_run_resumes_and_survives_errors(tmp_path):
    csv = tmp_path / "c.csv"
    pd.DataFrame({"claim": ["a", "b", "c"], "label": ["true", "false", "true"]}).to_csv(csv, index=False)
    out = tmp_path / "o.csv"
    calls = []

    def flaky(claim):
        calls.append(claim)
        if claim == "b" and calls.count("b") == 1:
            raise RuntimeError("429 too many requests")
        return {"verdict": "True", "reason": "r"}
    first = run(csv, flaky, out)
    assert list(first["verdict"]) == ["True", "Error", "True"]
    second = run(csv, flaky, out)
    assert calls == ["a", "b", "c", "b"]                     # only the failed claim was retried
    assert list(second["verdict"]) == ["True", "True", "True"]


def test_summary_numbers():
    df = pd.DataFrame({"label": ["true", "true", "false", "false"],
                       "verdict": ["True", "Undetermined", "False", "True"], "reason": [""] * 4})
    s = summarize(df)
    assert s["accuracy"] == 0.5 and s["undetermined"] == 1
    assert s["accuracy_when_decided"] == 0.667
    assert s["true_claims_right"] == 0.5 and s["false_claims_right"] == 0.5


def test_true_false_labels_survive_csv_roundtrip(tmp_path):
    csv = tmp_path / "c.csv"
    pd.DataFrame({"claim": ["a", "b"], "label": ["true", "false"]}).to_csv(csv, index=False)
    out = run(csv, lambda c: {"verdict": "True", "reason": "r"}, tmp_path / "o.csv")
    assert summarize(out)["accuracy"] == 0.5
    again = run(csv, lambda c: {"verdict": "False", "reason": "r"}, tmp_path / "o.csv")   # reads the saved file back
    assert summarize(again)["accuracy"] == 0.5
