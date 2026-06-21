# Project Planning — TakeMeter

---

## 1. Community

**Chosen community:** r/nba (Reddit NBA basketball community, ~7M members)

r/nba is one of the most active sports communities on Reddit, generating hundreds of posts and thousands of comments daily during the NBA season across topics ranging from game recaps and trade rumors to historical comparisons and statistical breakdowns. The discourse is naturally varied in quality and intent: the same player can be the subject of a raw emotional celebration after a highlight play, a baseless "he's overrated" provocation, and a rigorous plus-minus breakdown — all within the same 24-hour window. This range makes label boundaries non-trivial and learnable from text signals alone.

The community is a strong fit for classification for three reasons. First, it has an established internal culture around quality — regulars explicitly call out "low-effort takes" and upvote posts that "show their work," meaning the signal I'm trying to classify is socially recognized, not invented. Second, the text is mostly self-contained (a post is interpretable without watching the game), which removes the need for external context during annotation. Third, posts span multiple registers — short reactive comments, long analytical threads, and opinion bait — giving the model enough variety to generalize.

---

## 2. Labels

I use **3 labels** designed to cover the dominant discourse modes in r/nba while remaining mutually exclusive the vast majority of the time.

---

### `hot_take`

**Definition:** An opinionated, often provocative claim about a player, team, or basketball concept, stated as settled fact with little to no supporting evidence, reasoning, or context — the goal is assertion, not argument.

**Example A:**
> "LeBron is not a top-5 player all time. Stop the revisionism. Jordan, Kareem, Magic, Bird, and Wilt are all ahead of him."

This is `hot_take` because it asserts a controversial ranking with no supporting argument — it names a list and dares you to disagree, but does not explain why any of the listed players exceeds LeBron by any measure.

**Example B:**
> "The Warriors dynasty is overrated. They only won because Durant joined and made it too easy. None of those rings count the same."

This is `hot_take` because "counts the same" is an undefended value judgment and "overrated" is never anchored to a reference point. No comparisons, no evidence, no mechanism — just assertion.

---

### `analysis`

**Definition:** A post that uses statistics, historical context, game film observations, or structured logical reasoning to build or defend a claim about basketball — the goal is argument, not just assertion.

**Example A:**
> "People overlook how much Nikola Jokic elevates his teammates. In the last 3 seasons, the Nuggets' offensive rating drops from 118 to 107 when he sits — that's an 11-point swing, which is top-3 in the league by that metric. His passing creates open looks that wouldn't exist otherwise."

This is `analysis` because it uses specific, verifiable stats (on/off offensive rating differential) to support a causal claim about player impact.

**Example B:**
> "The reason the Celtics can switch everything on defense is their positional versatility — they have four players 6'6"+ who can guard 1 through 4. Compare that to teams that have to hide a small guard on every possession. This is the structural reason they've had elite D three seasons running."

This is `analysis` because it identifies a structural cause (size/versatility), explains the mechanism (full switching without sacrificing coverage), and connects it to an observable outcome (sustained elite defense).

---

### `hype_reaction`

**Definition:** An immediate emotional response to a recent game event, highlight, trade, or news item, focused on expressing excitement, disappointment, or shock — the goal is to emote, not to argue or assert a durable claim.

**Example A:**
> "CURRY JUST HIT THAT FROM HALFCOURT WHAT IS HAPPENING 😭🔥 THIS MAN IS NOT REAL"

This is `hype_reaction` because it is a pure emotional response to a specific play with no claim, no argument, and no statement intended to be true beyond the moment.

**Example B:**
> "We just traded our only center for a second-round pick. I'm done. This front office deserves to lose. Goodbye."

This is `hype_reaction` because even though it contains a negative judgment, it expresses frustration-in-the-moment rather than analyzing the trade's merits. No roster construction logic, no comp trades, no reasoning about long-term value.

---

## 3. Hard Edge Cases

### Pre-annotation edge cases (defined before labeling)

**Edge Case 1: Assertion that sounds like `analysis` but cites no evidence**

> "Draymond Green is the most important player on the Warriors, more than Steph. Their record without him proves it."

Resolution rule: **a claim that references data without providing it stays `hot_take`.** The burden is on the post to supply the evidence.

