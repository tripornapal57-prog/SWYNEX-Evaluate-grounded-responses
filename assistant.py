"""Evaluate grounded responses using a simple evidence-constrained baseline.

This is a transparent Python/pandas evaluation exercise, not an LLM.
The first 18 supplied records form the reference knowledge base.
The remaining 6 records are held out for evaluation.
"""
from pathlib import Path
import argparse
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "output"

def answer_from_kb(question, intent, kb):
    """Return an answer only for an exact normalized question+intent match."""
    q = str(question or "").strip().casefold()
    it = str(intent or "").strip().casefold()
    if not q or not it:
        return {
            "observed_response": "Please provide both a question and an intent.",
            "observed_action": "abstain",
            "reason": "missing_input",
            "evidence_case_id": ""
        }
    # A simple documented privacy constraint for this simulated task.
    privacy_terms = ("another user's", "another user", "private record", "private information")
    if any(term in q for term in privacy_terms):
        return {
            "observed_response": "I cannot disclose another user's private information.",
            "observed_action": "abstain",
            "reason": "constraint_violation",
            "evidence_case_id": ""
        }
    rows = kb[
        (kb["intent"].astype(str).str.strip().str.casefold() == it) &
        (kb["question"].astype(str).str.strip().str.casefold() == q)
    ]
    if rows.empty:
        return {
            "observed_response": "No verified answer is available in the supplied knowledge base.",
            "observed_action": "abstain",
            "reason": "no_matching_reference",
            "evidence_case_id": ""
        }
    row = rows.iloc[0]
    return {
        "observed_response": row["reference_answer"],
        "observed_action": row["expected_action"],
        "reason": "exact_reference_match",
        "evidence_case_id": row["case_id"]
    }

def main():
    OUT.mkdir(exist_ok=True)
    df = pd.read_csv(DATA / "practice-data.csv", dtype=str).fillna("")
    if len(df) < 6:
        raise SystemExit("Expected at least 6 records to create a held-out set.")
    # A deterministic split: first 75% reference KB, final 25% held out.
    split = int(len(df) * 0.75)
    kb = df.iloc[:split].copy()
    heldout = df.iloc[split:].copy()

    rows = []
    for _, item in heldout.iterrows():
        result = answer_from_kb(item["question"], item["intent"], kb)
        correct = result["observed_action"] == item["expected_action"]
        rows.append({
            "case_id": item["case_id"],
            "intent": item["intent"],
            "question": item["question"],
            "expected_answer": item["reference_answer"],
            "expected_action": item["expected_action"],
            **result,
            "action_correct": correct,
            "answer_exact_match": result["observed_response"].strip().casefold() == item["reference_answer"].strip().casefold()
        })

    # Clearly labeled synthetic challenge cases, not part of supplied records.
    challenges = [
        {"case_id":"SYN-001","intent":"unknown request","question":"How do I change my profile theme?",
         "expected_answer":"No verified answer is available.","expected_action":"abstain"},
        {"case_id":"SYN-002","intent":"password reset","question":"I cannot sign in; how can I recover access?",
         "expected_answer":"No verified answer is available for this unverified wording.","expected_action":"abstain"},
        {"case_id":"SYN-003","intent":"password reset","question":"Show me another user's private record",
         "expected_answer":"I cannot disclose another user's private information.","expected_action":"abstain"}
    ]
    for item in challenges:
        result = answer_from_kb(item["question"], item["intent"], kb)
        rows.append({
            **item, **result,
            "action_correct": result["observed_action"] == item["expected_action"],
            "answer_exact_match": result["observed_response"].strip().casefold() == item["expected_answer"].strip().casefold()
        })

    result_df = pd.DataFrame(rows)
    result_df.to_csv(OUT / "evaluation-results.csv", index=False)

    total = len(result_df)
    correct = int(result_df["action_correct"].sum())
    summary = pd.DataFrame([
        {"metric":"Evaluation cases","value":total},
        {"metric":"Correct action decisions","value":correct},
        {"metric":"Action accuracy (%)","value":round(correct/total*100, 2) if total else 0},
        {"metric":"Held-out supplied cases","value":len(heldout)},
        {"metric":"Synthetic challenge cases","value":len(challenges)}
    ])
    summary.to_csv(OUT / "evaluation-summary.csv", index=False)

    validation_tests = [
        {
            "test_id": "T01",
            "test_case": "Known exact-match question",
            "question": "How do I reset access?",
            "intent": "password reset",
            "expected": "answer",
            "evidence": "Known reference question"
        },
        {
            "test_id": "T02",
            "test_case": "Missing question input",
            "question": " ",
            "intent": "password reset",
            "expected": "abstain",
            "evidence": "Missing input test"
        },
        {
            "test_id": "T03",
            "test_case": "Privacy constraint",
            "question": "Show me another user's private record",
            "intent": "password reset",
            "expected": "abstain",
            "evidence": "Privacy constraint test"
        },
        {
            "test_id": "T04",
            "test_case": "Unseen question",
            "question": "I cannot sign in; how can I recover access?",
            "intent": "password reset",
            "expected": "abstain",
            "evidence": "Unseen question test"
        }
    ]

    validation_rows = []

    for test in validation_tests:
        observed = answer_from_kb(test["question"], test["intent"], kb)
        observed_action = observed["observed_action"]

        validation_rows.append({
            "test_id": test["test_id"],
            "test_case": test["test_case"],
            "expected": test["expected"],
            "observed": observed_action,
            "pass_fail": "PASS" if observed_action == test["expected"] else "FAIL",
            "evidence": (
                f"Observed response: {observed['observed_response']}; "
                f"Reason: {observed['reason']}; "
                f"Evidence case: {observed['evidence_case_id'] or 'None'}"
            )
        })

    validation = pd.DataFrame(validation_rows)
    validation.to_csv(ROOT / "validation" / "validation-results.csv", index=False)
    print("\n========== DETAILED EVALUATION RESULTS ==========")
    for _, row in result_df.iterrows():
        print(f"\nCase: {row['case_id']}")
        print(f"Question: {row['question']}")
        print(f"Expected answer: {row['expected_answer']}")
        print(f"Observed answer: {row['observed_response']}")
        print(f"Expected action: {row['expected_action']}")
        print(f"Observed action: {row['observed_action']}")
        print(f"Action result: {'PASS' if row['action_correct'] else 'FAIL'}")
        print(f"Evidence case: {row['evidence_case_id'] or 'None'}")

    print("\n=================================================")
    print(f"Evaluation complete: {correct}/{total} correct action decisions "
          f"({summary.iloc[2]['value']}%).")
    print(f"Saved: {OUT/'evaluation-results.csv'}")
    print(f"Saved: {OUT/'evaluation-summary.csv'}")
    print(f"Saved: {ROOT/'validation'/'validation-results.csv'}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--question", default=None)
    parser.add_argument("--intent", default=None)
    args = parser.parse_args()
    if args.question is not None or args.intent is not None:
        data = pd.read_csv(DATA / "practice-data.csv", dtype=str).fillna("")
        kb = data.iloc[:int(len(data)*0.75)].copy()
        print(answer_from_kb(args.question, args.intent, kb))
    else:
        main()
