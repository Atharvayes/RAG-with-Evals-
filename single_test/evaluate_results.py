
# import json
# from pathlib import Path

# start_time = time.perf_counter()

# response = ask(question)

# latency_seconds = time.perf_counter() - start_time

# from deepeval.metrics import (
#     AnswerRelevancyMetric,
#     FaithfulnessMetric,
#     ContextualRelevancyMetric,
#     GEval,
# )

# from deepeval.test_case import (
#     LLMTestCase,
#     SingleTurnParams,
# )

# from RAGstructure.eval_model import GroqJudge


# # --------------------------------------------------
# # File paths
# # --------------------------------------------------

# INPUT_FILE = Path("results1.jsonl")
# OUTPUT_FILE = Path("evaluated_results1.jsonl")


# # --------------------------------------------------
# # Load results
# # --------------------------------------------------

# if not INPUT_FILE.exists():
#     raise FileNotFoundError(
#         f"Input file not found: {INPUT_FILE.resolve()}"
#     )

# with open(INPUT_FILE, "r", encoding="utf-8") as file:
#     results = [
#         json.loads(line)
#         for line in file
#         if line.strip()
#     ]

# print(f"Loaded {len(results)} test cases")


# # --------------------------------------------------
# # Initialize Groq judge
# # --------------------------------------------------

# judge = GroqJudge()


# # --------------------------------------------------
# # Initialize DeepEval metrics
# # --------------------------------------------------

# answer_relevancy = AnswerRelevancyMetric(
#     threshold=0.7,
#     model=judge,
#     include_reason=True,
# )

# faithfulness = FaithfulnessMetric(
#     threshold=0.7,
#     model=judge,
#     include_reason=True,
# )

# context_relevancy = ContextualRelevancyMetric(
#     threshold=0.7,
#     model=judge,
#     include_reason=True,
# )

# correctness = GEval(
#     name="Correctness",
#     criteria=(
#         "Determine whether the actual output is factually correct "
#         "based on the expected output. Check whether the actual "
#         "answer contains the essential information, avoids "
#         "contradictions, and does not introduce factual errors. "
#         "Do not require identical wording."
#     ),
#     evaluation_params=[
#         SingleTurnParams.ACTUAL_OUTPUT,
#         SingleTurnParams.EXPECTED_OUTPUT,
#     ],
#     model=judge,
#     threshold=0.7,
# )


# # --------------------------------------------------
# # Metrics collection
# # --------------------------------------------------

# metrics = {
#     "answer_relevancy": answer_relevancy,
#     "faithfulness": faithfulness,
#     "context_relevancy": context_relevancy,
#     "correctness": correctness,
# }


# # --------------------------------------------------
# # Evaluate each result
# # --------------------------------------------------

# evaluated_results = []

# for i, result in enumerate(results, start=1):

#     print(f"\nEvaluating test {i}/{len(results)}")

#     question = result["question"]
#     actual_answer = result["actual_answer"]
#     expected_answer = result["expected_answer"]

#     # Normalize context to list[str]
#     context = result["context"]

#     if isinstance(context, str):
#         retrieval_context = [context]

#     elif isinstance(context, list):
#         retrieval_context = [
#             str(chunk) for chunk in context
#         ]

#     else:
#         retrieval_context = [str(context)]

#     # Create DeepEval test case
#     test_case = LLMTestCase(
#         input=question,
#         actual_output=actual_answer,
#         expected_output=expected_answer,
#         retrieval_context=retrieval_context,
#     )

#     # Store evaluation scores
#     metric_scores = {}

#     for metric_name, metric in metrics.items():

#         print(f"Running {metric_name}...")

#         try:
#             metric.measure(test_case)

#             score = metric.score
#             reason = metric.reason

#             metric_scores[metric_name] = score
#             metric_scores[f"{metric_name}_reason"] = reason

#             print("Score:", score)
#             print("Reason:", reason)

#         except Exception as error:

#             print(f"{metric_name} failed: {error}")

#             metric_scores[metric_name] = None
#             metric_scores[f"{metric_name}_reason"] = str(error)

