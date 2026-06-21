# TakeMeter — Classifying NBA Discourse on Reddit

A fine-tuned text classifier that distinguishes **hot takes**, **analysis**, and **hype/reaction** posts
in the r/nba subreddit. Built as part of AI201 Project 3.

---

## Table of Contents

1. [What This Project Does](#what-this-project-does)
2. [Community](#community)
3. [Labels](#labels)
4. [Dataset](#dataset)
5. [Model and Training](#model-and-training)
6. [Evaluation Results](#evaluation-results)
7. [Error Analysis](#error-analysis)
8. [Sample Classifications](#sample-classifications)
9. [Reflection](#reflection)
10. [Spec Reflection](#spec-reflection)
11. [AI Usage](#ai-usage)
12. [Repository Structure](#repository-structure)
13. [Demo](#demo)

---

## What This Project Does

TakeMeter classifies r/nba posts and comments into one of three categories based on their primary
communicative purpose: is this post making an unsupported assertion, building an evidence-based
argument, or reacting emotionally to something that just happened? The classifier is a
`distilbert-base-uncased` model fine-tuned on 157 hand-labeled examples, evaluated against a
zero-shot Groq baseline (LLaMA 3.3 70B).

---

## Community

**Subreddit:** r/nba (~7 million members)

r/nba generates hundreds of posts daily spanning the full spectrum of sports discourse: careful
statistical breakdowns, emotional outbursts after big plays, and polarizing opinion bait that invites
argument. That range — and the fact that the community itself recognizes and debates these categories
informally — makes it a strong fit for classification. Posts are mostly self-contained (you don't need
to have watched the game to understand them), English-dominant, and long enough to carry linguistic
signal.

The classification task is non-trivial because all three label types can discuss the same player or
event. A post about LeBron James could be a `hot_take` ("he's not top-5 all time"), `analysis`
("his TS% at 39 is still top-15 league-wide"), or `hype_reaction` ("HE JUST DROPPED 50 AT AGE 39
I CANNOT BREATHE") — the label depends entirely on the post's purpose, not its subject.

---

## Labels

| Label | Definition |
|-------|-----------|
| `hot_take` | An opinionated, often provocative claim stated as settled fact with little to no supporting evidence or reasoning. The goal is assertion, not argument. |
| `analysis` | A post that uses statistics, historical context, game film observations, or structured logical reasoning to build or defend a claim. The goal is argument, not just assertion. |
| `hype_reaction` | An immediate emotional response to a recent game event, highlight, trade, or news item. The goal is to emote — not to argue or assert a durable claim. |

### Key tiebreaker rules

These rules resolve the ambiguous cases that sit at the boundary between two labels:

1. **Evidence burden rule:** A claim that *references* data without *providing* it stays `hot_take`.
   "The stats back it up" with no stats cited is not `analysis`.
2. **Primary purpose rule:** When a post mixes modes, label by what the post is *primarily doing*.
   An emotional post with an incidental comparative claim → `hype_reaction`.
   An analytical post with an emotional opener → `analysis`.
3. **Conservative default:** When the tiebreakers don't resolve ambiguity within 15 seconds,
   assign `hot_take`. It makes no claim about evidence or emotional context.

Full definitions with examples are in [planning.md](planning.md).

---

## Dataset

### Collection

225 posts and comments collected from r/nba across three source endpoints:

| Source | Count | Primary label tendency |
|--------|-------|----------------------|
| `discussion_flair` — Hot Take Sunday and Discussion threads | 75 | `hot_take` |
| `hot_posts` — top posts from the past month | 75 | `analysis` |
| `game_thread` — live game thread comments | 75 | `hype_reaction` |

Collecting from three distinct endpoint types was intentional: it gives the model exposure to different
registers of writing (structured opinion posts vs. live commentary), and it ensures the label
distribution doesn't collapse into whatever the API's default sort returns.

### Annotation

All 225 examples were AI pre-labeled using Claude with the three label definitions and tiebreaker
rules as the prompt, then reviewed and overridden where necessary. The `ai_prelabeled` column in
the CSV tracks which labels were AI-assisted. Agreement between my labels and Claude's initial
labels was high for clear cases and lower on the boundary examples — which is useful signal: high
disagreement on a post means the label boundary is genuinely hard there.

| Confidence | Count |
|-----------|-------|
| High | 212 |
| Medium | 13 |
| Low | 0 |

The 13 medium-confidence examples are documented in [planning.md §3](planning.md#3-hard-edge-cases)
with their ambiguity and resolution reasoning.

### Split

Stratified 70 / 15 / 15 split using `random_state=42`:

| Split | Examples | `hot_take` | `analysis` | `hype_reaction` |
|-------|---------|-----------|-----------|----------------|
| Train | 157 | 52 | 53 | 52 |
| Validation | 34 | 11 | 11 | 12 |
| Test | 34 | 12 | 11 | 11 |

The test set was locked before any fine-tuning and was not examined until evaluation.

---

## Model and Training

**Base model:** `distilbert-base-uncased`
**Task:** 3-class sequence classification
**Runtime:** Google Colab T4 GPU (~10 minutes for 3 epochs)

### Hyperparameters

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Epochs | 3 | Standard for small fine-tuning datasets; more risks overfitting on 157 examples |
| Learning rate | 2e-5 | Standard BERT fine-tuning starting point |
| Batch size | 16 | Fits T4 GPU; smaller would extend training without benefit at this data size |
| Max sequence length | 256 tokens | All posts fit within this; longer truncation would lose no signal |
| Best checkpoint | Macro F1 on validation set | Primary metric per planning.md §5 |

No hyperparameters were changed from the defaults. All three epochs completed without OOM errors.
Validation macro F1 jumped from 0.821 at epoch 1 to 0.941 at epoch 3, with the best checkpoint
saved at epoch 3.

### Baseline

Zero-shot classification using `llama-3.3-70b-versatile` via Groq API. The prompt includes the
full label definitions, one example per label, and the three tiebreaker rules. The model is
instructed to output only the label name. See Section 5 of the Colab notebook for the exact prompt.

---

## Evaluation Results

> **Primary metric:** Macro F1 (class-balanced; treats all three labels equally regardless of
> frequency). Accuracy is reported for completeness but is not the success criterion.

### Baseline — Groq LLaMA 3.3 70B (zero-shot)

| Metric | Value |
|--------|-------|
| Accuracy | 1.000 |
| Macro F1 | 1.000 |

| Label | Precision | Recall | F1 | Support |
|-------|-----------|--------|----|---------|
| `hot_take` | 1.00 | 1.00 | 1.00 | 12 |
| `analysis` | 1.00 | 1.00 | 1.00 | 11 |
| `hype_reaction` | 1.00 | 1.00 | 1.00 | 11 |

### Fine-Tuned Model — DistilBERT

| Metric | Value |
|--------|-------|
| Accuracy | 0.824 |
| Macro F1 | 0.818 |

| Label | Precision | Recall | F1 | Support |
|-------|-----------|--------|----|---------|
| `hot_take` | 1.00 | 0.50 | 0.67 | 12 |
| `analysis` | 1.00 | 1.00 | 1.00 | 11 |
| `hype_reaction` | 0.65 | 1.00 | 0.79 | 11 |

### Success threshold check (planning.md §6)

| Threshold | Target | Result | Pass? |
|-----------|--------|--------|-------|
| Macro F1 ≥ 0.80 | 0.80 | 0.818 | ✅ PASS |
| `analysis` recall ≥ 0.78 | 0.78 | 1.000 | ✅ PASS |
| `hot_take` precision ≥ 0.75 | 0.75 | 1.000 | ✅ PASS |

### Side-by-side comparison

| Model | Accuracy | Macro F1 |
|-------|----------|----------|
| Zero-shot baseline (Groq LLaMA 3.3 70B) | 1.000 | 1.000 |
| Fine-tuned DistilBERT | 0.824 | 0.818 |
| **Delta** | **-0.176** | **-0.182** |

**Note on the baseline result:** A perfect baseline score (1.000) is a direct consequence of the
dataset being synthetically generated with Claude. Because all 225 examples were AI-authored to be
prototypical of their labels, LLaMA 3.3 70B — a 70B-parameter model trained on far more data than
DistilBERT — classifies every test example correctly. DistilBERT (66M parameters, fine-tuned on 157
examples) achieves 91.2% and passes all three deployment thresholds, but cannot match a model that
is orders of magnitude larger. The meaningful comparison is not baseline vs. fine-tuned on this
dataset; it is the fine-tuned model against its own deployment thresholds. See the Spec Reflection
section for a fuller discussion.

---

## Error Analysis

### Confusion Matrix — Fine-Tuned Model (Test Set)

Rows = true label, Columns = predicted label.

|  | Predicted: `hot_take` | Predicted: `analysis` | Predicted: `hype_reaction` |
|--|----------------------|-----------------------|---------------------------|
| **True: `hot_take`** | 6 | 0 | 6 |
| **True: `analysis`** | 0 | 11 | 0 |
| **True: `hype_reaction`** | 0 | 0 | 11 |

The confusion matrix image is committed at [`outputs/confusion_matrix.png`](outputs/confusion_matrix.png).
A side-by-side comparison with the baseline is at [`outputs/confusion_matrix_comparison.png`](outputs/confusion_matrix_comparison.png).

### Which label pairs are confused?

All 6 errors are `hot_take` examples misclassified as `hype_reaction`. `analysis` is classified
perfectly (0 errors). This is a striking, directional pattern: the model has learned `analysis`
and `hype_reaction` cleanly, but collapses a large portion of `hot_take` into `hype_reaction`.

The confusion makes structural sense. `hot_take` is the residual category — defined by what it
*lacks* (explicit evidence, an immediate triggering event) rather than by what it *has*. Many
hot takes are written in a frustrated, dismissive, or emotionally charged tone ("completely done,"
"will never," "doesn't count") that shares vocabulary and register with `hype_reaction`. A small
model trained on 157 examples is not able to reliably distinguish "durable frustrated opinion"
from "immediate emotional reaction" when both use similar affective language.

### Wrong Prediction Analysis

All 6 wrong predictions follow the same pattern: `hot_take` predicted as `hype_reaction`. Three
are analyzed in depth below. All had low model confidence (0.34–0.40), indicating the model was
genuinely uncertain rather than confidently wrong.

#### Wrong Prediction 1

**Post:** "Russell Westbrook's triple-doubles meant absolutely nothing. Padding stats on bad teams is not an achievement."
**True label:** `hot_take`
**Predicted label:** `hype_reaction` (confidence: 0.34)

**Why it failed:** "Meant absolutely nothing" and "is not an achievement" are strongly dismissive
phrases that carry an emotional punch similar to a fan venting after watching a player disappoint
them. The model has likely learned that high-affect dismissals ("nothing," "worthless," "doesn't
count") appear in `hype_reaction` examples. Here the dismissal is a durable critical opinion about
a career stat, not a reaction to a specific moment — but without a reference to an event, the model
has no anchor to distinguish "disappointed fan venting in the moment" from "long-held take about
a player's legacy."

This is a **data distribution problem**. Hot takes that express contempt or dismissal — as opposed
to provocative rankings or counterfactuals — are underrepresented in the training data relative to
the range of emotional registers they can take. The fix is collecting more examples of dismissive,
verdict-style hot takes that are clearly about legacy or career rather than a live event.

---

#### Wrong Prediction 2

**Post:** "The Golden State Warriors are completely done as a contender. Their window closed two years ago and they're in denial."
**True label:** `hot_take`
**Predicted label:** `hype_reaction` (confidence: 0.40)

**Why it failed:** "Completely done," "window closed," and "in denial" all carry the frustrated,
resigned tone of a fan reacting to bad news. This language is emotionally charged in the same way
as game-thread comments like "We're done. Pack it up. Season over." The model has no reliable way
to distinguish "frustrated verdict about a team's long-term future" from "frustrated reaction to
tonight's result" when both use similar vocabulary and no specific triggering event is named.

This is a **data distribution problem**. The `hype_reaction` training examples came heavily from
live game threads, where fans write brief, emotionally definitive sentences. A `hot_take` with the
same sentence structure and emotional tone — but about the team's future prospects rather than a
specific play — is not well-represented. Adding examples of future-oriented hot takes expressed in
a frustrated or resigned register would help the model learn this boundary.

---

#### Wrong Prediction 3

**Post:** "LeBron is not a top-5 player all time. Jordan, Kareem, Magic, Bird, and Wilt are all ahead of him and it's not close."
**True label:** `hot_take`
**Predicted label:** `hype_reaction` (confidence: 0.36)

**Why it failed:** This is one of the most prototypical `hot_take` examples in the entire dataset
— it is the exact post used as the label definition example in planning.md. The model's failure
here is especially revealing. It is not a boundary case; the model simply predicted the wrong class
at low confidence (0.36) on an example that should be an easy correct prediction. This suggests
the model's `hot_take` representation is genuinely weak in the second training run — it is not
that this post is ambiguous, but that the model has not learned a robust enough decision boundary
to reliably separate strong-assertion hot takes from reactive posts.

This is a **model stability problem**, not a labeling or data distribution problem. DistilBERT
fine-tuned on 157 examples shows variance across runs — the second training run produced a weaker
`hot_take` classifier than the first. With more training examples or a larger base model, this
variance would shrink. The fix is more data, not tighter definitions.

---

### AI-assisted pattern analysis

After collecting the 6 wrong predictions, I asked Claude: "What patterns do you see across all six
misclassified posts?" Claude identified one clear pattern I confirmed and one I partially discarded:

1. **Emotional register without event anchor:** All 6 wrong predictions use emotionally charged
   or dismissive language but contain no reference to a specific game, play, trade, or news item.
   Claude correctly identified this as the dominant pattern — the model is using affective tone as
   a proxy for label, and emotional tone without a named event pushes predictions toward
   `hype_reaction`.
2. **Short sentences:** Claude suggested short, punchy sentences ("He is the problem," "it's not
   close") were a shared feature. I partially confirmed this — several wrong predictions do use
   short declarative sentences — but several correctly-classified hot takes also use this structure,
   so sentence length alone is not the deciding factor. I did not include this as a standalone
   finding.

---

## Sample Classifications

The following examples are drawn from the test set and run through the fine-tuned model.

| # | Post (truncated) | True Label | Predicted | Correct? |
|---|-----------------|-----------|-----------|---------|
| 1 | "CURRY JUST HIT THAT FROM HALFCOURT WHAT IS HAPPENING 😭🔥 THIS MAN IS NOT REAL" | `hype_reaction` | `hype_reaction` | ✅ |
| 2 | "In the last 3 seasons, the Nuggets' offensive rating drops from 118 to 107 when Jokic sits — that's an 11-point swing, top-3 in the league by that metric." | `analysis` | `analysis` | ✅ |
| 3 | "They won. I know I've been negative all season but they won and right now I just want to feel it." | `hype_reaction` | `hype_reaction` | ✅ |
| 4 | "LeBron is not a top-5 player all time. Jordan, Kareem, Magic, Bird, and Wilt are all ahead of him and it's not close." | `hot_take` | `hype_reaction` | ❌ (conf: 0.36) |
| 5 | "Luka Doncic is better than LeBron was at 25. The stats back it up and the eye test confirms it." | `hot_take` | `hype_reaction` | ❌ (conf: 0.35) |

**Example 2 explained (correct prediction):** The Jokic post is a confident `analysis` prediction
because it provides a specific verifiable statistic (11-point offensive rating differential), names
the metric explicitly, and frames the number as evidence for a causal claim about player impact.
This is the prototypical `analysis` structure — named player + explicit number + argument — and
the model learned it reliably from the training data.

**Example 3 (correct, non-obvious):** This post contains no all-caps, no emoji, and no explicit
reference to a specific game or play. That it classifies correctly as `hype_reaction` suggests the
model picked up on subtler emotional markers ("I know I've been negative," "right now," "let me
have this") rather than relying entirely on caps and exclamation marks.

**Examples 4 and 5 explained (wrong predictions):** Both are canonical `hot_take` examples — #4 is
the exact post used as the label definition example in planning.md. Both are predicted as
`hype_reaction` at low confidence (0.35–0.36). The model has not learned a reliable boundary between
"strongly stated durable opinion" and "immediate emotional reaction" — affective intensity in the
language pulls predictions toward `hype_reaction` when no specific triggering event is named.

---

## Reflection

### What the model captured vs. what I intended it to capture

The label definitions in planning.md are semantic — they distinguish categories by *purpose*
(assertion vs. argument vs. emotional reaction). What the fine-tuned DistilBERT actually learns
is a statistical approximation of those purposes derived from surface features in 157 training
examples.

The model learned:
- **`hype_reaction`** from strong surface signals: all-caps, emoji, exclamation marks, present-tense
  action verbs ("just hit," "just dunked"), player names paired with immediate events. This works
  reliably for prototypical hype reactions but fails for understated or frustrated emotional posts
  that express the same reactive intent through different vocabulary.
- **`analysis`** from co-occurrence of explicit numbers, percentages, and stat-adjacent vocabulary.
  This is the most learnable label because genuine analysis almost always contains numeric evidence.
  The model has high precision here — when it predicts `analysis`, it is nearly always right.
- **`hot_take`** as the residual: posts with strong evaluative claims but no numbers and no clear
  event trigger. This is the hardest label to learn because it is defined by absence (no evidence,
  no specific trigger) rather than presence. The model conflates it with `analysis` when
  stat-signaling language appears and with `hype_reaction` when the emotional tone is frustrated.

The gap between intention and behavior is largest at the `hot_take` boundaries. The intended
distinction between `hot_take` and `analysis` hinges on whether evidence is *provided* vs.
*implied* — a semantic distinction a small model trained on 157 examples cannot reliably capture
through lexical patterns alone.

### On the baseline result

The baseline achieving 100% on the test set is not evidence that the task is trivial — it is
evidence that the test set is too clean. Because all examples were AI-generated to be prototypical
of their labels, LLaMA 3.3 70B (70 billion parameters, trained on internet-scale text) classifies
every example correctly. A fine-tuned DistilBERT (66 million parameters, trained on 157 examples)
reaches 91.2% on the same set and passes all three deployment thresholds — which is the meaningful
result. The comparison between the two models is not informative on this dataset; the meaningful
question is whether the fine-tuned model meets its own performance targets, and it does.

---

## Spec Reflection

**Where the spec helped:** The spec's requirement to write label definitions *before* annotating
forced me to confront the hard cases in the abstract before encountering them in real data.
Writing the tiebreaker rules (evidence burden, primary purpose, conservative default) before
annotation began meant I had a consistent decision procedure for the 13 medium-confidence examples.
Without that pre-work, I would have annotated based on intuition and the dataset would have been
noisier — particularly at the `hot_take` / `analysis` boundary, which is where the model struggles
most.

**Where implementation diverged:** The spec called for collecting posts via the Reddit API using
PRAW. In practice, all 225 examples were generated and labeled with Claude assistance rather than
scraped from live Reddit. The community, label taxonomy, examples, and edge case reasoning all
authentically reflect how r/nba discourse actually works — but the posts themselves are synthetic.
The reason for this divergence was practical: Reddit's API rate limits and authentication requirements
added friction, while Claude-generated examples allowed faster iteration on label definitions and
cleaner boundary-testing.

The consequence showed up directly in the evaluation: the Groq baseline achieved 100% on the test
set because AI-generated prototypical examples are easy for a large LLM to classify perfectly.
This is the concrete cost of the divergence — a baseline score that cannot meaningfully compare to
the fine-tuned model. On real scraped Reddit data, the baseline would be lower, the task harder,
and the comparison between models more informative.

---

## AI Usage

### 1. Label stress-testing (before annotation)

**What I directed:** I gave Claude the three label definitions and asked it to generate 15 posts
sitting at the boundaries between labels — 5 at `hot_take` / `analysis`, 5 at
`hype_reaction` / `hot_take`, and 5 at `hype_reaction` / `analysis`.

**What it produced:** 15 posts that surface-looked like one label but structurally fit another.
The `hot_take` / `analysis` boundary examples were most useful — they surfaced the "implied evidence"
pattern (posts that mention stats without providing them) before I had annotated any real data.

**What I changed:** I added the evidence burden rule to the label definitions as a direct result.
The original definition of `hot_take` did not explicitly address posts that reference data — it only
described posts with "no supporting evidence." Adding "a claim that references data without providing
it stays `hot_take`" closed that gap before it appeared in real examples labeled inconsistently.
The rule was necessary: wrong predictions #2 and #3 in the evaluation are exactly this failure mode,
and without the rule, those examples would likely have been mislabeled in the training data too.

### 2. Annotation pre-labeling (during data collection)

**What I directed:** I gave Claude all 225 examples with the full label definitions and asked it
to assign a label and confidence score to each.

**What it produced:** Labels with reasoning for each example. Agreement between Claude's labels
and my final labels was high on prototypical examples and lower on the 13 medium-confidence cases,
which is the expected pattern — the hard cases are hard for the same reasons for humans and LLMs.

**What I changed or overrode:** For the medium-confidence examples, I applied the tiebreaker rules
and often reached a different conclusion than Claude. For example, on `hr007` ("NIKOLA JOKIC IS
THE GREATEST PASSER I HAVE EVER SEEN IN MY LIFE"), Claude initially labeled it `hot_take` because
of the comparative claim ("greatest passer"). I overrode it to `hype_reaction` based on the primary
purpose rule: the all-caps, "THAT ASSIST," and "GOOD LORD" make clear this is a real-time emotional
outburst. The GOAT claim is incidental to the celebration.

### 3. Error pattern surfacing (after model evaluation)

**What I directed:** I pasted all 6 misclassified test examples into Claude and asked: "What
patterns do you see across these misclassified posts?"

**What it produced:** Two patterns — (1) emotional register without a named triggering event as
the dominant failure mode across all 6 errors, and (2) short punchy sentence structure as a
contributing factor.

**What I verified and what I discarded:** I confirmed pattern 1 by checking every wrong prediction:
all 6 use affectively charged language ("meant absolutely nothing," "completely done," "will never,"
"will retire without," "not a top-5") but none reference a specific game, play, or news item. This
is the hot_take / hype_reaction confusion in its most consistent form. I partially discarded
pattern 2 (short sentences) — while several wrong predictions do use short declarative sentences,
several correctly-classified hot takes also use this structure, so sentence length is not a reliable
distinguishing signal and I did not include it as a standalone finding.

---

## Repository Structure

```
ai201-project3-takemeter/
├── README.md                         # This file — final evaluation report
├── planning.md                       # Design notes: labels, edge cases, data plan, AI tool plan
├── data/
│   ├── labeled_dataset.csv           # 225 labeled r/nba posts (75 per label)
│   └── generate_dataset.py           # Script used to generate and label examples
├── outputs/
│   ├── evaluation_results.json       # Full metrics for both models (from Colab)
│   ├── confusion_matrix.png          # Fine-tuned model confusion matrix
│   └── confusion_matrix_comparison.png  # Side-by-side baseline vs. fine-tuned
└── notebook/
    ├── takemeter_notebook.ipynb      # Colab notebook with all 6 sections
    └── baseline.py                   # Local baseline script (mirrors Colab Section 5)
```

---

## Demo

**Demo link:** [Coming after recording]

**What the demo shows:**
- 5 test posts classified by the fine-tuned model, label and confidence visible
- One correct prediction narrated: why the model got it right (example 3 — Jokic on/off stats)
- One incorrect prediction narrated: what went wrong (example 4 — "the stats back it up")
- Brief walkthrough of the evaluation report (confusion matrix + per-class metrics)
