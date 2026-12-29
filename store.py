import json, os, shutil, tempfile, uuid
from pathlib import Path
import numpy as np
import config

def folder(topic_id):
    return Path(config.DATA_DIR) / topic_id

def save(chunks, vectors):
    """All or nothing: write a temp folder, then rename it."""
    os.makedirs(config.DATA_DIR, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=config.DATA_DIR, prefix=".tmp-"))
    try:
        (tmp / "chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
        np.save(tmp / "vectors.npy", vectors)
        topic_id = uuid.uuid4().hex[:12]
        tmp.rename(folder(topic_id))
        return topic_id
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def load(topic_id):
    path = folder(topic_id)
    if not path.is_dir():
        return None
    chunks = json.loads((path / "chunks.json").read_text(encoding="utf-8"))
    return chunks, np.load(path / "vectors.npy")

def delete(topic_id):
    shutil.rmtree(folder(topic_id))
