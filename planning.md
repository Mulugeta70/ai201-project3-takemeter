# Project Planning — TakeMeter

## Milestone 1: Community & Label Definitions

---

### Community Choice

**r/nba** (Reddit NBA basketball community, ~7M members)

r/nba is one of the most active sports communities on Reddit, generating hundreds of posts and thousands of comments daily around games, trades, player performance, and basketball discourse generally. Discussions range wildly in quality — from stat-backed breakdowns of player efficiency to emotionally charged one-liners posted in the heat of a big game moment. These distinctions matter to community members: regulars actively distinguish "actual takes" from "low-effort hype" and "scouting/analysis" threads are treated with more seriousness than "hot take Sundays." This makes r/nba a natural environment for a quality-of-discourse classification task.

---

### Label Definitions

I define **3 labels** that cover the dominant post types and are mutually exclusive the vast majority of the time.

---

#### Label 1: `hot_take`

**Definition:** An opinionated, often provocative claim about a player, team, or basketball concept, stated as settled fact with little to no supporting evidence, reasoning, or context.

**Key signal:** Assertion without argument. The post makes a strong claim but does not provide stats, historical precedent, or logical reasoning to back it up. Often designed to provoke disagreement.

**Example A:**
> "LeBron is not a top-5 player all time. Stop the revisionism. Jordan, Kareem, Magic, Bird, and Wilt are all ahead of him."

This is a `hot_take` because it asserts a controversial ranking with no supporting argument — it just names a list and dares you to disagree.

**Example B:**
> "The Warriors dynasty is overrated. They only won because Durant joined and made it too easy. None of those rings count the same."

This is a `hot_take` because "counts the same" is an undefended value judgment, and "overrated" is stated without a reference point or evidence of what rating is being contested.

**Hardest edge case for this label:**
> "Draymond Green is the most important player on the Warriors, more than Steph. Their record without him proves it."

This *feels* like a hot take, but if someone links win/loss differentials or plus-minus stats, it crosses into `analysis`. The boundary: if no data or reasoning appears in the post, it's `hot_take`; the moment they cite evidence, it shifts.

---

#### Label 2: `analysis`

**Definition:** A post that uses statistics, historical context, game film observations, or structured logical reasoning to build or defend a claim about basketball.

**Key signal:** Evidence-first. The post does not just assert — it argues. It may still reach a debatable conclusion, but the path there involves data, specific examples, or step-by-step reasoning.

**Example A:**
> "People overlook how much Nikola Jokic elevates his teammates. In the last 3 seasons, the Nuggets' offensive rating drops from 118 to 107 when he sits — that's an 11-point swing, which is top-3 in the league by that metric. His passing creates open looks that wouldn't exist otherwise."

This is `analysis` because it uses specific, verifiable stats (offensive rating differential) to support a claim about player impact.

**Example B:**
> "The reason the Celtics can switch everything on defense is their positional versatility — they have four players 6'6"+ who can guard 1 through 4. Compare that to teams that have to hide a small guard on every possession. This is the structural reason they've had elite D three seasons running."

This is `analysis` because it identifies a structural cause (size/versatility), explains the mechanism (switching without hiding), and connects it to observable outcomes (elite defense).

**Hardest edge case for this label:**
> "KD is a better scorer than LeBron. He's more efficient from every zone on the floor."

This sits at the border of `hot_take` / `analysis`. If zone-efficiency data is cited, it's `analysis`. If "more efficient from every zone" is stated as a vibe with no source, it's `hot_take`. The rule: **a factual claim that could be verified but isn't cited stays `hot_take`** — the burden is on the post to provide the evidence, not on us to imagine it.

---

#### Label 3: `hype_reaction`

**Definition:** An immediate emotional response to a recent game event, highlight, trade, or news item, focused on expressing excitement, disappointment, or shock rather than making an argument.

**Key signal:** Time-stamped emotion. The post is about how a moment *felt*, not what it *means*. It may include caps lock, exclamation points, GIF references, or short reactive sentences. It is not arguing anything — it is emoting.

**Example A:**
> "CURRY JUST HIT THAT FROM HALFCOURT WHAT IS HAPPENING 😭🔥 THIS MAN IS NOT REAL"

This is `hype_reaction` because it is a pure emotional response to a specific play with no claim, no argument, and no analysis.

**Example B:**
> "We just traded our only center for a second-round pick. I'm done. This front office deserves to lose. Goodbye."

This is `hype_reaction` because even though it contains a negative judgment ("deserves to lose"), it is expressing frustration in the moment rather than analyzing the trade's merits. No roster construction logic, no comp trades, no reasoning.

**Hardest edge case for this label:**
> "Jokic just got his 20th triple-double this season. He really is the greatest passing big ever."

This sits between `hype_reaction` and `hot_take`. It's reactive (triggered by a stat just posted) but also makes a cross-player claim ("greatest passing big ever"). The rule: **if the post's primary purpose is celebrating/reacting to a specific moment and the claim is incidental, label `hype_reaction`; if the comparative claim is the point of the post, label `hot_take`.**

---

### Mutual Exclusivity Check

| Scenario | Label assigned | Why |
|----------|---------------|-----|
| Post makes bold claim, no evidence | `hot_take` | Assertion-only |
| Post cites stats to support claim | `analysis` | Evidence-driven |
| Post reacts emotionally to live event | `hype_reaction` | Emotion-primary |
| Post reacts AND makes evidenced claim | `analysis` | Evidence overrides reaction framing |
| Post makes claim AND implies stats without citing | `hot_take` | Benefit of doubt goes to weaker label |

The three labels cover ~95% of r/nba content cleanly. Edge cases almost always resolve by asking: **Is there evidence? → analysis. Is there a claim without evidence? → hot_take. Is there primarily emotion about a moment? → hype_reaction.**

---

### Why These Distinctions Matter

r/nba users regularly complain about "low-effort hot takes flooding the front page" and actively upvote posts that show their work with stats. A classifier that identifies `analysis` posts could be used to surface substantive content, while flagging `hot_take` and `hype_reaction` posts could help moderators or recommendation systems de-prioritize low-signal content. The community's culture already makes this distinction informally — this project makes it formal and learnable.

---

## Milestone 2: Data Collection Plan

*(To be completed in Milestone 2)*

- **Target:** 200+ posts/comments from r/nba
- **Sources:** Reddit API (PRAW) or Pushshift archive
- **Time range:** Posts from the 2024-25 NBA season (Oct 2024 – Jun 2025)
- **Balance goal:** Roughly equal distribution across the 3 labels (~67 per label)
- **Annotation process:** Each post labeled by one annotator; 20% double-annotated to compute inter-annotator agreement (Cohen's kappa target: > 0.7)
- **Output:** `data/labeled_dataset.csv` with columns: `id`, `text`, `label`, `annotator_confidence`

---

## Milestone 3: Model Training Plan

*(To be completed in Milestone 3 — runs in Colab)*

- **Base model:** `distilbert-base-uncased` (or similar small transformer)
- **Task:** Sequence classification (3-class)
- **Split:** 70% train / 15% val / 15% test
- **Colab notebook:** https://colab.research.google.com/drive/1ytW74rP_lnZvfwBhZ4PoH18oew7VbV1u

---

## Milestone 4: Evaluation Plan

*(To be completed in Milestone 4)*

- Metrics: Accuracy, per-class F1, macro F1
- Outputs: `outputs/evaluation_results.json`, `outputs/confusion_matrix.png`
- Error analysis: 10 misclassified examples with explanation of why the model failed