**Edge Case 2: Reactive post that makes a comparative claim**

> "Jokic just got his 20th triple-double this season. He really is the greatest passing big ever."

Resolution rule: **ask what the post is primarily doing.** If the comparative claim is the point, label `hot_take`. If celebrating a moment and the claim is incidental, label `hype_reaction`.

**Edge Case 3: Analysis that begins emotionally**

> "I'm so tired of people sleeping on this — Bam's drop coverage numbers are elite, his ISO defense allows under 0.7 PPP, and he can switch onto guards."

Resolution rule: **label by the predominant content, not the framing.** Stats in the body → `analysis`, regardless of emotional opener.

---

### Annotation-time edge cases (from `data/labeled_dataset.csv`)

During annotation of the 225-example dataset, the following examples in the CSV caused genuine pause. Each is documented with the dataset ID, the ambiguity, and the final decision.

**Dataset example `ht032`** — `annotator_confidence: medium`
> "The Toronto Raptors championship in 2019 only counts because Kevin Durant got hurt. It was not a real championship."

**Ambiguity:** Could be `hype_reaction` — it sounds like frustrated venting after watching the Finals. But the claim ("doesn't count") is durable and intended to be argued, not just felt. It makes no reference to a specific moment happening right now.

**Decision: `hot_take`** — The post is asserting a position meant to provoke disagreement, not reacting to a live event. The frustration is the tone, not the purpose.

---

**Dataset example `ht065`** — `annotator_confidence: medium`
> "Luka Doncic is better than LeBron was at 25. The stats back it up and the eye test confirms it."

**Ambiguity:** "The stats back it up" sounds like it's about to cite evidence — which would make this `analysis`. But no stats appear anywhere in the post. The phrase is rhetorical, not evidentiary.

**Decision: `hot_take`** — Applied the evidence burden rule: a factual claim that *references* data without *providing* it stays `hot_take`. If the post had included Luka's and LeBron's age-25 PER, BPM, or TS%, it would have crossed into `analysis`.

---

**Dataset example `hr007`** — `annotator_confidence: medium`
> "NIKOLA JOKIC IS THE GREATEST PASSER I HAVE EVER SEEN IN MY LIFE. THAT ASSIST. GOOD LORD."

**Ambiguity:** "Greatest passer I have ever seen" is a comparative historical claim — exactly the kind of statement labeled `hot_take` in other examples. The post could reasonably be `hot_take`.

**Decision: `hype_reaction`** — The all-caps, "THAT ASSIST," and "GOOD LORD" make clear this is a real-time emotional outburst triggered by a specific play. The GOAT claim is incidental to the celebration, not the point of the post. Applied the primary-purpose tiebreaker: emoting → `hype_reaction`.

---

**Dataset example `hr072`** — `annotator_confidence: medium`
> "He averaged 30-10-8 this month. Thirty points. Ten rebounds. Eight assists. All month. I had to say it out loud to believe it."

**Ambiguity:** This post contains real statistics (30-10-8) stated clearly, which is a signal for `analysis`. The data is the structure of the post.

**Decision: `hype_reaction`** — The stats are not being used to build an argument — they're being recited to express amazement. "I had to say it out loud to believe it" is the emotional payoff. No claim is made beyond the stat itself. This is celebrating a milestone, not analyzing what it means.

---

### Handling ambiguous cases during annotation

For every post where the label was not clear within 10 seconds:
1. Applied the tiebreaker rules above in order
2. If still uncertain after applying rules, assigned `hot_take` (conservative default — makes no claim about evidence or emotional context)
3. Flagged with `annotator_confidence = medium` and wrote the reasoning in the `notes` column of the CSV

No posts were left unlabeled. Consistent wrong labels are less damaging to training than inconsistent ones.

---

## 4. Data Collection Plan

### Source

I will use the **Reddit API via PRAW** (Python Reddit API Wrapper) to pull posts and top-level comments from r/nba. PRAW provides free access to ~1000 recent posts per endpoint call without requiring Pushshift, which has had access restrictions.

### Collection strategy