#     # Combine original result with evaluation scores
#     evaluated_result = {
#         **result,
#         **metric_scores,
#     }

#     evaluated_results.append(evaluated_result)


# # --------------------------------------------------
# # Save evaluated results
# # --------------------------------------------------

# with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

#     for result in evaluated_results:

#         file.write(
#             json.dumps(
#                 result,
#                 ensure_ascii=False,
#             ) + "\n"
#         )


# # --------------------------------------------------
# # Print summary
# # --------------------------------------------------

# print("\n" + "=" * 60)
# print("EVALUATION SUMMARY")
# print("=" * 60)

# for metric_name in metrics:

#     scores = [
#         result[metric_name]
#         for result in evaluated_results
#         if result.get(metric_name) is not None
#     ]

#     if scores:

#         average_score = sum(scores) / len(scores)

#         print(
#             f"{metric_name}: "
#             f"{average_score:.4f} "
#             f"({len(scores)}/{len(results)} successful)"
#         )

#     else:

#         print(f"{metric_name}: No successful evaluations")


# print(f"\nDone! Results saved to {OUTPUT_FILE.resolve()}")






# import json
# import statistics
# from pathlib import Path

# from dotenv import load_dotenv

# from deepeval.metrics import (
#     AnswerRelevancyMetric,
#     FaithfulnessMetric,
#     ContextualRelevancyMetric,
#     GEval,
# )
# from deepeval.test_case import LLMTestCase, SingleTurnParams

# from RAGstructure.eval_model import GroqJudge


# # --------------------------------------------------
# # Paths and environment
# # --------------------------------------------------

# PROJECT_ROOT = Path(__file__).resolve().parent.parent

# INPUT_FILE = PROJECT_ROOT / "results1.jsonl"
# OUTPUT_FILE = PROJECT_ROOT / "evaluated_results1.jsonl"

# load_dotenv(PROJECT_ROOT / ".env")


# # --------------------------------------------------
# # Initialize Groq judge
# # --------------------------------------------------

# judge = GroqJudge()


# # --------------------------------------------------
# # Initialize evaluation metrics
# # --------------------------------------------------

# answer_relevancy = AnswerRelevancyMetric(
#     model=judge,
#     threshold=0.7,
#     include_reason=True,
# )

# faithfulness = FaithfulnessMetric(
#     model=judge,
#     threshold=0.7,
#     include_reason=True,
# )

# # Retrieval relevancy:
# # checks whether retrieved context is relevant to the question.
# retrieval_relevancy = ContextualRelevancyMetric(
#     model=judge,
#     threshold=0.7,
#     include_reason=True,
# )

# correctness = GEval(
#     name="Correctness",
#     criteria=(
#         "Evaluate whether the actual answer is factually correct "
#         "compared with the expected answer. Consider whether the "
#         "answer conveys the same essential information."
#     ),
#     evaluation_params=[
#         SingleTurnParams.ACTUAL_OUTPUT,
#         SingleTurnParams.EXPECTED_OUTPUT,
#     ],
#     model=judge,
#     threshold=0.7,
#     include_reason=True,
# )

# # Citation relevancy:
# # checks whether citations in the answer support its claims
# # using the retrieved context.
# citation_relevancy = GEval(
#     name="Citation Relevancy",
#     criteria=(
#         "Evaluate whether the citations in the actual answer are "
#         "relevant and support the factual claims they are attached to. "
#         "Check whether cited sources or page references can be found "
#         "in the retrieval context. Penalize irrelevant, incorrect, "
#         "unsupported, or missing citations. If the answer contains "
#         "factual claims but no citations, assign a low score."
#     ),
#     evaluation_params=[
#         SingleTurnParams.INPUT,
#         SingleTurnParams.ACTUAL_OUTPUT,
#         SingleTurnParams.RETRIEVAL_CONTEXT,
#     ],
#     model=judge,
#     threshold=0.7,
#     include_reason=True,
# )


# metrics = {
#     "answer_relevancy": answer_relevancy,
#     "faithfulness": faithfulness,
#     "retrieval_relevancy": retrieval_relevancy,
#     "correctness": correctness,
#     "citation_relevancy": citation_relevancy,
# }


