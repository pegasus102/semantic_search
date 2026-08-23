import os
import uuid
from qdrant_client.models import PointStruct
from app.config import get_settings
from app.core.embeddings import get_embedding_model
from app.core.vector_store import get_vector_store
from app.ingestion.chunker import chunk_text

RAW_DOCS_DIR = "data/raw_docs"

def infer_doc_type(filename: str) -> str:
    lower = filename.lower()
    if "rfc" in lower:
        return "RFC"
    if "hr" in lower or "policy" in lower:
        return "HR_POLICY"
    return "ENGINEERING_GUIDE"

def run_ingestion():
    print("🚀 Starting ingestion pipeline...")
    settings = get_settings()
    
    print("🧠 Loading embedding model (this may take a moment)...")
    embedder = get_embedding_model()
    store = get_vector_store()
    
    all_points = []

    for filename in os.listdir(RAW_DOCS_DIR):
        if not filename.endswith(".md"):
            continue

        print(f"\n📄 Reading {filename}...")
        filepath = os.path.join(RAW_DOCS_DIR, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            raw_text = f.read()

        chunks = chunk_text(
            text=raw_text,
            source_file=filename,
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
        )

        if not chunks:
            continue

        print(f"✂️ Created {len(chunks)} chunks. Generating embeddings one-by-one to save RAM...")
        
        for i, chunk in enumerate(chunks):
            print(f"   -> Embedding chunk {i+1}/{len(chunks)}...")
            # We explicitly use encode_single to isolate memory usage
            vector = embedder.encode_single(chunk.text)
            
            point = PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "text": chunk.text,
                    "source_file": chunk.source_file,
                    "chunk_index": chunk.chunk_index,
                    "doc_type": infer_doc_type(filename),
                },
            )
            all_points.append(point)

    if all_points:
        print(f"\n💾 Upserting {len(all_points)} vectors to Qdrant...")
        store.upsert_chunks(all_points)
        print(f"✅ Upserted {len(all_points)} total chunks into Qdrant.")
    else:
        print("⚠️ No markdown files found in data/raw_docs/")

if __name__ == "__main__":
    run_ingestion()