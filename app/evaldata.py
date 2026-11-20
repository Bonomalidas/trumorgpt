"""Stage 4b: a balanced set of labelled health claims (PUBHEALTH test split, true/false only)."""
import pandas as pd
import requests

from app import config

URL = ("https://huggingface.co/datasets/Jezzarax/pubhealth-converted/resolve/main/"
       "data/pubhealth_source/test-00000-of-00001.parquet")
RAW = config.DATA_DIR / "pubhealth_test.parquet"
OUT = config.DATA_DIR / "eval_claims.csv"


def download(path=RAW):
    if not path.exists():
        r = requests.get(URL, timeout=120)
        r.raise_for_status()
        path.write_bytes(r.content)
    return path


def make_eval_set(df, per_class=50, seed=0):
    """Keep only clear True/False claims and draw the same number of each."""
    df = df[df["label"].isin(["true", "false"])].drop_duplicates("claim")
    df = df[df["claim"].str.strip().str.len() > 10]
    parts = [g.sample(n=min(per_class, len(g)), random_state=seed) for _, g in df.groupby("label")]
    return pd.concat(parts).sample(frac=1, random_state=seed)[["claim", "label"]].reset_index(drop=True)
