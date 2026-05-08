# =============================================================================
# ingest_laws.py  —  Run ONCE:  python ingest_laws.py
# Reads Indian law PDFs → chunks → embeds → stores in ChromaDB "indian_laws"
# Takes 15-25 minutes. Never run again unless you add new Acts.
# =============================================================================

import os, time
from rag_pipeline import load_document, chunk_documents, embed_and_store, collection_count

LAWS_FOLDER     = "./indian_laws_pdf"
COLLECTION_NAME = "indian_laws"

def main():
    print("=" * 60)
    print("  NYAYA SETU — Indian Law Ingestion")
    print("=" * 60)

    if not os.path.exists(LAWS_FOLDER):
        print(f"\n✗ Folder '{LAWS_FOLDER}' not found.")
        print("  Create it and add your Indian law PDFs first.")
        return

    pdf_files = [f for f in os.listdir(LAWS_FOLDER) if f.lower().endswith(".pdf")]
    if not pdf_files:
        print(f"\n✗ No PDFs found in '{LAWS_FOLDER}'.")
        return

    print(f"\nFound {len(pdf_files)} PDF(s):")
    for f in pdf_files:
        kb = os.path.getsize(os.path.join(LAWS_FOLDER, f)) / 1024
        print(f"  • {f}  ({kb:.0f} KB)")

    existing = collection_count(COLLECTION_NAME)
    if existing > 0:
        ans = input(f"\nAlready have {existing} chunks. Re-ingest? (yes/no): ").strip().lower()
        if ans != "yes":
            print("Skipped. Existing data kept.")
            return

    total, start = 0, time.time()
    for i, filename in enumerate(pdf_files):
        path = os.path.join(LAWS_FOLDER, filename)
        print(f"\n[{i+1}/{len(pdf_files)}] {filename}")
        try:
            docs   = load_document(path)
            print(f"  Loaded {len(docs)} pages")
            chunks = chunk_documents(docs)
            print(f"  Created {len(chunks)} chunks — embedding now...")
            stored = embed_and_store(chunks, COLLECTION_NAME)
            total += stored
            print(f"  ✓ Stored {stored} chunks (Running total: {total})")
        except Exception as e:
            print(f"  ✗ Error: {e} — skipping")

    mins = (time.time() - start) / 60
    print(f"\n{'='*60}")
    print(f"  DONE — {collection_count(COLLECTION_NAME)} total chunks stored")
    print(f"  Time: {mins:.1f} minutes")
    print(f"  Now run:  streamlit run app.py")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
