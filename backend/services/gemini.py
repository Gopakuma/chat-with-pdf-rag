import time
import httpx
from backend.config import API_KEY, GEN_MODEL, EMBED_MODEL, BASE_URL

HEADERS = {"x-goog-api-key": API_KEY, "Content-Type": "application/json"}


def post(url, payload):
    for attempt in range(4):
        r = httpx.post(url, headers=HEADERS, json=payload, timeout=30)
        if r.status_code in (429, 503):
            time.sleep(2 ** attempt)
            continue
        break
    r.raise_for_status()
    return r.json()


def embed(texts):
    payload = {
        "requests": [
            {"model": f"models/{EMBED_MODEL}",
                "content": {"parts": [{"text": t}]}}
            for t in texts
        ]
    }
    data = post(f"{BASE_URL}/{EMBED_MODEL}:batchEmbedContents", payload)
    return [e["values"] for e in data["embeddings"]]


def embed_many(texts, batch=50):
    vectors = []
    for i in range(0, len(texts), batch):
        vectors.extend(embed(texts[i:i + batch]))
    return vectors


def generate_the_answer(prompt):
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"maxOutputTokens": 400, "temperature": 0},
    }
    data = post(f"{BASE_URL}/{GEN_MODEL}:generateContent", payload)
    return data["candidates"][0]["content"]["parts"][0]["text"]
