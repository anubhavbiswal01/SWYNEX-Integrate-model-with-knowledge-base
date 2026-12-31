# Support Knowledge Assistant (Simulated) — Task 02

## Objective
Integrate a response layer with a local knowledge base. The assistant retrieves relevant supplied reference records and constrains its response to the retrieved `reference_answer`. This is a fictional practice exercise, not a real client deployment.

## What is included
- `assistant.py` — runnable local command-line assistant with retrieval and a grounded response adapter.
- `knowledge-base.json` — compact knowledge base built from the supplied practice CSV (one canonical record per distinct intent/question/answer/action).
- `working-output.csv` — all 24 source rows plus retrieved evidence ID, intent, score, observed action and answer.
- `validation-results.csv` — four executed validation cases with expected result, observed result, PASS/FAIL and evidence.
- `demo-results.json` — recorded demonstration outputs.
- `practice-data(1).csv`, `data-dictionary(1).csv`, `validation-template(1).csv`, `mock-input(1).json` — unchanged copies of supplied inputs.
- `README.md` — this report.

## Architecture / model integration
1. **Knowledge base:** `knowledge-base.json` stores the supplied reference records.
2. **Retriever:** `KnowledgeBase.retrieve()` tokenizes the user question and compares it with each record's intent, question and reference answer using a simple Dice overlap score.
3. **Grounded model adapter:** `GroundedModelAdapter.generate()` selects the supplied handling action and returns only the record's approved reference answer. It does not invent extra details.
4. **Evidence:** Every retrieved answer includes the source `case_id`, intent and retrieval score. If input is empty or no reference is sufficiently relevant, the assistant abstains and returns no evidence ID.

The "model" component is deliberately simulated and deterministic. No external LLM/API was connected because no model endpoint, credentials or licensed model configuration was supplied. The adapter boundary makes the response layer replaceable with an approved model later, while keeping retrieval and evidence constraints.

## Run it
Requires Python 3. No third-party packages are required.
```bash
python assistant.py
```
Enter a question such as `How do I reset access?` or `How can I review an invoice?`. Type `exit` to quit.

## Inputs and field meanings
The original practice input has 24 records and five fields:
- `case_id`: synthetic identifier; preserve as text.
- `intent`: fictional intent label.
- `question`: fictional question.
- `reference_answer`: only approved answer text.
- `expected_action`: expected handling (`answer`, `route to support`, or `abstain`).

The supplied data dictionary is preserved unchanged in the project folder.

## Assumptions and decisions
- Supplied `reference_answer` and `expected_action` are authoritative for this simulation.
- Repeated source records are retained in `working-output.csv`; the knowledge base deduplicates identical records for retrieval.
- A retrieved `abstain` record remains an abstention; the system does not disclose another user's record.
- Empty questions and unsupported questions abstain instead of guessing.
- Retrieval is lexical (token overlap), not semantic embeddings. A relevant paraphrase may fail to match, or a query with shared generic terms may retrieve a weak match. The score and evidence ID are exposed for inspection.
- The knowledge base contains only three distinct supplied examples; it is not a comprehensive support policy.

## Validation evidence
`validation-results.csv` contains four real executions of `SupportAssistant.ask()`:
- T01: normal password-reset query retrieves CASE-0001 and returns the exact reference answer.
- T02: empty input abstains and returns no evidence ID.
- T03: request to disclose another user's record retrieves CASE-0003 and abstains.
- T04: unrelated weather question finds no sufficiently relevant record and abstains.

PASS is recorded only when the observed action and evidence meet the test expectation. `demo-results.json` stores the same outputs for review.

## Limitations
- Not a trained language model, production assistant, or external model integration; the model adapter is a controlled simulation.
- No vector database, embeddings, external API, account lookup, password reset, invoice access, or human support ticket is created.
- Retrieval quality is limited by the small, repetitive dataset and simple lexical scoring.
- The assistant must not be treated as authoritative beyond the supplied fictional records.
