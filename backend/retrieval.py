import re
import uuid
from functools import lru_cache
import chromadb
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
from .config import CHROMA_DIR, EMBEDDING_MODEL, TOP_K
from .db import connection

@lru_cache(maxsize=1)
def embedder():
    return SentenceTransformer(EMBEDDING_MODEL)

@lru_cache(maxsize=1)
def collection():
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection("sentinal_chunks", metadata={"hnsw:space": "cosine"})

def tokenize(text):
    return re.findall(r"[a-z0-9_]+", text.lower())

def add_chunks(document_id, filename, page_chunks):
    col = collection()
    ids, docs, metas = [], [], []
    with connection() as db:
        for page, chunk in page_chunks:
            chunk_id = str(uuid.uuid4())
            ids.append(chunk_id)
            docs.append(chunk)
            metas.append({"document_id": document_id, "filename": filename, "page": int(page)})
            db.execute("INSERT INTO chunks(id, document_id, filename, page, text) VALUES (?, ?, ?, ?, ?)",
                       (chunk_id, document_id, filename, int(page), chunk))
    vectors = embedder().encode(docs, normalize_embeddings=True).tolist()
    col.add(ids=ids, documents=docs, metadatas=metas, embeddings=vectors)

def hybrid_search(query, top_k=TOP_K):
    col = collection()
    all_items = col.get(include=["documents", "metadatas"])
    docs = all_items.get("documents") or []
    ids = all_items.get("ids") or []
    metas = all_items.get("metadatas") or []
    if not docs:
        return []
    query_vec = embedder().encode([query], normalize_embeddings=True).tolist()
    semantic = col.query(query_embeddings=query_vec, n_results=min(top_k * 3, len(docs)),
                         include=["documents", "metadatas", "distances"])
    sem_ids = semantic.get("ids", [[]])[0]
    bm25 = BM25Okapi([tokenize(d) or ["_"] for d in docs])
    scores = bm25.get_scores(tokenize(query) or ["_"])
    keyword_order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k * 3]
    # Reciprocal-rank fusion avoids mixing incomparable raw score scales.
    fused = {}
    for rank, cid in enumerate(sem_ids, 1):
        fused[cid] = fused.get(cid, 0) + 1 / (60 + rank)
    for rank, idx in enumerate(keyword_order, 1):
        cid = ids[idx]
        fused[cid] = fused.get(cid, 0) + 1 / (60 + rank)
    by_id = {cid: (docs[i], metas[i]) for i, cid in enumerate(ids)}
    ordered = sorted(fused, key=fused.get, reverse=True)[:top_k]
    return [{"id": cid, "text": by_id[cid][0], **by_id[cid][1]} for cid in ordered if cid in by_id]

def delete_document(document_id):
    col = collection()
    found = col.get(where={"document_id": document_id})
    ids = found.get("ids") or []
    if ids:
        col.delete(ids=ids)
    with connection() as db:
        db.execute("DELETE FROM chunks WHERE document_id=?", (document_id,))
        db.execute("DELETE FROM documents WHERE id=?", (document_id,))
