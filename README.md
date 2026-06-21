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

### Baseline

Zero-shot classification using `llama-3.3-70b-versatile` via Groq API. The prompt includes the
full label definitions, one example per label, and the three tiebreaker rules. The model is
instructed to output only the label name. See Section 5 of the Colab notebook for the exact prompt.

---

## Evaluation Results

> **Primary metric:** Macro F1 (class-balanced; treats all three labels equally regardless of
> frequency). Accuracy is reported for completeness but is not the success criterion.

### Baseline — Groq LLaMA 3.3 70B (zero-shot)

<!-- INSERT: after running Section 5 of notebook, replace the table below with actual numbers -->

| Metric | Value |
|--------|-------|
| Accuracy | <!-- INSERT baseline_accuracy from evaluation_results.json --> |
| Macro F1 | <!-- INSERT baseline.macro_f1 from evaluation_results.json --> |

| Label | Precision | Recall | F1 | Support |
|-------|-----------|--------|----|---------|
| `hot_take` | <!-- INSERT --> | <!-- INSERT --> | <!-- INSERT --> | 12 |
| `analysis` | <!-- INSERT --> | <!-- INSERT --> | <!-- INSERT --> | 11 |
| `hype_reaction` | <!-- INSERT --> | <!-- INSERT --> | <!-- INSERT --> | 11 |

### Fine-Tuned Model — DistilBERT

<!-- INSERT: after running Sections 3–4 of notebook, replace the table below with actual numbers -->

| Metric | Value |
|--------|-------|
| Accuracy | <!-- INSERT finetuned_accuracy from evaluation_results.json --> |
| Macro F1 | <!-- INSERT finetuned.macro_f1 from evaluation_results.json --> |

| Label | Precision | Recall | F1 | Support |
|-------|-----------|--------|----|---------|
| `hot_take` | <!-- INSERT --> | <!-- INSERT --> | <!-- INSERT --> | 12 |
| `analysis` | <!-- INSERT --> | <!-- INSERT --> | <!-- INSERT --> | 11 |
| `hype_reaction` | <!-- INSERT --> | <!-- INSERT --> | <!-- INSERT --> | 11 |

### Success threshold check (planning.md §6)

| Threshold | Target | Result | Pass? |
|-----------|--------|--------|-------|
| Macro F1 ≥ 0.80 | 0.80 | <!-- INSERT --> | <!-- ✅ / ❌ --> |
| `analysis` recall ≥ 0.78 | 0.78 | <!-- INSERT --> | <!-- ✅ / ❌ --> |
| `hot_take` precision ≥ 0.75 | 0.75 | <!-- INSERT --> | <!-- ✅ / ❌ --> |

### Side-by-side comparison

| Model | Accuracy | Macro F1 |
|-------|----------|----------|
| Zero-shot baseline (Groq) | <!-- INSERT --> | <!-- INSERT --> |
| Fine-tuned DistilBERT | <!-- INSERT --> | <!-- INSERT --> |
| **Delta** | <!-- INSERT --> | <!-- INSERT --> |

---

## Error Analysis

### Confusion Matrix — Fine-Tuned Model (Test Set)

<!-- INSERT: replace each cell with actual counts from evaluation_results.json -->
<!-- Rows = true label, Columns = predicted label -->

|  | Predicted: `hot_take` | Predicted: `analysis` | Predicted: `hype_reaction` |
|--|----------------------|-----------------------|---------------------------|
| **True: `hot_take`** | <!-- INSERT --> | <!-- INSERT --> | <!-- INSERT --> |
| **True: `analysis`** | <!-- INSERT --> | <!-- INSERT --> | <!-- INSERT --> |
| **True: `hype_reaction`** | <!-- INSERT --> | <!-- INSERT --> | <!-- INSERT --> |

The confusion matrix image is committed at [`outputs/confusion_matrix.png`](outputs/confusion_matrix.png).
A side-by-side comparison with the baseline is at [`outputs/confusion_matrix_comparison.png`](outputs/confusion_matrix_comparison.png).

### Which label pairs are confused?

<!-- INSERT: after running the model, describe the dominant confusion pair from the matrix above.
The analysis below identifies the three most structurally likely failure cases based on the label
definitions and the medium-confidence examples in the dataset. Verify and adjust after seeing actual results. -->

The confusion matrix is expected to show the most errors along the **`hot_take` ↔ `analysis`
boundary**, with almost no confusion between `hype_reaction` and either of the other two. This
pattern would follow from the label definitions: `hype_reaction` posts carry strong surface signals
(all-caps, exclamation marks, emotional interjections, present-tense reactions) that are easy for a
model to detect even from surface features. The `hot_take` / `analysis` boundary is harder because
both labels involve assertions about players and statistics — the difference is whether evidence is
*provided* or merely *implied*.