I will pull from three different r/nba endpoints to ensure label diversity:
- **Hot/Top posts** (past month): likely to yield `analysis` and `hot_take` — highly upvoted posts tend to be either high-quality breakdowns or well-phrased provocations
- **Game thread comments** (live threads during games): likely to yield `hype_reaction` — these threads are explicitly for live emotional responses
- **"Discussion" and "Hot Take Sunday" flaired posts**: directly community-labeled by post type, useful for bootstrapping `hot_take` and `analysis` examples

### Target counts

| Label | Target | Minimum acceptable |
|-------|--------|--------------------|
| `hot_take` | 75 | 60 |
| `analysis` | 75 | 60 |
| `hype_reaction` | 75 | 60 |
| **Total** | **225** | **180** |

I collect 225 to allow ~10% rejection during annotation (posts too short, too context-dependent, or non-English).

### What to do if a label is underrepresented after 200 examples

If any label is below 60 examples after an initial pass:

- **`analysis` underrepresented:** Search r/nba for posts containing "per 100 possessions", "TS%", "RAPTOR", "BPM", "win shares" — these almost always signal analytical content. Also check r/nba_analysis (a related subreddit) and pull posts with the "Analysis" flair.
- **`hot_take` underrepresented:** Pull from "Hot Take Sunday" weekly threads specifically. These are community-curated collections of intentional hot takes.
- **`hype_reaction` underrepresented:** Pull comments from the top 5 game threads of the past month — these threads are almost entirely hype/reaction by design.

I will not artificially inflate a label by relaxing its definition. If I can't reach 60 genuine examples of a label, that is itself a finding worth noting in the writeup.

### Output file

`data/labeled_dataset.csv` with columns:
- `id` — Reddit post/comment ID
- `text` — cleaned post text (truncated to 512 tokens for model compatibility)
- `label` — one of: `hot_take`, `analysis`, `hype_reaction`
- `annotator_confidence` — `high`, `medium`, or `low`
- `ai_prelabeled` — `yes` or `no` (tracks LLM-assisted labels; see AI Tool Plan)
- `source` — `hot_posts`, `game_thread`, or `discussion_flair`

---

## 5. Evaluation Metrics

I will use **macro F1** as the primary metric, supported by **per-class precision and recall** and a **confusion matrix**. Accuracy alone is insufficient for this task for two reasons.

First, if class distribution in the test set is uneven — say, `hype_reaction` accounts for 45% of examples — a model that predicts `hype_reaction` for everything achieves 45% accuracy while being completely useless. Macro F1 treats all three classes equally regardless of their frequency, so it penalizes a model that learns to predict the majority class.

Second, the cost of errors is not symmetric across classes. Misclassifying `analysis` as `hot_take` is worse than misclassifying `hot_take` as `analysis` — in a real community tool, mislabeling a good analytical post as low-quality suppresses it unfairly, damaging the tool's credibility. I'll track **per-class recall for `analysis`** separately and treat it as a secondary success criterion. A model with high overall F1 but low recall on `analysis` is not acceptable for the intended use case.

**Metrics I will report:**
| Metric | Why |
|--------|-----|
| Macro F1 | Primary metric; class-balanced, catches models that ignore minority classes |
| Per-class precision | Shows how often each predicted label is actually correct |
| Per-class recall | Shows how often each true label is correctly found — especially critical for `analysis` |
| Confusion matrix | Shows which pairs of labels the model confuses most; guides error analysis |
| Accuracy | Reported for completeness, not as a success criterion |

I will **not** use weighted F1 as the primary metric because it gives more weight to whatever class happens to be most frequent, which could hide failure on the class I care most about (`analysis`).

---

## 6. Definition of Success

### Minimum viable threshold (MVP)

A classifier that achieves **macro F1 ≥ 0.72** on the held-out test set is minimally useful. At this level, it's substantially better than a majority-class baseline (~0.33 macro F1 for a balanced 3-class problem) and could plausibly be used for low-stakes content sorting.

### Deployment-ready threshold

A classifier is ready for integration into a real community tool if it meets **all three** of the following:

1. **Macro F1 ≥ 0.80** on the test set
2. **Recall for `analysis` ≥ 0.78** — the tool should catch at least 78% of genuinely analytical posts, so they aren't suppressed unfairly
3. **Precision for `hot_take` ≥ 0.75** — when the model flags something as a hot take, it should be right at least 75% of the time, so the tool doesn't alienate users by mislabeling their analysis posts

