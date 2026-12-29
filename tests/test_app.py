import os, sys, tempfile
os.environ["DATA_DIR"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import fitz, numpy as np, pytest
from fastapi.testclient import TestClient
import chunker, config, extract, llm, main

def fake_embed(texts, kind="search_document"):
    return np.array([[1.0, 0.0] if "cake" not in t else [0.0, 1.0] for t in texts])

@pytest.fixture(autouse=True)
def fake_model(monkeypatch):
    monkeypatch.setattr(llm, "embed", fake_embed)
    monkeypatch.setattr(llm, "chat", lambda s, u: "Sound comes from vibration.")

client = TestClient(main.app)

def pdf():
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 30), "SCIENCE")
    for i in range(12):
        page.insert_text((50, 60 + i * 18), f"Sound needs a medium to travel, fact {i}.")
    return doc.tobytes()

def upload(data):
    return client.post("/upload", files={"file": ("a.pdf", data)})

def ask(topic, q):
    return client.post("/chat", json={"topicId": topic, "question": q})

def test_header_removed_and_chunk_size():
    pages = extract.extract_pages(pdf())
    chunks = chunker.chunk_pages(pages, size=30, overlap=10)
    assert all("SCIENCE" not in c["text"] for c in chunks)
    assert len(chunks) > 1 and all(len(c["text"].split()) <= 30 for c in chunks)

def test_answer_refusal_and_errors():
    topic = upload(pdf()).json()["topicId"]
    assert ask(topic, "Why sound?").json()["sources"]
    assert ask(topic, "bake a cake").json()["answer"] == config.REFUSAL
    assert ask(topic, "   ").status_code == 422
    assert ask(topic, "a" * 500).status_code == 422
    assert ask("abc123", "hi").status_code == 404
    assert ask("../etc", "hi").status_code == 400
    assert upload(b"hello").status_code == 400

def test_model_down_saves_nothing(monkeypatch):
    before = os.listdir(config.DATA_DIR)
    def down(*a, **k):
        raise llm.ModelDown("down")
    monkeypatch.setattr(llm, "embed", down)
    assert upload(pdf()).status_code == 503
    assert os.listdir(config.DATA_DIR) == before
