import os
import json
from nltk import sent_tokenize

INFILE = "data/pages.json"
OUTDIR = "data/chunks"
OUTFILE = os.path.join(OUTDIR, "chunks.json")
CHUNK_SIZE = 800
OVERLAP = 150

os.makedirs(OUTDIR, exist_ok=True)

if not os.path.exists(INFILE):
    raise FileNotFoundError(f"❌ Could not find {INFILE}. Please run scrape_aparna.py first.")

with open(INFILE, encoding="utf-8") as f:
    pages = json.load(f)

chunks = []
for p in pages:
    text = p.get("text", "")
    if not text.strip():
        continue

    sents = sent_tokenize(text)
    cur = ""
    for s in sents:
        if len(cur) + len(s) + 1 > CHUNK_SIZE:
            chunks.append({"url": p["url"], "title": p["title"], "text": cur})
            cur = cur[-OVERLAP:] + " " + s
        else:
            cur += " " + s
    if cur.strip():
        chunks.append({"url": p["url"], "title": p["title"], "text": cur})

with open(OUTFILE, "w", encoding="utf-8") as f:
    json.dump(chunks, f, ensure_ascii=False, indent=2)

print(f"✅ Created {len(chunks)} chunks → saved to {OUTFILE}")
