
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "data" / "processed" / "corpus_clean.json"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "chunks.jsonl"

CHUNK_SIZE = 140
CHUNK_OVERLAP = 25

def split_into_chunks(text, chunk_size, overlap):
    words = text.split()

    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size

        chunk_words = words[start:end]
        chunk_text = " ".join(chunk_words)

        chunks.append(chunk_text)

        if end >= len(words):
            break

        start = end - overlap

    return chunks

def create_chunks():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        documents = json.load(file)

    all_chunks = []

    for document in documents:
        text_chunks = split_into_chunks(
            document["text"],
            CHUNK_SIZE,
            CHUNK_OVERLAP
        )

        for index, chunk_text in enumerate(text_chunks):
            chunk = {
                "chunk_id": f"{document['id']}_chunk_{index}",
                "document_id": document["id"],
                "chunk_index": index,
                "title": document["title"],
                "source": document["source"],
                "url": document["url"],
                "accessed_at": document["accessed_at"],
                "text": chunk_text
            }

            all_chunks.append(chunk)

        print(
            f"{document['title']}: "
            f"{len(text_chunks)} chunks created"
        )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for chunk in all_chunks:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print(f"\nTotal chunks: {len(all_chunks)}")
    print(f"Saved chunks to: {OUTPUT_FILE}")

if __name__ == "__main__":
    create_chunks()