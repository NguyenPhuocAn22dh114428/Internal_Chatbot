import json
import sys
sys.path.insert(0, "./backend")
from rag_chain import build_chain

def run_eval(questions_file="tests/sample_questions.json"):
    chain = build_chain()
    questions = json.load(open(questions_file, encoding="utf-8"))
    passed, failed, skipped = 0, 0, 0

    for q in questions:
        if q.get("expected_answer") is None:
            skipped += 1
            continue
        result = chain.invoke({"query": q["question"]})
        answer = result["result"].lower()
        expected = q["expected_answer"].lower()
        ok = expected in answer
        status = "PASS" if ok else "FAIL"
        if ok: passed += 1
        else: failed += 1
        print(f"[{status}] #{q['id']} {q['question'][:55]}")
        if not ok:
            print(f"       Expected : {q['expected_answer']}")
            print(f"       Got      : {result['result'][:120]}")

    print(f"\nKết quả: {passed} pass / {failed} fail / {skipped} skipped")
    print(f"Accuracy: {passed/(passed+failed)*100:.1f}%")

if __name__ == "__main__":
    run_eval()