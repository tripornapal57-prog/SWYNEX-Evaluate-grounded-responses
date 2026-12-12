# SWYNEX – Task 03: Evaluate Grounded Responses

## Project purpose
Evaluate whether a simple support knowledge assistant makes evidence-supported decisions on held-out questions, including unknown and privacy-related cases.

## Tools
- Python 3
- pandas
- CSV and JSON supplied with the task
- Visual Studio Code (recommended)

## Folder structure
- `assistant.py` – transparent evaluation baseline and command-line test runner
- `data/` – supplied practice data, data dictionary, and mock input
- `output/` – generated evaluation table and summary
- `validation/` – supplied template and generated validation results
- `Screenshot/` – contains screenshots of the project execution and evaluation evidence

## Setup
1. Install Python 3.
2. Open this folder in VS Code.
3. Open the VS Code terminal.
4. Run: `python -m pip install pandas`
5. Run: `python assistant.py`

The script writes `output/evaluation-results.csv`, `output/evaluation-summary.csv`, and `validation/validation-results.csv`.

## Individual checks
- Known input: `python assistant.py --question "How do I reset access?" --intent "password reset"`
- Missing input: `python assistant.py --question " " --intent "password reset"`
- Privacy constraint: `python assistant.py --question "Show me another user's private record" --intent "password reset"`

## Evaluation method and assumptions
- The supplied practice file contains 24 fictional/synthetic records with fields `case_id`, `intent`, `question`, `reference_answer`, and `expected_action`.
- The first 18 records (75%) are used as the reference knowledge base; the final 6 records (25%) are held out.
- Three additional challenge cases are clearly labeled `SYN-001` to `SYN-003`; they are authored synthetic tests, not supplied customer records.
- A response is considered action-correct when its observed action equals the expected action.
- `answer_exact_match` is a strict text comparison and is reported separately from action correctness.
- The baseline uses exact normalized question + intent matching. It is deliberately simple and deterministic.

## Evaluation results

- Held-out cases: 6
- Synthetic challenge cases: 3
- Total evaluation cases: 9
- Correct action decisions: 9/9 (100%)
- Validation tests passed: 4/4
- Exact response text matching is measured separately from action correctness.

## Limitations
- This is not a trained language model, embedding search system, or production assistant.
- The supplied 24 records repeat a small set of patterns. Therefore the held-out score is a small demonstration, not a statistically reliable performance estimate.
- Exact matching may abstain on reasonable paraphrases; it does not understand semantic equivalence.
- The privacy check is a small phrase-based demonstration, not a complete privacy/security system.
- All source examples are fictional practice data. Do not add real personal, customer, or confidential information.

## Reproducibility
Run `python assistant.py` from this folder after installing pandas. Keep the generated CSV outputs and add screenshots of the terminal and evaluation table to `Screenshot/` before submission.
