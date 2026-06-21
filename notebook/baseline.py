"""
Milestone 4 Baseline — TakeMeter
Zero-shot Groq classification on the held-out test set.

Usage:
    GROQ_API_KEY=<your-key> python3 notebook/baseline.py

Results are saved to outputs/baseline_results.json and printed to stdout.
"""

import csv
import json
import os
import random
import sys
import time
from collections import Counter

from groq import Groq
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import StratifiedShuffleSplit

# ── Config ────────────────────────────────────────────────────────────────────

DATASET_PATH = "data/labeled_dataset.csv"
OUTPUT_PATH  = "outputs/baseline_results.json"

LABEL_MAP = {
    "hot_take":      0,
    "analysis":      1,
    "hype_reaction": 2,
}

GROQ_MODEL = "llama-3.1-70b-versatile"   # free-tier model on Groq

# 70 / 15 / 15 split — must match what Section 2 of the Colab notebook uses
TRAIN_RATIO = 0.70
VAL_RATIO   = 0.15   # remainder (0.15) becomes test
RANDOM_SEED = 42

# ── Load dataset ──────────────────────────────────────────────────────────────

def load_dataset(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    texts  = [r["text"]  for r in rows]
    labels = [r["label"] for r in rows]
    ids    = [r["id"]    for r in rows]
    return texts, labels, ids


# ── Split — stratified, same split as Colab Section 2 ────────────────────────

def split_dataset(texts, labels, ids):
    # First cut off train (70%)
    splitter = StratifiedShuffleSplit(
        n_splits=1, test_size=1 - TRAIN_RATIO, random_state=RANDOM_SEED
    )
    train_idx, remaining_idx = next(splitter.split(texts, labels))

    remaining_texts  = [texts[i]  for i in remaining_idx]
    remaining_labels = [labels[i] for i in remaining_idx]
    remaining_ids    = [ids[i]    for i in remaining_idx]

    # Split remaining 30% evenly into val (15%) and test (15%)
    splitter2 = StratifiedShuffleSplit(
        n_splits=1, test_size=0.5, random_state=RANDOM_SEED
    )
    val_idx, test_idx = next(splitter2.split(remaining_texts, remaining_labels))

    split = {
        "train": {
            "texts":  [texts[i]  for i in train_idx],
            "labels": [labels[i] for i in train_idx],
            "ids":    [ids[i]    for i in train_idx],
        },
        "val": {
            "texts":  [remaining_texts[i]  for i in val_idx],
            "labels": [remaining_labels[i] for i in val_idx],
            "ids":    [remaining_ids[i]    for i in val_idx],
        },
        "test": {
            "texts":  [remaining_texts[i]  for i in test_idx],
            "labels": [remaining_labels[i] for i in test_idx],
            "ids":    [remaining_ids[i]    for i in test_idx],
        },
    }

    for name, d in split.items():
        dist = Counter(d["labels"])
        print(f"  {name:5s}: {len(d['texts'])} examples | {dict(dist)}")

    return split


# ── Prompt ────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """\
You are a text classifier for the r/nba Reddit community. \
Classify each post into exactly one of three labels based on its primary purpose.

LABELS:
- hot_take: An opinionated, often provocative claim about a player, team, or basketball concept, \
stated as settled fact with little to no supporting evidence, reasoning, or context. \
The goal is assertion, not argument.

- analysis: A post that uses statistics, historical context, game film observations, or structured \
logical reasoning to build or defend a claim about basketball. The goal is argument, not just assertion.

- hype_reaction: An immediate emotional response to a recent game event, highlight, trade, or news item, \
focused on expressing excitement, disappointment, or shock. The goal is to emote, not argue.

RULES:
1. A claim that references data without providing it stays hot_take.
2. If a post is primarily emotional but contains an incidental claim, label it hype_reaction.
3. Label by the predominant content, not the framing.

Respond with ONLY the label name — one of: hot_take, analysis, hype_reaction
No explanation, no punctuation, no extra text."""


def classify_post(client, text):
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": f"Post: {text}"},
        ],
        temperature=0,
        max_tokens=10,
    )
    raw = response.choices[0].message.content.strip().lower()
    # Normalize to valid label
    for label in LABEL_MAP:
        if label in raw:
            return label, raw
    return None, raw   # unparseable


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    api_key = os.environ.get("GROQ_API_KEY", "")
    if not api_key:
        print("ERROR: Set GROQ_API_KEY environment variable before running.")
        sys.exit(1)

    client = Groq(api_key=api_key)

    print("Loading dataset...")
    texts, labels, ids = load_dataset(DATASET_PATH)
    print(f"  {len(texts)} examples loaded. Label distribution: {Counter(labels)}")

    print("\nSplitting dataset (70 / 15 / 15)...")
    split = split_dataset(texts, labels, ids)

    test_texts  = split["test"]["texts"]
    test_labels = split["test"]["labels"]
    test_ids    = split["test"]["ids"]

    print(f"\nRunning zero-shot baseline on {len(test_texts)} test examples...")
    print(f"  Model: {GROQ_MODEL}\n")

    predicted   = []
    unparseable = []

    for i, (example_id, text, true_label) in enumerate(
        zip(test_ids, test_texts, test_labels), start=1
    ):
        pred, raw = classify_post(client, text)
        if pred is None:
            unparseable.append({"id": example_id, "raw_response": raw})
            pred = "hot_take"   # fallback — conservative default per annotation rules

        predicted.append(pred)

        if i % 5 == 0 or i == len(test_texts):
            correct_so_far = sum(p == t for p, t in zip(predicted, test_labels[:i]))
            print(f"  [{i:3d}/{len(test_texts)}] running accuracy: {correct_so_far/i:.2%}")

        # Groq free tier: respect rate limits
        time.sleep(0.3)

    # ── Metrics ───────────────────────────────────────────────────────────────

    label_names = ["hot_take", "analysis", "hype_reaction"]

    accuracy = sum(p == t for p, t in zip(predicted, test_labels)) / len(test_labels)
    report   = classification_report(
        test_labels, predicted, labels=label_names, output_dict=True
    )
    cm       = confusion_matrix(test_labels, predicted, labels=label_names).tolist()

    print("\n" + "=" * 60)
    print("BASELINE RESULTS")
    print("=" * 60)
    print(f"Overall accuracy : {accuracy:.4f}  ({accuracy:.2%})")
    print(f"Macro F1         : {report['macro avg']['f1-score']:.4f}")
    print()
    print(classification_report(test_labels, predicted, labels=label_names))

    print("Confusion matrix (rows=true, cols=predicted):")
    print(f"  {'':>14s}  {'hot_take':>10s}  {'analysis':>10s}  {'hype_reaction':>13s}")
    for row_label, row in zip(label_names, cm):
        print(f"  {row_label:>14s}  {row[0]:>10d}  {row[1]:>10d}  {row[2]:>13d}")

    if unparseable:
        pct = len(unparseable) / len(test_texts) * 100
        print(f"\nWARNING: {len(unparseable)} unparseable responses ({pct:.1f}%)")
        for u in unparseable:
            print(f"  id={u['id']}  raw='{u['raw_response']}'")

    # ── Save results ──────────────────────────────────────────────────────────

    results = {
        "milestone":       "4_baseline",
        "model":           GROQ_MODEL,
        "prompt_type":     "zero_shot",
        "test_size":       len(test_texts),
        "accuracy":        round(accuracy, 4),
        "macro_f1":        round(report["macro avg"]["f1-score"], 4),
        "per_class": {
            label: {
                "precision": round(report[label]["precision"], 4),
                "recall":    round(report[label]["recall"],    4),
                "f1":        round(report[label]["f1-score"],  4),
                "support":   report[label]["support"],
            }
            for label in label_names
        },
        "confusion_matrix": {
            "labels": label_names,
            "matrix": cm,
        },
        "unparseable_count": len(unparseable),
        "unparseable":       unparseable,
        "split_seed":        RANDOM_SEED,
        "predictions": [
            {"id": eid, "true": t, "predicted": p}
            for eid, t, p in zip(test_ids, test_labels, predicted)
        ],
    }

    os.makedirs("outputs", exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nResults saved to {OUTPUT_PATH}")

    # ── Reflection prompts ────────────────────────────────────────────────────

    print("\n" + "=" * 60)
    print("REFLECTION — where did the baseline struggle?")
    print("=" * 60)
    confused_pairs = {}
    for true, pred in zip(test_labels, predicted):
        if true != pred:
            key = f"{true} → {pred}"
            confused_pairs[key] = confused_pairs.get(key, 0) + 1

    if confused_pairs:
        for pair, count in sorted(confused_pairs.items(), key=lambda x: -x[1]):
            print(f"  {count:2d}x  {pair}")
    else:
        print("  No errors!")


if __name__ == "__main__":
    main()
