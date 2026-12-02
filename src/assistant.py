
import re

from src.retriever import Retriever
from src.generator import (
    AnswerGenerator,
    REFUSAL_MESSAGE,
    validate_citations,
)


class MindSourceAssistant:

    def __init__(self):
        self.retriever = Retriever(top_k=5)
        self.generator = AnswerGenerator()

    def ask(self, question, retrieved_chunks=None):

        # Handle empty input.
        if not question or not question.strip():
            return {
                "answer": "Please enter a question.",
                "sources": [],
                "citation_validation_passed": False
            }

        # Retrieve chunks unless they were already provided.
        if retrieved_chunks is None:
            retrieved_chunks = self.retriever.retrieve(question)

        # Refuse if no chunks were retrieved.
        if not retrieved_chunks:
            return {
                "answer": REFUSAL_MESSAGE,
                "sources": [],
                "citation_validation_passed": True
            }

        # Generate an answer using retrieved information.
        answer = self.generator.generate(
            question,
            retrieved_chunks
        )

        # Accept an explicit refusal.
        if answer.strip() == REFUSAL_MESSAGE:
            return {
                "answer": REFUSAL_MESSAGE,
                "sources": [],
                "citation_validation_passed": True
            }

        # Validate citations.
        citations_valid = validate_citations(
            answer,
            retrieved_chunks
        )

        if not citations_valid:
            return {
                "answer": REFUSAL_MESSAGE,
                "sources": [],
                "citation_validation_passed": False
            }

        # Extract citation labels used in the answer.
        cited_labels = set()

        citation_groups = re.findall(
            r"\[((?:S\d+)(?:\s*,\s*S\d+)*)\]",
            answer
        )

        for group in citation_groups:
            cited_labels.update(
                re.findall(r"S\d+", group)
            )

        cited_labels = {
            f"[{label}]"
            for label in cited_labels
        }

        # Return only sources that were actually cited.
        sources = []

        for chunk in retrieved_chunks:

            source_label = chunk["source_label"]

            if f"[{source_label}]" not in cited_labels:
                continue

            metadata = chunk["metadata"]

            sources.append({
                "label": source_label,
                "title": metadata.get(
                    "title",
                    "Unknown source"
                ),
                "url": metadata.get(
                    "url",
                    "URL not available"
                )
            })

        return {
            "answer": answer,
            "sources": sources,
            "citation_validation_passed": True
        }