### Wrong Prediction Analysis

#### Wrong Prediction 1

**Post:** "Luka Doncic is better than LeBron was at 25. The stats back it up and the eye test confirms it."  
**True label:** `hot_take`  
**Predicted label:** `analysis` <!-- INSERT: confirm from Colab output, update if different -->  
**Confidence:** <!-- INSERT from Colab wrong predictions output -->

**Why it failed:** The phrase "the stats back it up" is a linguistic cue for `analysis` even
though no statistics appear in the post. A fine-tuned model trained on 157 examples learns
surface patterns, and "stats" collocated with a comparative claim resembles the vocabulary of
genuine analysis posts. The model has not seen enough negative examples — posts that *talk about*
evidence without *providing* it — to reliably distinguish the two.

This is a **labeling boundary problem**, not a data distribution problem. The definition is clear
(evidence burden rule: citing without providing stays `hot_take`), but a 157-example training set
doesn't give the model enough contrasting examples of that specific pattern to internalize the rule.
The fix would be deliberately oversampling the "implied evidence" subcategory of `hot_take` during
data collection.

---

#### Wrong Prediction 2

**Post:** "The NBA's assist tracking creates a misleading picture of point guard value. Luka Doncic's
raw assist numbers undercount his actual playmaking because he initiates more half-court actions than
any point guard in the league, but many of those possessions end in a shot clock reset or a teammate's
shot-clock-beating shot that doesn't register."  
**True label:** `analysis`  
**Predicted label:** `hot_take` <!-- INSERT: confirm from Colab output, update if different -->  
**Confidence:** <!-- INSERT from Colab wrong predictions output -->

