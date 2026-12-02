
import csv
import json
from datetime import datetime
from pathlib import Path

from src.assistant import MindSourceAssistant
from src.generator import REFUSAL_MESSAGE


BASE_DIR = Path(__file__).resolve().parent

QUESTIONS_PATH = BASE_DIR / "questions.json"
RESULTS_PATH = BASE_DIR / "results.json"
SCORES_PATH = BASE_DIR / "manual_scores.csv"
REPORT_PATH = BASE_DIR / "evaluation_report.md"

EXPECTED_QUESTION_COUNT = 35
TOP_K = 5

CRITERIA = [
    "grounded_in_source",
    "answers_the_question",
    "obeys_required_format",
    "invents_nothing"
]


def load_questions():
    """Load and validate the evaluation dataset."""

    if not QUESTIONS_PATH.exists():
        raise FileNotFoundError(
            f"Questions file not found: {QUESTIONS_PATH}"
        )

    with QUESTIONS_PATH.open("r", encoding="utf-8") as file:
        questions = json.load(file)

    if len(questions) != EXPECTED_QUESTION_COUNT:
        raise ValueError(
            f"Expected {EXPECTED_QUESTION_COUNT} questions, "
            f"but found {len(questions)}."
        )

    ids = [item["id"] for item in questions]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate question IDs found.")

    valid_categories = {
        "answerable",
        "partially_answerable",
        "unanswerable"
    }

    for item in questions:
        if item["category"] not in valid_categories:
            raise ValueError(
                f"Invalid category in {item['id']}"
            )

        if "question" not in item:
            raise ValueError(
                f"Missing question text in {item['id']}"
            )

    return questions


def get_retrieved_urls(retrieved_chunks):
    """Return unique source URLs from retrieved chunks."""

    urls = []

    for chunk in retrieved_chunks:
        url = chunk.get("metadata", {}).get("url")

        if url and url not in urls:
            urls.append(url)

    return urls


def evaluate_behavior(answer, expected_behavior):
    """Check basic expected answer/refusal behavior."""

    answer = answer.strip()

    if expected_behavior == "refuse":
        return answer == REFUSAL_MESSAGE

    if expected_behavior in {"answer", "partial"}:
        return answer != REFUSAL_MESSAGE

    return False


def serialize_chunks(retrieved_chunks):
    """Keep retrieved evidence for debugging and manual review."""

    serialized = []

    for chunk in retrieved_chunks:
        serialized.append({
            "source_label": chunk.get("source_label"),
            "text": chunk.get("text", ""),
            "metadata": chunk.get("metadata", {}),
            "distance": chunk.get("distance")
        })

    return serialized


def classify_error(error):
    """Distinguish API failures from other execution errors."""

    message = str(error).lower()
    error_name = type(error).__name__.lower()

    if (
        "429" in message
        or "resource_exhausted" in message
        or "quota" in message
        or "503" in message
        or "service_unavailable" in message
        or "servererror" in error_name
        or "api" in error_name
    ):
        return "API_ERROR"

    return "ERROR"


def evaluate_question(assistant, item):
    """Run one evaluation question and collect its results."""

    question = item["question"]

    # Retrieve once and preserve the retrieved evidence.
    retrieved_chunks = assistant.retriever.retrieve(question)

    retrieved_urls = get_retrieved_urls(retrieved_chunks)

    retrieved_chunk_details = serialize_chunks(
        retrieved_chunks
    )

    # Reuse the same retrieved chunks.
    output = assistant.ask(
        question,
        retrieved_chunks=retrieved_chunks
    )

    answer = output["answer"]
    sources = output["sources"]

    expected_url = item.get("expected_source_url")
    expected_behavior = item["expected_behavior"]

    behavior_correct = evaluate_behavior(
        answer,
        expected_behavior
    )

    if expected_url:
        retrieval_success = expected_url in retrieved_urls

        cited_urls = [
            source["url"]
            for source in sources
        ]

        citation_source_match = expected_url in cited_urls

    else:
        retrieval_success = None
        citation_source_match = None

    return {
        "id": item["id"],
        "question": question,
        "category": item["category"],
        "expected_behavior": expected_behavior,
        "expected_source_url": expected_url,
        "expected_points": item.get("expected_points", []),
        "supported_part": item.get("supported_part"),
        "unsupported_part": item.get("unsupported_part"),
        "actual_answer": answer,
        "raw_model_response": getattr(
            assistant.generator,
            "last_raw_response",
            None
        ),
        "retrieved_urls": retrieved_urls,
        "retrieved_chunks": retrieved_chunk_details,
        "cited_sources": sources,
       "citation_validation_passed": output.get(
    "citation_validation_passed",
    False
),
        "retrieval_success": retrieval_success,
        "citation_source_match": citation_source_match,
        "behavior_correct": behavior_correct,
        "status": "COMPLETED",
        "error": None
    }


