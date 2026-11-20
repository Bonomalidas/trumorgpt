import pandas as pd

from app.evaldata import make_eval_set


def test_balanced_and_only_true_false():
    df = pd.DataFrame({"claim": [f"claim number {i} about health" for i in range(30)],
                       "label": ["true"] * 5 + ["false"] * 15 + ["mixture"] * 5 + ["unproven"] * 5})
    ev = make_eval_set(df, per_class=4)
    assert set(ev["label"]) == {"true", "false"}
    assert ev["label"].value_counts().to_dict() == {"true": 4, "false": 4}


def test_small_class_is_not_oversampled():
    df = pd.DataFrame({"claim": [f"claim number {i} about health" for i in range(10)],
                       "label": ["true"] * 2 + ["false"] * 8})
    assert len(make_eval_set(df, per_class=5)) == 7
