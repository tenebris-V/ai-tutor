import re
import config
from extract import HEADING

def chunk_pages(pages, size=None, overlap=None):
    size = size or config.CHUNK_WORDS
    overlap = config.OVERLAP_WORDS if overlap is None else overlap
    # 1. Group lines into (section, [(sentence, page)])
    sections, name, buffer = [], "Introduction", []
    def flush(sentences, page):
        text = " ".join(buffer).strip()
        buffer.clear()
        for s in re.split(r"(?<=[.?!])\s+", text):
            words = s.split()
            for i in range(0, len(words), size):  # hard-split run-on text
                sentences.append((" ".join(words[i:i + size]), page))
    sentences = []
    for page, lines in pages:
        for line in lines:
            if HEADING.match(line):
                flush(sentences, page)
                sections.append((name, sentences))
                name, sentences = line, []
            else:
                buffer.append(line)
        flush(sentences, page)  # sentences crossing a page break are split
    sections.append((name, sentences))
    # 2. Pack sentences, carrying whole sentences over as overlap
    chunks = []
    count = lambda items: sum(len(s.split()) for s, _ in items)
    def emit(section, items):
        chunks.append({"text": " ".join(s for s, _ in items), "section": section,
                       "pages": sorted({p for _, p in items})})
    for section, items in sections:
        current, fresh = [], False
        for sentence, page in items:
            if fresh and count(current) + len(sentence.split()) > size:
                emit(section, current)
                tail = []
                while current and count(tail) + len(current[-1][0].split()) <= overlap:
                    tail.insert(0, current.pop())
                current, fresh = tail, False
            current.append((sentence, page))
            fresh = True
        if fresh:
            emit(section, current)
    return chunks
