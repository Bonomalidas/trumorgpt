import sys

import pandas as pd

from app.evaldata import OUT, RAW, download, make_eval_set

per_class = int(sys.argv[1]) if len(sys.argv) > 1 else 50
df = pd.read_parquet(download())
print("columns:", list(df.columns))
print("label counts in the test split:\n", df["label"].value_counts().to_string())
ev = make_eval_set(df, per_class)
ev.to_csv(OUT, index=False)
print(f"\nsaved {len(ev)} claims to {OUT}")
print(ev.head(5).to_string())