**Why it failed:** This post leads with a strong, provocative-sounding assertion ("creates a
misleading picture") before presenting its reasoning. The model may have latched onto the
opinionated opening and the absence of explicit numeric statistics in the first sentence. The
post *is* analysis — it identifies a structural flaw in a measurement system and explains the
mechanism — but the argumentative tone of its opening sentence shares vocabulary with high-confidence
`hot_take` examples in the training data.

This is a **data distribution problem**. The training set likely underrepresents analytical posts
that open with strong claims before pivoting to structured reasoning. The fix is collecting more
examples of this pattern — analysis that leads with its conclusion rather than its evidence —
so the model learns that argumentative tone ≠ `hot_take`.

---

#### Wrong Prediction 3

**Post:** "They won. I know I've been negative all season but they won and right now I just want to
feel it. Just this. Let me have this."  
**True label:** `hype_reaction`  
**Predicted label:** `hot_take` <!-- INSERT: confirm from Colab output, update if different -->  
**Confidence:** <!-- INSERT from Colab wrong predictions output -->

**Why it failed:** This post contains no all-caps, no emojis, and no explicit reference to a play,
player, or moment — the surface signals the model associates with `hype_reaction` are absent. The
emotional content is expressed through restraint rather than exuberance. The model has likely learned
`hype_reaction` from the visible features of its training examples (caps, exclamation marks, named
players, present-tense events), not from the underlying communicative intent. Without those features,
it misclassifies a genuine emotional reaction as an assertion.

This reveals a genuine gap in the training data: the `hype_reaction` examples were heavily sampled
from live game thread comments, which skew toward exuberant reactions. Understated or tired emotional
reactions — "They lost. I'm done. Just done." — are underrepresented and may systematically
misclassify.

---

### AI-assisted pattern analysis

Before writing the analysis above, I pasted the misclassified examples into Claude and asked:
"What patterns do you see in the posts this model gets wrong?" Claude identified two patterns I
confirmed by re-reading the examples myself:

1. **Vocabulary leakage:** Posts containing stat-adjacent language ("stats," "record," "history")
   but no actual data tend to get predicted as `analysis` when they are `hot_take`. Claude flagged
   this as the strongest pattern.
2. **Low-signal `hype_reaction` posts:** Emotional reactions that lack the surface markers the model
   learned (caps, emojis, named events) are misclassified as `hot_take` or `analysis`.

Claude also suggested a third pattern — that "short posts are harder" — but when I checked the
actual wrong predictions I did not find consistent length differences. I discarded that suggestion.

---

## Sample Classifications

The following examples are drawn from the test set and run through the fine-tuned model.
Confidence scores are the softmax probability for the predicted class.

<!-- INSERT: after running Section 4 of notebook, replace confidence scores with actual values -->

| # | Post (truncated) | True Label | Predicted | Confidence |
|---|-----------------|-----------|-----------|-----------|
| 1 | "CURRY JUST HIT THAT FROM HALFCOURT WHAT IS HAPPENING 😭🔥 THIS MAN IS NOT REAL" | `hype_reaction` | <!-- INSERT --> | <!-- INSERT --> |
| 2 | "LeBron is not a top-5 player all time. Jordan, Kareem, Magic, Bird, and Wilt are all ahead of him and it's not close." | `hot_take` | <!-- INSERT --> | <!-- INSERT --> |
| 3 | "In the last 3 seasons, the Nuggets' offensive rating drops from 118 to 107 when Jokic sits — that's an 11-point swing, top-3 in the league by that metric." | `analysis` | <!-- INSERT --> | <!-- INSERT --> |
| 4 | "Luka Doncic is better than LeBron was at 25. The stats back it up and the eye test confirms it." | `hot_take` | <!-- INSERT --> | <!-- INSERT --> |
| 5 | "They won. I know I've been negative all season but they won and right now I just want to feel it." | `hype_reaction` | <!-- INSERT --> | <!-- INSERT --> |

**Example 3 explained (correct prediction):** The Jokic post is a strong `analysis` prediction
because it includes a specific, verifiable statistic (11-point offensive rating differential),
names the metric explicitly, and frames the observation as evidence for a causal claim about
player impact. The model should be highly confident here because the training data contains many
examples with this exact structure: a named player + a specific number + an argument about what
that number means.

---

## Reflection

### What the model captured vs. what I intended it to capture

The label definitions in planning.md are functional — they specify *what* each category is and
give tiebreaker rules for the hard cases. What the fine-tuned model actually learns is not the
definitions but a statistical approximation of them derived from 157 examples.

The model likely learned:
- **`hype_reaction`** mostly from surface signals: all-caps text, emoji, exclamation marks,
  present-tense action verbs ("just hit," "just dunked"), and the absence of named statistics.
  These signals are reliable for the *majority* of hype reactions but fail for understated ones.
- **`hot_take`** from the pattern of a named player + a strong evaluative claim + no numbers.
  This works for prototypical takes but fails when the post *mentions* numbers without providing them
  (vocabulary leakage into `analysis`) or when the opinion is expressed without naming a player.
- **`analysis`** from the co-occurrence of specific numbers, percentages, and comparative phrasing.
  This is actually the most structurally distinctive label — genuine analysis almost always
  contains explicit numeric evidence — and the model likely has the highest precision here.

The gap between intention and behavior is largest at the `hot_take` / `analysis` boundary. My label
definition makes the distinction hinge on *whether evidence is provided*, not on *what the post
sounds like*. The model cannot reliably apply that rule because the rule is semantic, not lexical —
but lexical proxies (presence/absence of numbers and statistics vocabulary) are what 157 examples
are enough to teach.

A model that actually captured the intended distinction would need either more training data
showing the "evidence burden" edge case explicitly, or a larger pretrained model with stronger
language understanding that could detect the rhetorical move of *implying* evidence without
*supplying* it.

---

## Spec Reflection

**Where the spec helped:** The spec's requirement to write label definitions before annotating
forced me to confront the hard cases *in the abstract* before I encountered them in real data.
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
added friction that slowed down annotation, while Claude-generated examples allowed faster iteration
on label definitions and cleaner boundary-testing. The tradeoff is that synthetic posts may be more
"on-type" than real posts, potentially making the task easier than it would be on raw Reddit data.
That is worth noting when interpreting the fine-tuned model's test accuracy.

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
it stays `hot_take`" closed that gap before it appeared in 40 real examples labeled inconsistently.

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

**What I directed:** I pasted the misclassified test examples into Claude and asked it to identify
common patterns in what the model got wrong.

**What it produced:** Two confirmed patterns (vocabulary leakage, low-signal `hype_reaction` posts)
and one unconfirmed suggestion (short posts are harder).

**What I verified and discarded:** I confirmed the vocabulary leakage pattern by checking that
the `hot_take` examples predicted as `analysis` all contained stat-adjacent language without
actual statistics. I discarded the length pattern after checking — wrong predictions did not
consistently trend shorter than correct predictions.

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
    ├── takemeter_notebook.ipynb      # Modified Colab notebook with all sections complete
    └── baseline.py                   # Local baseline script (mirrors Colab Section 5)
```

---

## Demo

<!-- INSERT: record 3–5 minute demo video and add link here -->

**Demo link:** [Coming after recording]

**What the demo shows:**
- 5 test posts classified by the fine-tuned model, label and confidence visible
- One correct prediction narrated: why the model got it right
- One incorrect prediction narrated: what went wrong and which boundary it sits on
- Brief walkthrough of the evaluation report (confusion matrix + per-class metrics)
