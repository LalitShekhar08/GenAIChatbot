import chromadb
from gpt4all import GPT4All
from sentence_transformers import SentenceTransformer
import requests
from bs4 import BeautifulSoup
import re

# =============== CONFIG ===============
DB_PATH = "db/chroma_db"
COLLECTION_NAME = "aparna_chunks"
MODEL_NAME = "gpt4all-falcon-newbpe-q4_0.gguf"
EMBED_MODEL = "all-MiniLM-L6-v2"
BASE_URL = "https://www.aparnaconstructions.com/"
# =====================================

# ✅ Connect to Chroma
client = chromadb.PersistentClient(path=DB_PATH)
collection = client.get_or_create_collection(name=COLLECTION_NAME)

# ✅ Load embedding model
print("🔹 Loading embedding model...")
embedder = SentenceTransformer(EMBED_MODEL)

# ✅ Load GPT4All
print("🔹 Loading local GPT4All model (first run may download it)...")
llm = GPT4All(model_name=MODEL_NAME)

# =============== Helper: Live Scraper ===============
def scrape_site_text(url):
    """Scrape plain text from a website (basic version)."""
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")

        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        text = " ".join(soup.stripped_strings)
        text = re.sub(r"\s+", " ", text)
        return text[:8000]  # limit text length
    except Exception as e:
        return f"❌ Error fetching website: {e}"
# ====================================================

print("\n🤖 Hybrid Chatbot ready! Ask me anything about Aparna Constructions.")
print("Type 'exit' to quit.\n")

while True:
    query = input("You: ").strip()
    if query.lower() in ["exit", "quit", "bye"]:
        print("👋 Goodbye!")
        break

    query_emb = embedder.encode([query])[0].tolist()

    # Retrieve from DB
    results = collection.query(query_embeddings=[query_emb], n_results=3)
    retrieved = [doc for doc in results["documents"][0] if doc.strip()]
    context = "\n\n".join(retrieved)

    if context.strip():
        print("📚 Found info in local database.")
    else:
        print("🌐 No match in local DB — fetching live from website...")
        context = scrape_site_text(BASE_URL)

    # Prepare prompt
    prompt = f"""
You are a helpful assistant for Aparna Constructions.
Use the following context (from the company's website or database) to answer accurately.

Context:
{context}

Question: {query}

Answer:
"""
    response = llm.generate(prompt, max_tokens=300)
    print("\nAssistant:", response.strip(), "\n")
