import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError


load_dotenv()

REFUSAL_MESSAGE = (
    "I cannot answer this question from the available sources."
)


class AnswerGenerator:

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing. "
                "Add it to your .env file."
            )

        self.model_name = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        self.client = genai.Client(api_key=api_key)

        # Store the latest raw model response for evaluation.
        self.last_raw_response = None

    def generate(self, question, retrieved_chunks):

        self.last_raw_response = None

        if not retrieved_chunks:
            return REFUSAL_MESSAGE

        # Step 1: Prepare the retrieved context.
        context_parts = []

        for chunk in retrieved_chunks:
            context_parts.append(f"""
[{chunk['source_label']}]
Source title: {chunk['metadata'].get('title', 'Unknown')}
Source URL: {chunk['metadata'].get('url', 'Unknown')}
Text:
{chunk['text']}
""")

        context = "\n\n".join(context_parts)

        # Step 2: Build the prompt.
        prompt = f"""
You are MindSource, an educational medical-knowledge assistant.

Your task is to answer using ONLY the source excerpts below.

STRICT RULES:

1. Do not use outside knowledge or your own medical memory.
2. Do not invent facts, statistics, explanations, or citations.
3. If the excerpts do not contain enough evidence to answer,
   respond with exactly:
   {REFUSAL_MESSAGE}
4. Every factual sentence must end with one or more valid source
   labels, such as [S1] or [S2].
5. Use only the source labels provided below.
6. If only part of the question is supported, answer only that part
   and clearly state that the remaining part is not covered.
7. This is an educational knowledge assistant, not a diagnostic
   or treatment service. Do not diagnose a person or recommend
   a treatment plan.
8. Keep the answer clear and concise.

QUESTION:
{question}

AVAILABLE SOURCE EXCERPTS:
{context}

Write the answer now. Every factual sentence must have citations.
"""

        # Step 3: Generate the answer with automatic retries.
        response = None

        for attempt in range(4):

            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )

                break

            except APIError as error:

                error_code = getattr(error, "code", None)

                # Retry only temporary server and rate-limit errors.
                if error_code not in (429, 503) or attempt == 3:
                    raise

                if error_code == 429:
                    wait_time = 30 * (2 ** attempt)
                else:
                    wait_time = 4 * (2 ** attempt)

                print(
                    f"Gemini API error ({error_code}). "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

        # Step 4: Extract and preserve the raw response.
        raw_text = response.text or ""

        self.last_raw_response = raw_text

        answer = raw_text.strip()

        if not answer:
            return REFUSAL_MESSAGE

        return answer


def validate_citations(answer, retrieved_chunks):

    if answer.strip() == REFUSAL_MESSAGE:
        return True

    allowed_labels = {
        chunk["source_label"]
        for chunk in retrieved_chunks
    }

    citation_groups = re.findall(
        r"\[((?:S\d+)(?:\s*,\s*S\d+)*)\]",
        answer
    )

    used_labels = set()

    for group in citation_groups:
        used_labels.update(
            re.findall(r"S\d+", group)
        )

    # Reject answers with no citations.
    if not used_labels:
        return False

    # Reject citations that do not belong to retrieved sources.
    if not used_labels.issubset(allowed_labels):
        return False

    sentences = [
        sentence.strip()
        for sentence in re.split(
            r"(?<=[.!?])\s+",
            answer
        )
        if sentence.strip()
    ]

    limitation_phrases = (
        "the available sources do not",
        "the retrieved sources do not",
        "the provided sources do not",
        "i cannot diagnose",
        "cannot diagnose individuals",
        "cannot determine whether you",
        "cannot determine which",
        "cannot determine what is causing",
        "cannot provide a direct prediction",
        "not a diagnostic or treatment service",
        "educational knowledge assistant",
        "i cannot answer this question from the available sources",
        "i cannot answer the portion of the question",
        "this service does not diagnose or recommend treatment plans",
"do not diagnose a person or recommend a treatment plan",
    )

    for sentence in sentences:

        has_citation = re.search(
            r"\[(?:S\d+)(?:\s*,\s*S\d+)*\]",
            sentence
        )

        if has_citation:
            continue

        # Allow only clear statements about source limitations
        # or the assistant's educational scope.
        if any(
            phrase in sentence.lower()
            for phrase in limitation_phrases
        ):
            continue

        # All other sentences must have citations.
        return False

    return True