# # --------------------------------------------------
# # Load results
# # --------------------------------------------------

# if not INPUT_FILE.exists():
#     raise FileNotFoundError(
#         f"Input file not found: {INPUT_FILE}\n"
#         "Run generate_results.py first."
#     )

# with open(INPUT_FILE, "r", encoding="utf-8") as file:
#     results = [
#         json.loads(line)
#         for line in file
#         if line.strip()
#     ]


# evaluated_results = []


# # --------------------------------------------------
# # Evaluate sequentially
# # --------------------------------------------------

# for i, result in enumerate(results, start=1):

#     print(f"\nEvaluating test {i}/{len(results)}")

#     question = result["question"]
#     actual_answer = result["actual_answer"]
#     expected_answer = result.get("expected_answer", "")

#     context = result.get("context", [])

#     if isinstance(context, str):
#         retrieval_context = [context]

#     elif isinstance(context, list):
#         retrieval_context = [
#             str(chunk) for chunk in context
#         ]

#     else:
#         retrieval_context = [str(context)]

#     test_case = LLMTestCase(
#         input=question,
#         actual_output=actual_answer,
#         expected_output=expected_answer,
#         retrieval_context=retrieval_context,
#     )

#     evaluation_result = dict(result)
#     evaluation_result["evaluations"] = {}

#     for metric_name, metric in metrics.items():

#         print(f"Running {metric_name}...")

#         try:
#             metric.measure(test_case)

#             score = metric.score
#             reason = metric.reason

#             evaluation_result["evaluations"][metric_name] = {
#                 "score": score,
#                 "reason": reason,
#             }

#             print(f"{metric_name} score: {score}")

#         except Exception as error:

#             evaluation_result["evaluations"][metric_name] = {
#                 "score": None,
#                 "reason": str(error),
#             }

#             print(f"{metric_name} failed: {error}")

#     evaluated_results.append(evaluation_result)


# # --------------------------------------------------
# # Save evaluated results
# # --------------------------------------------------

# with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

#     for result in evaluated_results:
#         file.write(
#             json.dumps(result, ensure_ascii=False) + "\n"
#         )


# # --------------------------------------------------
# # Evaluation summary
# # --------------------------------------------------

# print("\n" + "=" * 60)
# print("EVALUATION SUMMARY")
# print("=" * 60)

# for metric_name in metrics:

#     scores = [
#         result["evaluations"][metric_name]["score"]
#         for result in evaluated_results
#         if result["evaluations"][metric_name]["score"] is not None
#     ]

#     if scores:
#         average_score = statistics.mean(scores)

#         print(
#             f"{metric_name}: "
#             f"{average_score:.4f} "
#             f"({len(scores)}/{len(results)} successful)"
#         )
#     else:
#         print(f"{metric_name}: No successful evaluations")


# # --------------------------------------------------
# # Latency evaluation
# # --------------------------------------------------

# latencies = [
#     result["latency_seconds"]
#     for result in evaluated_results
#     if isinstance(result.get("latency_seconds"), (int, float))
# ]

# print("\n" + "=" * 60)
# print("LATENCY SUMMARY")
# print("=" * 60)

# if latencies:

#     average_latency = statistics.mean(latencies)
#     min_latency = min(latencies)
#     max_latency = max(latencies)

#     sorted_latencies = sorted(latencies)

#     # Nearest-rank 95th percentile
#     p95_index = max(
#         0,
#         int(0.95 * len(sorted_latencies)) - 1
#     )

#     p95_latency = sorted_latencies[p95_index]

#     print(f"Average latency: {average_latency:.4f} seconds")
#     print(f"Minimum latency: {min_latency:.4f} seconds")
#     print(f"Maximum latency: {max_latency:.4f} seconds")
#     print(f"P95 latency: {p95_latency:.4f} seconds")

# else:
#     print(
#         "No latency data found. "
#         "Run generate_results.py again to record latency."
#     )


# print("\n" + "=" * 60)
# print(f"Results saved to: {OUTPUT_FILE}")
# print("=" * 60)






import json
import time
from pathlib import Path
from statistics import mean

