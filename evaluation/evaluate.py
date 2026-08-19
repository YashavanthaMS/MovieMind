import json
import sys
from pathlib import Path


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# PROJECT IMPORTS
# ============================================================

from dialogue.dialogue_manager import DialogueManager
from retrieval.tfidf_retriever import TfidfRetriever
from extraction.answer_extractor import AnswerExtractor
from knowledge.knowledge_base import KnowledgeBase


# ============================================================
# TEXT NORMALIZATION
# ============================================================

def normalize(text):
    return " ".join(
        str(text).lower().strip().split()
    )


# ============================================================
# EXACT MATCH
# ============================================================

def exact_match(predicted, expected):

    return int(
        normalize(predicted) == normalize(expected)
    )


# ============================================================
# TOKEN F1
# ============================================================

def token_f1(predicted, expected):

    predicted_tokens = normalize(predicted).split()
    expected_tokens = normalize(expected).split()

    if not predicted_tokens or not expected_tokens:
        return 0.0

    common = set(predicted_tokens) & set(expected_tokens)

    common_count = sum(
        min(
            predicted_tokens.count(token),
            expected_tokens.count(token)
        )
        for token in common
    )

    if common_count == 0:
        return 0.0

    precision = common_count / len(predicted_tokens)
    recall = common_count / len(expected_tokens)

    if precision + recall == 0:
        return 0.0

    return (
        2 * precision * recall
        / (precision + recall)
    )


# ============================================================
# MAIN
# ============================================================

def main():

    # --------------------------------------------------------
    # Evaluation dataset
    # --------------------------------------------------------

    dataset_path = (
        PROJECT_ROOT
        / "data"
        / "qa_dataset.json"
    )

    if not dataset_path.exists():

        print("ERROR: qa_dataset.json was not found.")

        print(
            f"Expected location:\n{dataset_path}"
        )

        return

    dataset = json.loads(
        dataset_path.read_text(
            encoding="utf-8"
        )
    )

    # --------------------------------------------------------
    # Header
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("             QA & CHATBOT SYSTEM EVALUATION")
    print("=" * 70)

    print()
    print(
        f"Evaluation Questions: {len(dataset)}"
    )

    # --------------------------------------------------------
    # Load components
    # --------------------------------------------------------

    retriever = TfidfRetriever(
        str(
            PROJECT_ROOT
            / "data"
            / "documents.txt"
        )
    )

    extractor = AnswerExtractor()

    knowledge = KnowledgeBase(
        str(
            PROJECT_ROOT
            / "data"
            / "knowledge_base.json"
        )
    )

    manager = DialogueManager(
        retriever,
        extractor,
        knowledge
    )

    # --------------------------------------------------------
    # Score storage
    # --------------------------------------------------------

    exact_scores = []
    f1_scores = []

    # --------------------------------------------------------
    # Evaluate questions
    # --------------------------------------------------------

    for number, item in enumerate(
        dataset,
        start=1
    ):

        question = item["question"]
        expected = item["answer"]

        result = manager.answer(
            question
        )

        predicted = result["answer"]

        em = exact_match(
            predicted,
            expected
        )

        f1 = token_f1(
            predicted,
            expected
        )

        exact_scores.append(em)
        f1_scores.append(f1)

        print()
        print("-" * 70)

        print(
            f"Question {number}/{len(dataset)}"
        )

        print(
            f"Q: {question}"
        )

        print(
            f"Expected: {expected}"
        )

        print(
            f"Predicted: {predicted}"
        )

        print(
            f"Intent: {result.get('intent')}"
        )

        print(
            f"Source: {result.get('source')}"
        )

        print(
            f"Confidence: "
            f"{result.get('confidence', 0):.3f}"
        )

        print(
            f"Exact Match: {em}"
        )

        print(
            f"Token F1: {f1:.2f}"
        )

    # --------------------------------------------------------
    # Calculate final results
    # --------------------------------------------------------

    total = len(dataset)

    correct = sum(exact_scores)

    accuracy = (
        correct / total
        if total > 0
        else 0
    )

    average_f1 = (
        sum(f1_scores) / total
        if total > 0
        else 0
    )

    # --------------------------------------------------------
    # Final report
    # --------------------------------------------------------

    print()
    print()
    print("=" * 70)
    print("                     FINAL RESULTS")
    print("=" * 70)

    print()
    print(
        f"Total Questions       : {total}"
    )

    print(
        f"Correct Answers       : {correct}"
    )

    print(
        f"Exact Match Accuracy  : {accuracy:.2%}"
    )

    print(
        f"Average Token F1      : {average_f1:.2%}"
    )

    print()
    print("=" * 70)


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()