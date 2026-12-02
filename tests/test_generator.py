
from src.assistant import MindSourceAssistant
from src.generator import REFUSAL_MESSAGE


class FakeRetriever:

    def retrieve(self, question):
        return [
            {
                "source_label": "S1",
                "text": "Red blood cells carry oxygen.",
                "metadata": {
                    "title": "Blood Cells",
                    "url": "https://example.com/blood"
                },
                "distance": 0.2
            }
        ]


class FakeGenerator:

    def generate(self, question, retrieved_chunks):
        return "Red blood cells carry oxygen [S1]."


def create_assistant(monkeypatch):
    monkeypatch.setattr(
        "src.assistant.Retriever",
        lambda top_k=5: FakeRetriever()
    )

    monkeypatch.setattr(
        "src.assistant.AnswerGenerator",
        lambda: FakeGenerator()
    )

    return MindSourceAssistant()


def test_empty_question_is_handled(monkeypatch):
    assistant = create_assistant(monkeypatch)

    result = assistant.ask("")

    assert result["answer"] == "Please enter a question."
    assert result["sources"] == []
    assert result["citation_validation_passed"] is False


def test_valid_answer_returns_its_source(monkeypatch):
    assistant = create_assistant(monkeypatch)

    result = assistant.ask("What do red blood cells do?")

    assert result["answer"] == (
        "Red blood cells carry oxygen [S1]."
    )

    assert len(result["sources"]) == 1
    assert result["sources"][0]["label"] == "S1"
    assert result["citation_validation_passed"] is True


def test_no_retrieved_chunks_returns_refusal(monkeypatch):
    assistant = create_assistant(monkeypatch)

    result = assistant.ask(
        "Question",
        retrieved_chunks=[]
    )

    assert result["answer"] == REFUSAL_MESSAGE
    assert result["sources"] == []


def test_invalid_citations_return_refusal(monkeypatch):
    assistant = create_assistant(monkeypatch)

    assistant.generator.generate = (
        lambda question, chunks:
        "Red blood cells carry oxygen [S9]."
    )

    result = assistant.ask("What do red blood cells do?")

    assert result["answer"] == REFUSAL_MESSAGE
    assert result["sources"] == []
    assert result["citation_validation_passed"] is False
