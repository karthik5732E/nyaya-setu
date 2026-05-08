# rag_pipeline.py — optimised for speed

import os
import fitz
from docx import Document as DocxDoc
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
import chromadb
from chromadb.config import Settings

CHROMA_PATH   = "./chroma_db"
EMBED_MODEL   = "nomic-embed-text"
CHUNK_SIZE    = 300   # smaller = faster embedding lookup
CHUNK_OVERLAP = 30
RETRIEVAL_K   = 2     # only 2 chunks → less context → LLM answers faster

def get_chroma_client():
    return chromadb.PersistentClient(
        path=CHROMA_PATH,
        settings=Settings(anonymized_telemetry=False)
    )

def get_embeddings():
    return OllamaEmbeddings(model=EMBED_MODEL)

def load_pdf(file_path):
    docs, pdf = [], fitz.open(file_path)
    filename = os.path.basename(file_path)
    for i in range(len(pdf)):
        text = pdf[i].get_text().strip()
        if len(text) >= 20:
            docs.append({"text": text, "page": i+1, "source": filename})
    pdf.close()
    return docs

def load_docx(file_path):
    docs, filename = [], os.path.basename(file_path)
    doc = DocxDoc(file_path)
    current, wc, idx = [], 0, 1
    for para in doc.paragraphs:
        t = para.text.strip()
        if not t: continue
        current.append(t); wc += len(t.split())
        if wc >= 400:
            docs.append({"text": "\n".join(current), "page": idx, "source": filename})
            current, wc, idx = [], 0, idx+1
    if current:
        docs.append({"text": "\n".join(current), "page": idx, "source": filename})
    return docs

def load_txt(file_path):
    filename = os.path.basename(file_path)
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        words = f.read().split()
    return [{"text": " ".join(words[i:i+500]), "page": (i//500)+1, "source": filename}
            for i in range(0, len(words), 500)]

def load_document(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".pdf":    return load_pdf(file_path)
    elif ext == ".docx": return load_docx(file_path)
    elif ext == ".txt":  return load_txt(file_path)
    else: raise ValueError(f"Unsupported file type: {ext}")

def chunk_documents(docs):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP,
        length_function=len, separators=["\n\n", "\n", ".", " ", ""]
    )
    chunks = []
    for doc in docs:
        for text in splitter.split_text(doc["text"]):
            if len(text.strip()) >= 30:
                chunks.append({"text": text.strip(), "page": doc["page"], "source": doc["source"]})
    return chunks

def embed_and_store(chunks, collection_name):
    if not chunks: return 0
    client     = get_chroma_client()
    embeddings = get_embeddings()
    collection = client.get_or_create_collection(name=collection_name, metadata={"hnsw:space": "cosine"})
    total = 0
    for i in range(0, len(chunks), 50):
        batch     = chunks[i:i+50]
        texts     = [c["text"] for c in batch]
        metadatas = [{"source": c["source"], "page": c["page"]} for c in batch]
        ids       = [f"{collection_name}_{i+j}_{abs(hash(c['text']))%100000}" for j,c in enumerate(batch)]
        vectors   = embeddings.embed_documents(texts)
        collection.upsert(ids=ids, embeddings=vectors, documents=texts, metadatas=metadatas)
        total += len(batch)
    return total

def retrieve(query, collection_name, k=RETRIEVAL_K):
    client     = get_chroma_client()
    embeddings = get_embeddings()
    try:
        collection = client.get_collection(name=collection_name)
    except Exception:
        return []
    if collection.count() == 0: return []
    qv = embeddings.embed_query(query)
    results = collection.query(
        query_embeddings=[qv],
        n_results=min(k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )
    out = []
    if results["documents"] and results["documents"][0]:
        for j in range(len(results["documents"][0])):
            out.append({
                "text":   results["documents"][0][j],
                "source": results["metadatas"][0][j].get("source", "Unknown"),
                "page":   results["metadatas"][0][j].get("page", 1),
                "score":  round(1 - results["distances"][0][j], 3)
            })
    return out

def clear_collection(collection_name):
    try: get_chroma_client().delete_collection(name=collection_name); return True
    except: return False

def collection_count(collection_name):
    try: return get_chroma_client().get_collection(name=collection_name).count()
    except: return 0

def get_full_text(file_path):
    return "\n\n".join([d["text"] for d in load_document(file_path)])
