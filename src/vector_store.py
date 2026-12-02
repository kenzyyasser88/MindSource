import json
from pathlib import Path

import chromadb

from src.embeddings import EmbeddingModel


CHUNKS_PATH = Path("data/processed/chunks.jsonl")
DB_PATH = "chroma_db"
COLLECTION_NAME = "mindsource_documents"


def load_chunks():
    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(
            "chunks.jsonl was not found. Run the chunking module first."
        )

    chunks = []

    with CHUNKS_PATH.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                chunks.append(json.loads(line))

    if not chunks:
        raise ValueError("No chunks were found in the JSONL file.")

    return chunks


def get_chunk_text(chunk):
    text = (
        chunk.get("text")
        or chunk.get("content")
        or chunk.get("chunk")
    )

    if not text:
        raise ValueError(
            f"Could not find text in chunk: {chunk.keys()}"
        )

    return text


def build_vector_store():
    chunks = load_chunks()

    embedding_model = EmbeddingModel()

    client = chromadb.PersistentClient(path=DB_PATH)

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    texts = [get_chunk_text(chunk) for chunk in chunks]

    ids = []
    metadatas = []

    for index, chunk in enumerate(chunks):
        metadata = {
            key: value
            for key, value in chunk.items()
            if key not in {"text", "content", "chunk"}
            and isinstance(value, (str, int, float, bool))
        }

        chunk_id = str(
            chunk.get("chunk_id")
            or chunk.get("id")
            or f"chunk_{index}"
        )

        ids.append(chunk_id)

        # Chroma metadata must contain supported scalar values.
        metadata["chunk_id"] = chunk_id
        metadatas.append(metadata)

    embeddings = embedding_model.encode_documents(texts)

    # Rebuild the collection to avoid duplicate or stale chunks.
    client.delete_collection(COLLECTION_NAME)

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    batch_size = 100

    for start in range(0, len(texts), batch_size):
        end = start + batch_size

        collection.add(
            ids=ids[start:end],
            documents=texts[start:end],
            metadatas=metadatas[start:end],
            embeddings=embeddings[start:end]
        )

    print("Vector database created successfully.")
    print(f"Stored chunks: {collection.count()}")

    return collection


if __name__ == "__main__":
    build_vector_store()