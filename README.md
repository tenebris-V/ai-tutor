# AI Tutor (RAG + images)

## Run
Needs Python 3.10+ and Ollama.

    ollama pull nomic-embed-text
    ollama pull llama3.2:3b
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn main:app

Open http://localhost:8000. Tests (fake model, no Ollama needed): `python -m pytest`

## Add the images (required for pictures)
Copy the diagrams into `images/`, then fill `images/images.json`, describing what you SEE:

    [{"id": "echo", "file": "ReflectionOfSound.png", "title": "...",
      "keywords": ["..."], "description": "..."}]

Note any watermark or copyright. The server checks the file at startup.

## Calibrate
In `golden.json`, set `expect` to a phrase from the chapter for each in-scope question.
Run `python calibrate.py Sound.pdf`. Set `SIM_THRESHOLD` between the in-scope and
out-of-scope scores (environment variable). Compare sizes with `CHUNK_WORDS=80` or `250`
(set `OVERLAP_WORDS` to about 20%). Tune `IMG_MIN_SIM` with image questions.

## API
    curl -F "file=@Sound.pdf" localhost:8000/upload
    curl -H "Content-Type: application/json" -d '{"topicId":"ID","question":"What is an echo?"}' localhost:8000/chat
    curl localhost:8000/images/ID
    curl -X DELETE localhost:8000/topics/ID

Errors: 400 not a PDF / locked / bad id, 404 unknown topic, 413 too large,
422 bad question or no text, 503 model unavailable.

## Pipeline
Upload: extract.py, chunker.py, llm.py (embed), store.py.
Question: rag.py (top 4, refusal gate, prompt), images.py
(0.6 question + 0.4 answer + 0.03 per keyword). The exact prompt is `SYSTEM` in rag.py.

## Choices the guide did not fix (change if your course says otherwise)
- Chosen by me, the student: FastAPI, PyMuPDF, llama3.2:3b.
- Suggested values: see `config.py`. The two score thresholds were then calibrated (below).
- Same PDF twice creates a new topic.
- Text from a line reading "Exercises" onwards is dropped.

## Privacy
Stored: chunk text and vectors in `data/<topicId>/`. Questions and the PDF are not saved
by the app. Delete a topic with the DELETE call.

## Known limitations
No login (anyone with a topicId can use it). No multi-turn memory. No OCR.
No automatic expiry of old topics. Formulas may be garbled. Sentences crossing a page are split.

## Evaluation results
- Refusal threshold 0.64 (80-word chunks): in-scope 0.66 to 0.83, out-of-scope up to 0.61 (10 each).
- Chunk size 140, overlap 30 (earlier setting): chunks: 46; hit rate: 6/7. Missed: the school bell question.
- Chunk size 80, overlap 16: chunks: 80; hit rate: 7/7 (chosen)
- Chunk size 250, overlap 50: chunks: 26; hit rate: 5/7
- Image minimum 0.55: 11/13. Wrong pictures scored 0.63 and 0.65; lowest correct 0.73.
- Image minimum 0.69: 13/13 with 140-word chunks; with 80-word chunks, image accuracy: 13/13

Both thresholds were tuned on these same questions, so new questions may do worse.

## Observed answer problems
- Some answers add details that are not in the chapter (drumhead, "sudden release of energy").
- One answer began with "CONTEXT is about", exposing the prompt's wording.

## Image sources
ReflectionOfSound.png carries an OnlineTuition.com.my watermark. The images are not my own work unless stated.
