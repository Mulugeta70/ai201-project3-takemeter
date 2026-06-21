# AI201 Project 3 — TakeMeter

A text classification project that distinguishes between **Hot Takes**, **Analysis**, and **Hype/Reaction** posts in the r/nba subreddit using fine-tuned language models.

## Repository Structure

```
ai201-project3-takemeter/
├── README.md                   # This file
├── planning.md                 # Community choice, label definitions, data plan
├── data/
│   └── labeled_dataset.csv     # 200+ manually labeled r/nba posts/comments
├── outputs/                    # Downloaded from Colab after training
│   ├── evaluation_results.json
│   └── confusion_matrix.png
└── notebook/
    └── takemeter_colab_link.txt  # Link to the Colab notebook
```

## Project Overview

**Community:** r/nba (Reddit NBA basketball discussion)

**Task:** Classify posts into one of three labels:
- `hot_take` — Opinionated, provocative claims stated as fact with little supporting reasoning
- `analysis` — Posts using stats, history, or structured logic to build an argument
- `hype_reaction` — Immediate emotional responses to games, plays, or news

**Why this matters:** NBA discourse spans the full spectrum from genuine insight to clickbait takes. Distinguishing them is a real problem community members face daily when deciding what threads are worth engaging with.

## Milestones

| Milestone | Description | Status |
|-----------|-------------|--------|
| 1 | Community & label definition | ✅ Complete |
| 2 | Data collection & annotation | ⬜ Pending |
| 3 | Model training (Colab) | ⬜ Pending |
| 4 | Evaluation & error analysis | ⬜ Pending |

## Setup

All model training and evaluation runs in the provided [Google Colab notebook](https://colab.research.google.com/drive/1ytW74rP_lnZvfwBhZ4PoH18oew7VbV1u). This repository holds everything outside the notebook.

## Author

GitHub: [mulugeta70](https://github.com/mulugeta70)
