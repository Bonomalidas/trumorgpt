import sys

from app.verdict import check_claim

claim = " ".join(sys.argv[1:]) or "Vitamin C cures COVID-19"
r = check_claim(claim)
print("CLAIM  :", r["claim"])
print("EVIDENCE:\n" + r["evidence"])
print("VERDICT:", r["verdict"])
print("REASON :", r["reason"])
