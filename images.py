import json, re
from pathlib import Path
import config, llm

ROOT = Path(__file__).parent / "images"
FIELDS = ("id", "file", "title", "keywords", "description")

def load_metadata():
    items = json.loads((ROOT / "images.json").read_text(encoding="utf-8"))
    ids = set()
    for item in items:
        if not all(item.get(f) for f in FIELDS):
            raise ValueError(f"Image entry is missing a field: {item}")
        if item["id"] in ids or not (ROOT / item["file"]).is_file():
            raise ValueError(f"Duplicate id or missing file: {item['id']}")
        ids.add(item["id"])
    return items

METADATA = load_metadata()  # validated at startup
_vectors = None

def pick_image(question, answer):
    global _vectors
    if not METADATA or answer.startswith(config.REFUSAL.rstrip(".")):
        return None
    if _vectors is None:  # built once
        _vectors = llm.embed([f"{m['title']}. {', '.join(m['keywords'])}. {m['description']}"
                              for m in METADATA])
    q, a = llm.embed([question, answer], "search_query")
    words = f"{question} {answer}".lower()
    scores = []
    for item, v in zip(METADATA, _vectors):
        hits = sum(bool(re.search(rf"\b{re.escape(k.lower())}\b", words)) for k in item["keywords"])
        scores.append(0.6 * float(v @ q) + 0.4 * float(v @ a) + 0.03 * hits)
    best = max(range(len(scores)), key=scores.__getitem__)
    return METADATA[best] if scores[best] >= config.IMG_MIN_SIM else None