### Why these numbers

A macro F1 of 0.80 is achievable with a fine-tuned transformer on a 200-example dataset for a 3-class task with clear label boundaries — based on comparable tasks in the NLP literature. Setting it lower (e.g., 0.70) would accept a model that fails on one label. Setting it higher (e.g., 0.90) would be unrealistic at this dataset size without a larger corpus or data augmentation.

The `analysis` recall threshold (0.78) reflects the asymmetric cost: I'd rather the tool flags a borderline hot-take as analysis than suppress a real analytical post. The `hot_take` precision threshold (0.75) reflects the other direction: public mislabeling of analysis as a hot take would erode user trust quickly.

### How I'll determine pass/fail

At evaluation time, I'll load `outputs/evaluation_results.json` and check whether all three thresholds above are met. This is a binary determination — the model either passes or it doesn't. If it fails on one criterion, I'll note which one and explain in the error analysis why that label boundary was hardest for the model.

---

## 7. AI Tool Plan

### Label stress-testing (do before annotation)

Before annotating the full 225-example dataset, I will give Claude the three label definitions and ask it to generate 10–15 posts that sit at the boundary between two labels — specifically:
- 5 posts on the `hot_take` / `analysis` boundary (claim with implied-but-uncited data)
- 5 posts on the `hype_reaction` / `hot_take` boundary (reactive post with a durable comparative claim)
- 5 posts on the `hype_reaction` / `analysis` boundary (emotional framing around genuine evidence)

For each generated post, I will apply my annotation rules. If I can't assign a label confidently within 15 seconds, the definition needs tightening. I will revise the label definitions in this document before starting any annotation.

**What I'm looking for:** Posts I can't classify reveal where my rules are underspecified. The goal is to find those gaps on synthetic examples before they appear in 40 real examples that I've already labeled inconsistently.

### Annotation assistance (during data collection)

I will use Claude to **pre-label a batch of 60 examples** (20 per expected label) before reviewing them myself. This serves two purposes: it speeds up the initial annotation pass, and it lets me measure agreement between my labels and Claude's as a proxy for label clarity.

Process:
1. Pull 60 examples from Reddit
2. Give Claude the label definitions and ask it to label each one with a confidence score
3. Record Claude's label in the `ai_prelabeled` column as `yes`
4. Review each Claude label independently — if I agree, keep it; if I disagree, override it and note the reason
5. Use my disagreement rate with Claude as a signal: if I override >25% of Claude's labels, my definitions may still be too ambiguous

All AI-prelabeled examples will be disclosed in the final writeup. The `ai_prelabeled` column in the CSV is the audit trail.

### Failure analysis (after model evaluation)

After generating predictions on the test set, I will:
1. Extract all misclassified examples (predicted label ≠ true label)
2. Give Claude the list of misclassified examples and ask: "What patterns do you see in the types of posts the model gets wrong? Are there consistent linguistic or structural features that confuse it?"
3. Verify every pattern Claude identifies by reading the examples myself — if Claude says "the model confuses short analytical posts with hot takes," I'll check that the misclassified analytical posts are indeed short
4. Report only verified patterns in the final error analysis section

**What I'm looking for:** Whether errors cluster by label pair (e.g., the model mostly confuses `hot_take` and `analysis` but rarely confuses either with `hype_reaction`), by post length, or by linguistic style (e.g., analytical posts that use emotional language in the framing). Claude may surface non-obvious clusters faster than manual inspection, but every claim needs verification before it goes in the writeup.

---

## 8. Model Training Plan

*(Executed in Colab — this section tracks the plan)*

- **Base model:** `distilbert-base-uncased` (fast, small, fine-tunable on free Colab GPU in <30 min)
- **Task:** Sequence classification, 3 classes
- **Data split:** 70% train / 15% validation / 15% test (stratified by label)
- **Training:** 3–5 epochs, early stopping on validation macro F1
- **Output files to download:** `evaluation_results.json`, `confusion_matrix.png` → `outputs/`
- **Colab notebook:** https://colab.research.google.com/drive/1ytW74rP_lnZvfwBhZ4PoH18oew7VbV1u
