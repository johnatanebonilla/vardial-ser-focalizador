# Cross-Dialectal Detection and Geographic Variation of Focalising *ser* in Spanish

Reproduce the scores and geographic comparisons with Python 3.11, NumPy and pandas.

```sh
cd results/expert_evaluation
python score.py
python constructions.py
python contrasts.py
```

[Model names and evaluation samples](results/expert_evaluation/README.md) ? [Baseline comparisons](results/control/) ? [Country rates](results/tables/) ? [Audit correction](results/correction/) ? [Figures](results/figures/)

The [labels and guidelines](data/) and [pipeline](scripts/) accompany the analysis. Training requires restricted corpora from Jim?nez et al. (2018) and Rodr?guez-D?az et al. (2018). Tweet text, user IDs and model weights are excluded.
