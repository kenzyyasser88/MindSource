
from src.chunking import split_into_chunks


def test_empty_text_returns_no_chunks():
    result = split_into_chunks("", chunk_size=10, overlap=2)

    assert result == []


def test_short_text_returns_one_chunk():
    text = "one two three four five"

    result = split_into_chunks(
        text,
        chunk_size=10,
        overlap=2
    )

    assert len(result) == 1
    assert result[0] == text


def test_long_text_is_split_into_multiple_chunks():
    text = " ".join(f"word{i}" for i in range(300))

    result = split_into_chunks(
        text,
        chunk_size=140,
        overlap=25
    )

    assert len(result) > 1

    for chunk in result:
        assert len(chunk.split()) <= 140


def test_chunks_have_expected_overlap():
    text = " ".join(f"word{i}" for i in range(300))

    result = split_into_chunks(
        text,
        chunk_size=140,
        overlap=25
    )

    first_chunk_words = result[0].split()
    second_chunk_words = result[1].split()

    assert first_chunk_words[-25:] == second_chunk_words[:25]
