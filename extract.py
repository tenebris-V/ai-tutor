import re, unicodedata
import fitz  # PyMuPDF

NOISE = re.compile(r"^(reprint\s+\d{4}-\d{2}|science|(?-i:SOUND|Q)|uestions?|\d{1,3})$", re.I)
END = re.compile(r"^exercises$", re.I)  # SUGGESTED: stop at end-of-chapter questions
HEADING = re.compile(r"^\d{1,2}\.\d{1,2}(\.\d{1,2})?\s+[A-Z]")

def extract_pages(data: bytes):
    """Return [(page_number, [lines])], left column before right column."""
    pages, previous, seen = [], None, set()
    with fitz.open(stream=data, filetype="pdf") as doc:
        if doc.needs_pass:
            raise ValueError("The PDF is password-protected. Upload an unlocked copy.")
        for number, page in enumerate(doc, 1):
            middle = page.rect.width / 2
            blocks = [b for b in page.get_text("blocks") if b[6] == 0]
            content = "".join(b[4] for b in blocks)
            if content in seen:  # skip a page repeated in the PDF
                continue
            seen.add(content)
            blocks.sort(key=lambda b: (b[0] >= middle, b[1]))
            lines = []
            for block in blocks:
                for raw in block[4].splitlines():
                    line = unicodedata.normalize("NFKC", raw).strip()
                    if not line or NOISE.match(line) or line == previous:
                        continue
                    if END.match(line):
                        return pages + [(number, lines)]
                    previous = line
                    lines.append(line)
            pages.append((number, lines))
    return pages
