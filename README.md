
# MindSource
### Grounded Medical Knowledge Assistant

MindSource is an educational medical-knowledge assistant that answers
questions using information retrieved from a curated collection of
trusted medical sources.

The system uses Retrieval-Augmented Generation (RAG) to retrieve
relevant information and generate answers grounded in the available
source excerpts.

It is designed for educational purposes only. It does not provide
personal diagnoses or individualized treatment plans.

## Features

- Collects medical information from NIMH and MedlinePlus.
- Cleans and preprocesses the collected documents.
- Splits documents into overlapping text chunks.
- Generates embeddings using Sentence Transformers.
- Stores and searches document embeddings using ChromaDB.
- Generates grounded answers using the Gemini API.
- Includes source citations in generated answers.
- Validates citations against retrieved sources.
- Refuses questions that cannot be answered from the available sources.
- Includes an evaluation dataset and automated evaluation script.

## Tech Stack

- Python
- Google Gemini API
- Sentence Transformers
- all-MiniLM-L6-v2
- ChromaDB
- Pytest
- Requests
- BeautifulSoup

## Project Structure

```text
MindSource/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── evaluation/
│   ├── questions.json
│   ├── run_evaluation.py
│   ├── results.json
│   ├── manual_scores.csv
│   └── evaluation_report.md
│
├── src/
│   ├── data_loader.py
│   ├── preprocessing.py
│   ├── chunking.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── retriever.py
│   ├── generator.py
│   ├── assistant.py
│   └── main.py
│
├── tests/
│   ├── test_chunking.py
│   ├── test_generator.py
│   └── test_assistant.py
│
├── .env.example
├── .gitignore
└── requirements.txt
```

## Installation

Clone the repository:

```bash
git clone https://github.com/kenzyyasser88/MindSource.git
cd MindSource
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Replace the placeholder with your own Gemini API key.

Never commit your `.env` file or expose your API key.

## Running the Project

Run the assistant:

```bash
python -m src.main
```

Type a question to receive an answer.

Type `exit` to stop the application.

## Running Tests

Run the automated tests:

```bash
python -m pytest -q
```

## Evaluation

The evaluation dataset contains 35 questions:
- 20 answerable questions.
- 10 partially answerable questions.
- 5 unanswerable questions.

The latest evaluation run achieved:

- Expected behavior: 35/35 (100%).
- Retrieval Recall@5 (source-level): 30/30 (100%).
- Citation source match: 30/30 (100%).
- Citation validation: All results passed.
- Correct exact refusals: 5/5.
- Execution errors: 0.

All previously problematic cases (Q26, Q28, and Q29) passed successfully in the latest evaluation run.

These results measure expected behavior, retrieval, and citation source matching. They do not independently verify the medical accuracy of every generated claim.

See `evaluation/evaluation_report.md` for the detailed evaluation report.

## Limitations

- Answers depend on the coverage and quality of the collected corpus.
- Retrieval success does not guarantee that every retrieved passage is relevant.
- Citation matching does not prove that every factual claim is fully supported.
- Partially answerable questions require manual review.
- Evaluation results apply only to the current dataset and corpus.
- The assistant is educational and is not a diagnostic or treatment service.
