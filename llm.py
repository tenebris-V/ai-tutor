import time
import httpx
import numpy as np
import config

class ModelDown(Exception):
    pass

def _post(path, body):
    for attempt in range(config.RETRIES):
        try:
            r = httpx.post(config.OLLAMA_URL + path, json=body, timeout=config.TIMEOUT)
            r.raise_for_status()
            return r.json()
        except httpx.HTTPError:
            if attempt + 1 < config.RETRIES:
                time.sleep(2 ** attempt)
    raise ModelDown("The language model is not reachable. Is Ollama running?")

def embed(texts, kind="search_document"):
    out = []
    for i in range(0, len(texts), config.BATCH):
        batch = [f"{kind}: {t}" for t in texts[i:i + config.BATCH]]
        out += _post("/api/embed", {"model": config.EMBED_MODEL, "input": batch})["embeddings"]
    v = np.array(out, dtype="float32")
    return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)

def chat(system, user):
    body = {"model": config.CHAT_MODEL, "stream": False,
            "options": {"temperature": config.TEMPERATURE, "num_ctx": config.NUM_CTX},
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}]}
    return _post("/api/chat", body)["message"]["content"].strip()