def run_evaluation():
    """Run the complete evaluation dataset."""

    questions = load_questions()

    print("=" * 65)
    print("MINDSOURCE EVALUATION")
    print("=" * 65)

    print(f"Total questions: {len(questions)}")

    print(
        "Answerable:",
        sum(q["category"] == "answerable" for q in questions)
    )

    print(
        "Partially answerable:",
        sum(
            q["category"] == "partially_answerable"
            for q in questions
        )
    )

    print(
        "Unanswerable:",
        sum(q["category"] == "unanswerable" for q in questions)
    )

    print("\nInitializing assistant...\n")

    assistant = MindSourceAssistant()

    results = []

    for index, item in enumerate(questions, start=1):

        print(
            f"[{index}/{len(questions)}] "
            f"Testing {item['id']}"
        )

        try:
            result = evaluate_question(
                assistant,
                item
            )

            print(
                "Expected behavior:",
                result["expected_behavior"]
            )

            print("Status:", result["status"])

            print(
                "Behavior check:",
                result["behavior_correct"]
            )

            print(
                "Retrieval success:",
                result["retrieval_success"]
            )

            print(
                "Citation source match:",
                result["citation_source_match"]
            )

        except Exception as error:

            status = classify_error(error)

            print(f"{status}:", error)

            result = {
                "id": item["id"],
                "question": item["question"],
                "category": item["category"],
                "expected_behavior": item["expected_behavior"],
                "expected_source_url": item.get(
                    "expected_source_url"
                ),
                "actual_answer": None,
                "retrieved_urls": [],
                "cited_sources": [],
                "retrieved_chunks": [],
                "raw_model_response": None,
                "retrieval_success": None,
                "citation_source_match": None,
                "behavior_correct": None,
                "status": status,
                "error": str(error)
            }

        results.append(result)

        print("-" * 65)

    save_results(results)
    create_manual_scores(questions)
    create_evaluation_report(results)

    print("\nEvaluation completed successfully.")

    print("\nGenerated files:")
    print("1. results.json")
    print("2. manual_scores.csv")
    print("3. evaluation_report.md")


def save_results(results):
    """Save detailed results as JSON."""

    with RESULTS_PATH.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nDetailed results saved.")


def create_manual_scores(questions):
    """Create a CSV sheet for human evaluation."""

    fieldnames = [
        "id",
        "category",
        "question",
        *CRITERIA,
        "total_score",
        "review_notes"
    ]

    with SCORES_PATH.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for item in questions:

            row = {
                "id": item["id"],
                "category": item["category"],
                "question": item["question"],
                "grounded_in_source": "",
                "answers_the_question": "",
                "obeys_required_format": "",
                "invents_nothing": "",
                "total_score": "",
                "review_notes": ""
            }

            writer.writerow(row)

    print("Manual scoring sheet saved.")


def calculate_percentage(value, total):
    """Calculate a percentage safely."""

    if total == 0:
        return 0.0

    return (value / total) * 100


