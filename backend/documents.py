import uuid
from pypdf import PdfReader
from .db import connection
from .retrieval import add_chunks

def extract_pdf(data: bytes):
    import io
    reader = PdfReader(io.BytesIO(data))
    output = []
    for page_no, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        # Keep chunks short enough for local models and preserve page metadata.
        words = text.split()
        for start in range(0, len(words), 220):
            chunk = " ".join(words[start:start + 220]).strip()
            if chunk:
                output.append((page_no, chunk))
    return len(reader.pages), output

def ingest_pdf(filename: str, data: bytes):
    pages, chunks = extract_pdf(data)
    if not chunks:
        raise ValueError("No extractable text found. This may be a scanned PDF; OCR is not included in this MVP.")
    document_id = str(uuid.uuid4())
    add_chunks(document_id, filename, chunks)
    with connection() as db:
        db.execute("INSERT INTO documents(id, filename, pages, chunks) VALUES (?, ?, ?, ?)",
                   (document_id, filename, pages, len(chunks)))
    return {"id": document_id, "filename": filename, "pages": pages, "chunks": len(chunks)}