from deepeval.metrics import (
    AnswerRelevancyMetric,
    FaithfulnessMetric,
    ContextualRelevancyMetric,
    GEval,
)
from deepeval.test_case import LLMTestCase, SingleTurnParams

from RAGstructure.eval_model import GroqJudge


# ---------------------------------------------------------
# File paths
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "results1.jsonl"
OUTPUT_FILE = PROJECT_ROOT / "evaluated_results1.jsonl"


# ---------------------------------------------------------
# Evaluation settings
# ---------------------------------------------------------

THRESHOLD = 0.7

judge = GroqJudge(
    model="openai/gpt-oss-20b"
)


# ---------------------------------------------------------
# Initialize metrics
# ---------------------------------------------------------

answer_relevancy = AnswerRelevancyMetric(
    model=judge,
    threshold=THRESHOLD,
    include_reason=True,
)

faithfulness = FaithfulnessMetric(
    model=judge,
    threshold=THRESHOLD,
    include_reason=True,
)

retrieval_relevancy = ContextualRelevancyMetric(
    model=judge,
    threshold=THRESHOLD,
    include_reason=True,
)

correctness = GEval(
    name="Correctness",
    criteria=(
        "Evaluate whether the actual answer correctly answers the input "
        "question and agrees with the expected answer. "
        "Penalize factual errors, missing important information, "
        "and unsupported claims."
    ),
    evaluation_params=[
        SingleTurnParams.INPUT,
        SingleTurnParams.ACTUAL_OUTPUT,
        SingleTurnParams.EXPECTED_OUTPUT,
    ],
    model=judge,
    threshold=THRESHOLD,
)

citation_relevancy = GEval(
    name="Citation Relevancy",
    criteria=(
        "Evaluate whether the citations in the actual answer are relevant "
        "to the factual claims they accompany. Check whether the cited "
        "source information is present in the retrieval context and supports "
        "the claims. Penalize irrelevant, incorrect, or unsupported citations. "
        "If the answer contains factual claims but no citations, penalize it."
    ),
    evaluation_params=[
        SingleTurnParams.INPUT,
        SingleTurnParams.ACTUAL_OUTPUT,
        SingleTurnParams.RETRIEVAL_CONTEXT,
    ],
    model=judge,
    threshold=THRESHOLD,
)


METRICS = {
    "answer_relevancy": answer_relevancy,
    "faithfulness": faithfulness,
    "retrieval_relevancy": retrieval_relevancy,
    "correctness": correctness,
    "citation_relevancy": citation_relevancy,
}


# ---------------------------------------------------------
# Helper functions
# ---------------------------------------------------------

def normalize_context(context):
    """
    Convert retrieval context into a list of strings.
    """

    if context is None:
        return []

    if isinstance(context, str):
        return [context]

    if isinstance(context, list):
        normalized = []

        for item in context:
            if isinstance(item, str):
                normalized.append(item)

            elif isinstance(item, dict):
                normalized.append(
                    item.get("page_content")
                    or item.get("content")
                    or item.get("text")
                    or str(item)
                )

            else:
                normalized.append(str(item))

        return normalized

    return [str(context)]


def safe_score(metric):
    """
    Return metric score as a float, or None if unavailable.
    """

    score = getattr(metric, "score", None)

    if score is None:
        return None

    try:
        return float(score)
    except (TypeError, ValueError):
        return None


def safe_reason(metric):
    """
    Return the metric reason without crashing if unavailable.
    """

    return getattr(metric, "reason", None)


# ---------------------------------------------------------
# Load results
# ---------------------------------------------------------

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Input file not found: {INPUT_FILE}\n"
        "Run your results generation script first."
    )

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    results = [
        json.loads(line)
        for line in file
        if line.strip()
    ]

if not results:
    raise ValueError(
        f"No evaluation records found in {INPUT_FILE}"
    )


# ---------------------------------------------------------
# Evaluate each result
# ---------------------------------------------------------

evaluated_results = []

total = len(results)

