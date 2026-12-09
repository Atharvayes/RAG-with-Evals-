
import json
from pathlib import Path
import time

from RAGstructure.agent import ask





# Questions for evaluating your RAG system
test_questions = [
    {
        "question": "When is a player penalized for offside?",
        "expected_answer": (
            "A player in an offside position is penalized only "
            "when they become involved in active play."
        ),
    },
    {
        "question": "Can a player be offside directly from a throw-in?",
        "expected_answer": (
            "No. A player cannot be offside directly from a throw-in."
        ),
    },
    {
        "question": "Can a player be offside directly from a goal kick?",
        "expected_answer": (
            "No. A player cannot be offside directly from a goal kick."
        ),
    },
    {
        "question": "Can a player be offside directly from a corner kick?",
        "expected_answer": (
            "No. A player cannot be offside directly from a corner kick."
        ),
    },
]

OUTPUT_FILE = Path("results1.jsonl")


def generate_results():
    with OUTPUT_FILE.open("w", encoding="utf-8") as file:

        for i, test in enumerate(test_questions, start=1):
            question = test["question"]

            print(f"\nProcessing question {i}/{len(test_questions)}")
            print(f"Question: {question}")

            start_time = time.perf_counter()

            # Run the question through your RAG agent
            result = ask(question)

            latency_seconds = time.perf_counter() - start_time

            actual_answer = result["answer"]
            context = result["context"]

            # Save the result in JSONL format
            record = {
                "question": question,
                "actual_answer": actual_answer,
                "expected_answer": test["expected_answer"],
                "context": context,
            }

            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

            print(f"Answer: {actual_answer}")

    print(f"\nResults saved to: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    generate_results()
