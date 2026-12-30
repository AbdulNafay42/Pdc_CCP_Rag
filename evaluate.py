"""Measure retrieval quality and compare answers with and without RAG.

python evaluate.py              retrieval scores only (no API key needed)
python evaluate.py --answers    also write both kinds of answer to results.csv
"""
import csv
import sys

import config
import rag


def main():
    with open(config.ROOT / "questions.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    hits = in_scope = rejected = off_topic = 0
    results = []
    for row in rows:
        passages = rag.retrieve(row["question"])
        keyword = row["expected_keyword"].strip().lower()
        if keyword:
            in_scope += 1
            hits += any(keyword in p["text"].lower() for p in passages)
        else:
            # Off-topic: the assistant should refuse.
            off_topic += 1
            rejected += not passages

        if "--answers" in sys.argv:
            reply, _ = rag.answer(row["question"])
            results.append({
                "question": row["question"],
                "with_rag": reply,
                "without_rag": rag.answer_without_rag(row["question"]),
            })

    print(f"chunk={config.CHUNK_WORDS} overlap={config.CHUNK_OVERLAP} "
          f"top_k={config.TOP_K} max_distance={config.MAX_DISTANCE}")
    if in_scope:
        print(f"Retrieval hit rate: {hits}/{in_scope}")
    if off_topic:
        print(f"Off-topic rejected by retrieval: {rejected}/{off_topic}")

    if results:
        with open(config.ROOT / "results.csv", "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)
        print("Wrote results.csv. Mark each answer correct or wrong by hand.")


if __name__ == "__main__":
    main()