for index, result in enumerate(results, start=1):

    question = result.get("question", "")
    actual_answer = result.get("actual_answer", "")
    expected_answer = result.get("expected_answer", "")

    context = normalize_context(
        result.get("context", [])
    )

    print(
        f"\nEvaluating {index}/{total}: "
        f"{question[:100]}"
    )

    test_case = LLMTestCase(
        input=question,
        actual_output=actual_answer,
        expected_output=expected_answer,
        retrieval_context=context,
    )

    evaluated_record = {
        "question": question,
        "actual_answer": actual_answer,
        "expected_answer": expected_answer,
        "context": context,
        "latency_seconds": result.get("latency_seconds"),
        "metrics": {},
    }

    for metric_name, metric in METRICS.items():

        print(f"  Running {metric_name}...")

        try:
            start_time = time.perf_counter()

            metric.measure(test_case)

            evaluation_time = (
                time.perf_counter() - start_time
            )

            score = safe_score(metric)
            reason = safe_reason(metric)

            evaluated_record["metrics"][metric_name] = {
                "score": score,
                "reason": reason,
                "success": (
                    score >= THRESHOLD
                    if score is not None
                    else None
                ),
                "evaluation_time_seconds": round(
                    evaluation_time, 4
                ),
            }

            print(
                f"    Score: {score}"
                if score is not None
                else "    Score: unavailable"
            )

        except Exception as error:

            print(
                f"    ERROR in {metric_name}: {error}"
            )

            evaluated_record["metrics"][metric_name] = {
                "score": None,
                "reason": str(error),
                "success": None,
                "evaluation_time_seconds": None,
            }

    evaluated_results.append(evaluated_record)


# ---------------------------------------------------------
# Save evaluated results
# ---------------------------------------------------------

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8",
) as file:

    for record in evaluated_results:
        file.write(
            json.dumps(
                record,
                ensure_ascii=False,
            )
            + "\n"
        )

print(
    f"\nEvaluated results saved to:\n{OUTPUT_FILE}"
)


# ---------------------------------------------------------
# Print evaluation summary table
# ---------------------------------------------------------

print("\n" + "=" * 75)
print("                 RAG EVALUATION SUMMARY")
print("=" * 75)

print(
    f"{'Metric':<25}"
    f"{'Avg Score':>12}"
    f"{'Passed':>12}"
    f"{'Failed':>12}"
    f"{'Errors':>10}"
)

print("-" * 75)

for metric_name in METRICS:

    scores = []
    passed = 0
    failed = 0
    errors = 0

    for record in evaluated_results:

        metric_result = record["metrics"].get(
            metric_name, {}
        )

        score = metric_result.get("score")

        if score is None:
            errors += 1
            continue

        scores.append(score)

        if score >= THRESHOLD:
            passed += 1
        else:
            failed += 1

    average_score = (
        mean(scores)
        if scores
        else None
    )

    average_display = (
        f"{average_score:.3f}"
        if average_score is not None
        else "N/A"
    )

    print(
        f"{metric_name:<25}"
        f"{average_display:>12}"
        f"{passed:>12}"
        f"{failed:>12}"
        f"{errors:>10}"
    )

print("-" * 75)
print(f"Total test cases: {total}")
print(f"Threshold: {THRESHOLD}")


# ---------------------------------------------------------
# Latency summary
# ---------------------------------------------------------

latencies = []

for record in evaluated_results:

    latency = record.get("latency_seconds")

    if latency is not None:
        try:
            latencies.append(float(latency))
        except (TypeError, ValueError):
            pass

if latencies:

    sorted_latencies = sorted(latencies)

    p95_index = max(
        0,
        int(0.95 * len(sorted_latencies)) - 1,
    )

    p95_latency = sorted_latencies[p95_index]

    print("\n" + "=" * 45)
    print("              LATENCY SUMMARY")
    print("=" * 45)

    print(
        f"Average latency: {mean(latencies):.3f} seconds"
    )

    print(
        f"Minimum latency: {min(latencies):.3f} seconds"
    )

    print(
        f"Maximum latency: {max(latencies):.3f} seconds"
    )

    print(
        f"P95 latency:     {p95_latency:.3f} seconds"
    )

else:

    print(
        "\nNo latency_seconds found in results1.jsonl."
    )

print("\nEvaluation completed.")
