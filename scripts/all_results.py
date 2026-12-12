import glob

import pandas as pd

from app.evaluate import summarize

for f in sorted(glob.glob("data/results_*.csv")):
    df = pd.read_csv(f, dtype=str, keep_default_na=False)
    s = summarize(df)
    print(f"{f}: claims={s['claims']} errors={s['errors']} undet={s['undetermined']} "
          f"acc={s['accuracy']} true={s['true_claims_right']} false={s['false_claims_right']}")
