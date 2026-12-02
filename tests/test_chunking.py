
from src.generator import (
    validate_citations,
    REFUSAL_MESSAGE,
)


def create_chunks():
    return [
        {
            "source_label": "S1",
            "text": "Red blood cells carry oxygen.",
            "metadata": {}
        },
        {
            "source_label": "S2",
            "text": "White blood cells help fight infection.",
            "metadata": {}
        }
    ]


def test_valid_single_citation():
    answer = "Red blood cells carry oxygen [S1]."

    result = validate_citations(
        answer,
        create_chunks()
    )

    assert result is True


def test_valid_grouped_citations():
    answer = "Blood cells have different roles [S1, S2]."

    result = validate_citations(
        answer,
        create_chunks()
    )

    assert result is True


def test_invalid_citation_is_rejected():
    answer = "Red blood cells carry oxygen [S3]."

    result = validate_citations(
        answer,
        create_chunks()
    )

    assert result is False


def test_answer_without_citations_is_rejected():
    answer = "Red blood cells carry oxygen."

    result = validate_citations(
        answer,
        create_chunks()
    )

    assert result is False


def test_exact_refusal_is_accepted():
    result = validate_citations(
        REFUSAL_MESSAGE,
        create_chunks()
    )

    assert result is True


def test_source_limitation_sentence_is_allowed():
    answer = (
        "Red blood cells carry oxygen [S1]. "
        "I cannot answer this question from the available sources "
        "regarding your test results."
    )

    result = validate_citations(
        answer,
        create_chunks()
    )

    assert result is True
