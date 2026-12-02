
import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_FILE = PROJECT_ROOT / "data" / "raw" / "corpus.json"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_FILE = PROCESSED_DIR / "corpus_clean.json"


def clean_text(text):
    # Replace multiple whitespace characters with one space
    text = re.sub(r"\s+", " ", text)

    # Remove leading and trailing whitespace
    text = text.strip()

    return text


def preprocess_corpus():
    with RAW_FILE.open("r", encoding="utf-8") as file:
        documents = json.load(file)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    cleaned_documents = []

    for document in documents:
        cleaned_document = document.copy()

        cleaned_document["text"] = clean_text(document["text"])

        cleaned_documents.append(cleaned_document)

        print(
            f"Cleaned: {document['title']} "
            f"({len(cleaned_document['text'])} characters)"
        )

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            cleaned_documents,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"\nSaved cleaned corpus to: {OUTPUT_FILE}")


if __name__ == "__main__":
    preprocess_corpus()
