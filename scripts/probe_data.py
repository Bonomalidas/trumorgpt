import collections

import requests

URL = "https://datasets-server.huggingface.co/rows"
params = {"dataset": "ImperialCollegeLondon/health_fact", "config": "default",
          "split": "test", "offset": 0, "length": 100}
r = requests.get(URL, params=params, timeout=60)
print("status:", r.status_code)
r.raise_for_status()
data = r.json()
print("columns:", [f["name"] for f in data["features"]])
names = next(f["type"].get("names") for f in data["features"] if f["name"] == "label")
print("label names:", names)
rows = [x["row"] for x in data["rows"]]
print("label counts in first 100:", collections.Counter(names[x["label"]] if x["label"] >= 0 else "none" for x in rows))
for x in rows[:3]:
    print("-", x["claim"][:120], "=>", names[x["label"]] if x["label"] >= 0 else "none")
