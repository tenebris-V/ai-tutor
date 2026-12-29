from pathlib import Path
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
import chunker, config, extract, images, llm, rag, store

BASE = Path(__file__).parent
app = FastAPI(title="AI Tutor")
app.mount("/img", StaticFiles(directory=BASE / "images"))

class Question(BaseModel):
    topicId: str
    question: str = Field(max_length=config.MAX_QUESTION)

    @field_validator("question")
    @classmethod
    def not_blank(cls, v):
        if not v.strip():
            raise ValueError("Question is empty")
        return v.strip()

@app.exception_handler(llm.ModelDown)
def model_down(_, error):
    return JSONResponse({"detail": str(error)}, status_code=503)

def get_topic(topic_id):
    if not (topic_id.isascii() and topic_id.isalnum()):
        raise HTTPException(400, "Invalid topicId")
    topic = store.load(topic_id)
    if topic is None:
        raise HTTPException(404, "Unknown topicId. Upload the PDF again.")
    return topic

@app.get("/")
def home():
    return FileResponse(BASE / "static" / "index.html")

@app.post("/upload")
def upload(file: UploadFile = File(...)):
    limit = config.MAX_PDF_MB * 1024 * 1024
    data = file.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(413, f"PDF larger than {config.MAX_PDF_MB} MB")
    if not data.startswith(b"%PDF"):
        raise HTTPException(400, "File is not a real PDF")
    try:
        pages = extract.extract_pages(data)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception:
        raise HTTPException(400, "The PDF could not be read. Try another copy.")
    if sum(len(line) for _, lines in pages for line in lines) < config.MIN_TEXT_CHARS:
        raise HTTPException(422, "No extractable text (scanned PDF?)")
    chunks = chunker.chunk_pages(pages)
    vectors = llm.embed([c["text"] for c in chunks])  # nothing saved if this fails
    return {"topicId": store.save(chunks, vectors), "chunks": len(chunks)}

@app.post("/chat")
def chat(body: Question):
    chunks, vectors = get_topic(body.topicId)
    text, sources = rag.answer(body.question, chunks, vectors)
    return {"answer": text, "sources": sources, "image": images.pick_image(body.question, text)}

@app.get("/images/{topic_id}")
def list_images(topic_id: str):
    get_topic(topic_id)
    return images.METADATA

@app.delete("/topics/{topic_id}")
def delete_topic(topic_id: str):
    get_topic(topic_id)
    store.delete(topic_id)
    return {"deleted": topic_id}
