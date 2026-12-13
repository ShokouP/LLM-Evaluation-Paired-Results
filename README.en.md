# What Can Aggregate LLM Scores Tell Us About Paired Tests?

**Shokou** · Research note · 13 December 2026 · v1.0.0

[Four-page PDF](paper/paired-evaluation.pdf) · [中文全文](README.md) · [Source and downloads](https://github.com/ShokouP/LLM-Evaluation-Paired-Results/releases/tag/v1.0.0) · [BibTeX](citation.bib)

Two methods answer the same 198 questions. The first gets eight more correct. If one method wins ten questions and the other wins two, a two-sided exact McNemar test gives *p* = 0.03857. Change the split to eleven and three and the same eight-question lead gives *p* = 0.05737. Both splits are compatible with the repair and regression counts reported for DISC and Self-Refine in [Yin et al., Table 13](https://arxiv.org/html/2606.21724v1#A10).

![All 24 feasible disagreement counts. The p-value crosses 0.05 between 12 and 14 disagreements.](paper/discordance.png)

## Can I compare LLM benchmark scores without per-item predictions?

For two binary outcomes on the same items, look for the number of disagreements. With a shared initial answer, separate repair and regression totals can bound that missing count. [Inspect the feasible tables](results/possible_pairs.csv) or [check the derivation](https://shokoup.github.io/LLM-Papers-Math-and-Evaluation/mcnemar-aggregate-scores.html). For repeated prompts or clustered tasks, check the independence assumption before choosing the test.

## What the published columns determine

| Published inputs | What can be inferred |
|---|---|
| [Common initial responses, repairs and regressions](results/shared_initial.csv) | Among six pairs, two are below 0.05 for every feasible pairing. One is always at least 0.05. Three depend on the unknown overlap. |
| [Rounded text-to-SQL accuracies](https://arxiv.org/pdf/2608.25761v1#page=6) | With paired win counts hidden, 9 of 16 decisions remain open. Restoring those columns places all 16 exact values inside the [predicted ranges](results/hidden_columns_check.csv). |
| [MI-MMSearch leave-one-image-out accuracies](https://arxiv.org/pdf/2612.17347v1#page=9) | The accuracy columns alone leave the fraction of full-input successes that fail under every single omission between 0 and 100% in the three-image case. Individual paired tests in the source concern a different event. |

These are reconstructions from the named columns. [Synthetic assignments](results/synthetic_witnesses.csv) demonstrate attainability. They do not record actual model predictions. The test assumes independent fair win directions under the conditional null. Each comparison is assessed individually.

## Check another pair of results

Use Python 3.9 or later. All numerical checks use the standard library. Each group specifies the number of items, then the number answered correctly by A and by B. Use disjoint groups on a shared set of items.

```bash
python -B compare.py --group 49 18 13 --group 149 139 136
python -B paired_audit.py
python -B -m unittest -v
```

The second group contains the 149 initially correct answers. Subtract the two regression counts to obtain 139 and 136 final successes. The command returns a feasible disagreement range from 8 to 54 in steps of two. For a strict threshold of 0.05 the last rejecting count is 12 and the first non-rejecting count is 14.

[Exact fractions](results/possible_pairs.csv) cover all 181 feasible pairwise counts across the six comparisons. For a publication with only rounded scores, enumerate all integer totals compatible with the displayed precision before applying the bounds.

## Rebuild and cite

Compile `paper/main.tex` from the `paper` directory with pdfLaTeX twice. The vector figure is included. To regenerate it after rerunning the numerical checks, run `python paper/figure.py` from the repository root with ReportLab installed. The PNG is a preview for GitHub.

Shokou (2026). *What Can Aggregate LLM Scores Tell Us About Paired Tests?* [Research note v1.0.0](https://github.com/ShokouP/LLM-Evaluation-Paired-Results/releases/tag/v1.0.0). [Citation metadata](CITATION.cff).

[Companion collection of 81 LLM reading notes](https://github.com/ShokouP/LLM-Papers-Math-and-Evaluation/tree/main/editions/2026-12-13)
