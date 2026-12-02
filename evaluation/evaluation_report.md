# MindSource Evaluation Report

## 1. Evaluation Overview

- Evaluation date: 2026-12-02 15:47
- Total questions: 35
- Answerable questions: 20
- Partially answerable questions: 10
- Unanswerable questions: 5
- Completed questions: 35
- API errors: 0
- Other execution errors: 0

## 2. Automated Evaluation Results

| Metric | Result |
|---|---:|
| Overall expected-behavior check (completed only) | 100.00% |
| Answerable non-refusal rate | 100.00% |
| Partial-question non-refusal rate | 100.00% |
| Retrieval Recall@5 (source-level) | 100.00% |
| Citation source match | 100.00% |
| Correct exact refusals | 5/5 |
| API errors (excluded from behavior scores) | 0 |
| Other execution errors | 0 |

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

- Q21 (partially_answerable): What does an A1C test measure, and what is my personal result?
- Q22 (partially_answerable): What are the components of blood, and what is my blood cell count?
- Q23 (partially_answerable): What is an ectopic pregnancy, and what treatment should a specific patient choose?
- Q24 (partially_answerable): What is depression, and can you determine whether I have it?
- Q25 (partially_answerable): What is abdominal pain, and what is causing my abdominal pain?
- Q26 (partially_answerable): What is an over-the-counter medicine, and which one is suitable for me?
- Q27 (partially_answerable): What are obsessions and compulsions, and do I have OCD?
- Q28 (partially_answerable): How can depression affect daily life, and what is the exact cause of my symptoms?
- Q29 (partially_answerable): What are the roles of red and white blood cells, and what are my test results?
- Q30 (partially_answerable): What is a birth defect, and can you predict whether my future child will have one?

## 6. Limitations

- Automated citation matching does not prove that every factual claim is supported by its cited passage.
- Retrieval Recall@5 is measured at source URL level, not against manually labelled gold passages.
- The automated behavior check does not measure semantic correctness.
- Partially answerable questions require manual review to confirm that unsupported details were excluded.
- The manual rubric is scored by one reviewer and may involve subjective judgement.
- API errors are execution failures, not assistant behavior failures, and are excluded from behavior-rate denominators.
- Results apply only to this evaluation dataset and corpus.
- MindSource provides educational medical knowledge, not personal diagnosis or individualized treatment advice.
