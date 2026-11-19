"""One function, chat(), that talks to the LLM and remembers every answer on disk."""
import hashlib
import sqlite3
import time

import requests

from app import config

URL = "https://api.groq.com/openai/v1/chat/completions"

_db = sqlite3.connect(config.DATA_DIR / "llm_cache.sqlite", check_same_thread=False)
_db.execute("CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, value TEXT)")


def chat(prompt, system="You are a careful, concise assistant.", max_tokens=2000):
    key = hashlib.sha256(f"{config.LLM_MODEL}|{system}|{prompt}".encode()).hexdigest()
    row = _db.execute("SELECT value FROM cache WHERE key=?", (key,)).fetchone()
    if row:                                   # asked before -> free and instant
        return row[0]

    if not config.GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is missing. Put it in the .env file.")

    body = {
        "model": config.LLM_MODEL,
        "temperature": 0,                     # 0 = same question, same answer (needed for science)
        "max_tokens": max_tokens,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": prompt}],
    }
    if "gpt-oss" in config.LLM_MODEL:         # these models "think" first; keep that short so the answer fits
        body["reasoning_effort"] = "low"
    headers = {"Authorization": f"Bearer {config.GROQ_API_KEY}"}

    for attempt in range(4):
        r = requests.post(URL, headers=headers, json=body, timeout=60)
        if r.status_code in (429, 500, 502, 503) and attempt < 3:
            time.sleep(2 ** attempt)          # rate limited or server hiccup: wait, then retry
            continue
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"]
        _db.execute("INSERT OR REPLACE INTO cache VALUES (?, ?)", (key, text))
        _db.commit()
        return text