def create_evaluation_report(results):
    """Generate the final automated evaluation report."""

    total = len(results)

    completed_results = [
        result for result in results
        if result.get("status", "COMPLETED") == "COMPLETED"
    ]

    completed_total = len(completed_results)

    answerable = [
        result for result in completed_results
        if result["category"] == "answerable"
    ]

    partial = [
        result for result in completed_results
        if result["category"] == "partially_answerable"
    ]

    unanswerable = [
        result for result in completed_results
        if result["category"] == "unanswerable"
    ]

    # Include answerable and partially answerable questions
    # when measuring retrieval and citation source matching.
    source_supported_questions = answerable + partial

    retrieval_results = [
        result for result in source_supported_questions
        if result.get("retrieval_success") is not None
    ]

    retrieval_hits = sum(
        result["retrieval_success"] is True
        for result in retrieval_results
    )

    citation_results = [
        result for result in source_supported_questions
        if result.get("citation_source_match") is not None
    ]

    citation_hits = sum(
        result["citation_source_match"] is True
        for result in citation_results
    )

    correct_refusals = sum(
        result["behavior_correct"] is True
        for result in unanswerable
    )

    correct_behavior = sum(
        result["behavior_correct"] is True
        for result in completed_results
    )

    answerable_answers = sum(
        result["behavior_correct"] is True
        for result in answerable
    )

    partial_answers = sum(
        result["behavior_correct"] is True
        for result in partial
    )

    api_errors = [
        result for result in results
        if result.get("status") == "API_ERROR"
    ]

    code_errors = [
        result for result in results
        if result.get("status") == "ERROR"
    ]

    report = f"""# MindSource Evaluation Report

## 1. Evaluation Overview

- Evaluation date: {datetime.now().strftime("%Y-%m-%d %H:%M")}
- Total questions: {total}
- Answerable questions: {len(answerable)}
- Partially answerable questions: {len(partial)}
- Unanswerable questions: {len(unanswerable)}
- Completed questions: {completed_total}
- API errors: {len(api_errors)}
- Other execution errors: {len(code_errors)}

## 2. Automated Evaluation Results

| Metric | Result |
|---|---:|
| Overall expected-behavior check (completed only) | {calculate_percentage(correct_behavior, completed_total):.2f}% |
| Answerable non-refusal rate | {calculate_percentage(answerable_answers, len(answerable)):.2f}% |
| Partial-question non-refusal rate | {calculate_percentage(partial_answers, len(partial)):.2f}% |
| Retrieval Recall@5 (source-level) | {calculate_percentage(retrieval_hits, len(retrieval_results)):.2f}% |
| Citation source match | {calculate_percentage(citation_hits, len(citation_results)):.2f}% |
| Correct exact refusals | {correct_refusals}/{len(unanswerable)} |
| API errors (excluded from behavior scores) | {len(api_errors)} |
| Other execution errors | {len(code_errors)} |

## 3. Metric Definitions

- Overall expected-behavior check: Measures whether the assistant answered or refused according to the expected behavior label.
- Answerable non-refusal rate: Measures how often answerable questions received an answer instead of a refusal.
- Partial-question non-refusal rate: Measures how often partially answerable questions received an answer. It does not prove that unsupported parts were excluded.
- Retrieval Recall@5 (source-level): Measures whether the expected source URL appeared among the five retrieved chunks for an answerable or partially answerable question with an expected source URL.
- Citation source match: Measures whether the expected source URL appeared in the returned citations for an answerable or partially answerable question with an expected source URL.
- Correct exact refusals: Counts unanswerable questions that received the exact fixed refusal message.

## 4. Manual Evaluation

The manual evaluation follows the four criteria from Session 08:

1. Grounded in the source.
2. Answers the question asked.
3. Obeys the required format.
4. Invents nothing.

Each criterion is scored from 0 to 2:

- 0: Fails.
- 1: Partial.
- 2: Meets.

Maximum score per answer: 8.
Total questions: 35.
Maximum total score: 280.

Manual scores are recorded separately in manual_scores.csv.

## 5. Questions Requiring Manual Review

"""

    for result in results:

        if (
            result.get("status") != "COMPLETED"
            or not result.get("behavior_correct", False)
            or result["category"] == "partially_answerable"
        ):

            report += (
                f"- {result['id']} "
                f"({result['category']}): "
                f"{result['question']}\n"
            )

    report += """
## 6. Limitations

- Automated citation matching does not prove that every factual claim is supported by its cited passage.
- Retrieval Recall@5 is measured at source URL level, not against manually labelled gold passages.
- The automated behavior check does not measure semantic correctness.
- Partially answerable questions require manual review to confirm that unsupported details were excluded.
- The manual rubric is scored by one reviewer and may involve subjective judgement.
- API errors are execution failures, not assistant behavior failures, and are excluded from behavior-rate denominators.
- Results apply only to this evaluation dataset and corpus.
- MindSource provides educational medical knowledge, not personal diagnosis or individualized treatment advice.
"""

    with REPORT_PATH.open(
        "w",
        encoding="utf-8"
    ) as file:

        file.write(report)

    print("Evaluation report saved.")


if __name__ == "__main__":
    run_evaluation()
