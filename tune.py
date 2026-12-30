"""Tuning experiments: change one setting at a time and score retrieval.

python tune.py     (builds temporary indexes; your main index is not touched)

hit: the expected keyword appears in the retrieved passages.
MRR: mean of 1/rank of the first passage that contains it (higher is better).
"""
import csv
import shutil
import tempfile
from pathlib import Path

import config
import ingest
import rag


def score(rows, top_k):
    hits = reciprocal = in_scope = rejected = off_topic = 0
    for row in rows:
        passages = rag.retrieve(row["question"], top_k)
        keyword = row["expected_keyword"].strip().lower()
        if keyword:
            in_scope += 1
            rank = next((i for i, p in enumerate(passages, 1) if keyword in p["text"].lower()), 0)
            hits += bool(rank)
            reciprocal += 1 / rank if rank else 0
        else:
            off_topic += 1
            rejected += not passages
    return f"hit {hits}/{in_scope}  MRR {reciprocal / in_scope:.3f}  rejected {rejected}/{off_topic}"


def main():
    with open(config.ROOT / "questions.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    defaults = (config.CHUNK_WORDS, config.CHUNK_OVERLAP, config.MAX_DISTANCE)
    main_db = config.DB_DIR
    temp = Path(tempfile.mkdtemp())

    print("== chunk size / overlap (top_k=5)")
    for words, overlap in [(80, 15), (120, 20), (160, 30), (220, 40)]:
        config.CHUNK_WORDS, config.CHUNK_OVERLAP = words, overlap
        config.DB_DIR = temp / f"c{words}"
        ingest.main()
        print(f"RESULT chunk={words} overlap={overlap}: {score(rows, 5)}")

    config.CHUNK_WORDS, config.CHUNK_OVERLAP = defaults[:2]
    config.DB_DIR = main_db

    print("== top_k")
    for top_k in (3, 5, 8):
        print(f"RESULT top_k={top_k}: {score(rows, top_k)}")

    print("== max distance (top_k=5)")
    for distance in (0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85):
        config.MAX_DISTANCE = distance
        print(f"RESULT max_distance={distance}: {score(rows, 5)}")
    config.MAX_DISTANCE = defaults[2]
    shutil.rmtree(temp, ignore_errors=True)


if __name__ == "__main__":
    main()
