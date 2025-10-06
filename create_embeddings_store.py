# create_embeddings_store.py  (✅ fixed for new Chroma)
import os
import json
from sentence_transformers import SentenceTransformer
import chromadb

# ✅ New recommended Chroma initialization (no Settings needed)
PERSIST_DIR = "db/chroma_db"
os.makedirs(PERSIST_DIR, exist_ok=True)
client = chromadb.PersistentClient(path=PERSIST_DIR)

# Create or get collection
collection = client.get_or_create_collection("aparna")

# Load chunks
with open("data/chunks/chunks.json", encoding="utf-8") as f:
    chunks = json.load(f)

# Embedding model (CPU friendly)
model = SentenceTransformer("all-MiniLM-L6-v2")

texts = [c["text"] for c in chunks]
metas = [{"url": c["url"], "title": c["title"]} for c in chunks]

print(f"Creating embeddings for {len(texts)} chunks...")

embs = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)

# Add to Chroma collection
ids = [f"chunk_{i}" for i in range(len(texts))]
collection.add(
    documents=texts,
    embeddings=embs.tolist(),
    metadatas=metas,
    ids=ids
)

print(f"✅ Done! Saved {len(texts)} embeddings to {PERSIST_DIR}")
