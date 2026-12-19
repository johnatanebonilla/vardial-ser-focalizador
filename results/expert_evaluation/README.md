# Expert evaluation and geographic comparisons

Run `python score.py`, `python constructions.py` and `python contrasts.py` in order with Python 3.11, NumPy and pandas. These commands regenerate scores and comparisons from saved predictions and counts.

| Model | Training data |
| --- | --- |
| COL (C) | 7,108 Colombian examples |
| NEG (C+N) | C plus 5,054 international negatives |
| AUTO (C+N+P) | C+N plus 607 international positives |
| V4, SYNTAX, CONTROL | AUTO with revised labels, then repeated juxtaposed or random copular examples |
| LLM, HUMAN | AUTO with new examples labelled automatically or by the expert |
| NEGLLM, NEGHUMAN | Same examples and folds added to NEG |
| FINAL, NEGFINAL | AUTO or NEG with all 540 expert labels |

Of 600 expert reviews, 572 enter binary scoring and 540 enter four-class scoring. New examples are scored out of fold. Final fits are evaluated on 115 earlier audit cases. Scores are unweighted unless specified. `w2` weights the second draw back to 7,944 eligible cases.

`cells0.csv` excludes replies and `cells1.csv` includes them. Relative rates exclude Cuba. The main map uses AUTO and the check uses NEGFINAL. The 600 reviews do not enter the audit correction.

Training requires restricted inputs. For plotting outside the repository, set `RELEASE_ROOT` to its root and `NE_DIR` to the Natural Earth shapefiles.
