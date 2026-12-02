
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

TARGET_DOCUMENTS = 50
MEDLINEPLUS_INDEX = "https://medlineplus.gov/all_healthtopics.html"

NIMH_SOURCES = [
    {
        "id": "nimh_anxiety",
        "title": "Anxiety Disorders",
        "url": "https://www.nimh.nih.gov/health/topics/anxiety-disorders",
        "source": "National Institute of Mental Health (NIMH)",
    },
    {
        "id": "nimh_gad",
        "title": "Generalized Anxiety Disorder",
        "url": "https://www.nimh.nih.gov/health/publications/generalized-anxiety-disorder-gad",
        "source": "National Institute of Mental Health (NIMH)",
    },
    {
        "id": "nimh_ocd",
        "title": "Obsessive-Compulsive Disorder",
        "url": "https://www.nimh.nih.gov/health/publications/obsessive-compulsive-disorder-when-unwanted-thoughts-or-repetitive-behaviors-take-over",
        "source": "National Institute of Mental Health (NIMH)",
    },
    {
        "id": "nimh_depression",
        "title": "Depression",
        "url": "https://www.nimh.nih.gov/health/publications/depression",
        "source": "National Institute of Mental Health (NIMH)",
    },
]


HEADERS = {
    "User-Agent": "MindSource Educational Research Project"
}


def extract_text(url):
    response = requests.get(
        url,
        headers=HEADERS,
        timeout=25
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    for element in soup.select(
        "script, style, nav, footer, header, aside, form"
    ):
        element.decompose()

    main = soup.find("main") or soup.body

    if main is None:
        raise ValueError("No main content found")

    elements = main.find_all(["h1", "h2", "h3", "p", "li"])

    text = "\n".join(
        element.get_text(" ", strip=True)
        for element in elements
        if element.get_text(" ", strip=True)
    )

    text = re.sub(r"\s+", " ", text).strip()

    if len(text) < 500:
        raise ValueError("Extracted content is too short")

    return text


def get_medlineplus_urls(limit):
    response = requests.get(
        MEDLINEPLUS_INDEX,
        headers=HEADERS,
        timeout=25
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    main = soup.find("main") or soup

    candidates = []
    seen_urls = set()

    for link in main.find_all("a", href=True):
        url = urljoin(MEDLINEPLUS_INDEX, link["href"])
        parsed = urlparse(url)

        if parsed.netloc not in {
            "medlineplus.gov",
            "www.medlineplus.gov"
        }:
            continue

        if not parsed.path.endswith(".html"):
            continue

        if any(
            excluded in parsed.path
            for excluded in [
                "all_healthtopics",
                "healthtopics_",
                "healthtopics.html",
                "sitemap",
            ]
        ):
            continue

        url = f"https://medlineplus.gov{parsed.path}"

        if url in seen_urls:
            continue

        title = link.get_text(" ", strip=True)

        if not title or len(title) < 3:
            continue

        seen_urls.add(url)

        slug = Path(parsed.path).stem

        candidates.append({
            "id": f"medlineplus_{slug}",
            "title": title,
            "url": url,
            "source": "MedlinePlus - U.S. National Library of Medicine",
        })

    return candidates


def build_corpus():
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    documents = []
    seen_ids = set()

    # Collect the four existing NIMH sources first.
    for source in NIMH_SOURCES:
        print(f"Collecting: {source['title']}")

        try:
            text = extract_text(source["url"])

            documents.append({
                **source,
                "accessed_at": date.today().isoformat(),
                "text": text,
            })

            seen_ids.add(source["id"])
            print(f"Success: {len(text)} characters")

        except Exception as error:
            print(f"Failed: {source['title']} - {error}")

    # Collect additional documents from MedlinePlus.
    remaining = TARGET_DOCUMENTS - len(documents)

    if remaining > 0:
        print("\nReading MedlinePlus topic index...")

        candidates = get_medlineplus_urls(remaining * 3)

        for source in candidates:
            if len(documents) >= TARGET_DOCUMENTS:
                break

            if source["id"] in seen_ids:
                continue

            print(f"Collecting: {source['title']}")

            try:
                text = extract_text(source["url"])

                document = {
                    **source,
                    "accessed_at": date.today().isoformat(),
                    "text": text,
                }

                documents.append(document)
                seen_ids.add(source["id"])

                print(
                    f"Success: {len(text)} characters "
                    f"({len(documents)}/{TARGET_DOCUMENTS})"
                )

            except Exception as error:
                print(f"Skipped: {source['title']} - {error}")

    # Save the collected corpus.
    output_path = RAW_DATA_DIR / "corpus.json"

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            documents,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\n========== CORPUS SUMMARY ==========")
    print(f"Documents collected: {len(documents)}")
    print(f"Target documents: {TARGET_DOCUMENTS}")
    print(f"Saved to: {output_path}")

    if len(documents) < TARGET_DOCUMENTS:
        print("WARNING: The target was not reached.")
        print("More valid source pages are needed.")


if __name__ == "__main__":
    build_corpus()
