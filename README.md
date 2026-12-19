# Cross-Dialectal Detection and Geographic Variation of Focalising *ser* in Spanish

Labels, predictions, results and code of the paper. The files contain no tweet text, no user information and no pointer to the original tweets. Model weights are not included.

## Reproduce the results

Python 3.11 or later with NumPy and pandas. No GPU is needed.

```sh
python analysis/score.py              # sections 4 and 5, Tables 1 and 2
python analysis/correct.py            # corrected country rates, appendix A.3 and A.4
python analysis/constructions.py CNH  # rates of the three constructions, section 6
python analysis/contrasts.py CNH      # Table 3
python analysis/constructions.py CNP  # the same with the second classifier
python analysis/contrasts.py CNP
```

Each script rewrites its tables in `results/`.

## Names

| Files | Paper | Meaning |
| --- | --- | --- |
| SF, SH, EC, COP | FS, PC, EC, COP | focalising *ser*, pseudo-cleft, emphatic conditional, other uses of *ser* |
| C | C | detector trained on 7,108 Colombian tweets |
| CN | C+N | C and 4,517 non-Colombian tweets labelled as something other than FS |
| CNP | C+N+P | C+N and 874 non-Colombian FS found by the LLMs |
| CNHUM final, CNH | C+N+H | C+N and the 540 human labels of the second audit, used for the maps |
| CNPHUM final | C+N+P with human labels | the same labels added to C+N+P |
| CNHUM cv, CNLLM cv, CNPHUM cv, CNPLLM cv | + new tweets | human or LLM labels of the same new tweets, scored out of fold |
| hard, easy, repeated | rows of Table 1 | controls on the kind and number of negatives |
| C again, BETO, LOCO | section 4 | C trained again, C+N+P with BETO, C+N+P without the test country |

A number after the name is the random seed.

## Data

| File | Content |
| --- | --- |
| `guideline_es.txt` | the guideline in Spanish, exactly as the three LLMs received it |
| `labels.csv` | 17,268 sampled tweets with country, stratum, selection probability `pi`, the labels of Gemma 4 31B, Mistral Medium 3.5 and Qwen3.8 27B, and their majority. `used` marks the 15,108 tweets of section 3. The 8,679 test tweets are `test` (7,630, Table 1) and `test_other` (1,049, read only for the first audit). `in_rates` marks the tweets that enter the country rates |
| `first_audit.csv` | 200 tweets labelled by linguists. `scored` marks the 115 test tweets |
| `second_audit.csv` | 600 tweets labelled blind by a linguist, with type of copular sentence, confidence, possible clause-final *ser*, sampling group (predictions of C and of an earlier version of C+N+P), probability of the second draw `pi2` and fold |
| `predictions.csv`, `predictions_out_of_fold.csv` | predictions of every classifier on the non-Colombian test tweets and the audits |
| `detector_probabilities.csv` | class probabilities of C |
| `colombian_test_scores.csv` | scores on the Colombian test set, whose labels belong to the Colombian study |
| `population.csv`, `countries.csv`, `cities.csv` | tweets per country and stratum, country names, and coordinates of the cities |

`NO_SER`, `TYPO`, `OTHER_LANGUAGE` and `NONE` (no majority) are not classes of the paper. Tweets with these labels are not used for training or testing.

## Results

| File | Content |
| --- | --- |
| `runs.csv`, `means.csv`, `differences.csv` | precision, recall and F1 of FS per run, means and paired differences with 95% intervals |
| `classes.csv`, `accuracy_differences.csv` | four-class accuracy, scores per class and juxtaposed clauses labelled FS |
| `voters.csv` | the three LLMs and their majority against the human labels |
| `cells.csv`, `corrected.csv`, `separation.csv` | shares used in the correction, corrected rates of 20 countries and the alternative assumptions |
| `structure.csv` | form of *ser*, type of focus and tense of the preceding verb |
| `CNH/`, `CNP/` | rates by country, region and city with each classifier. `cells0.csv` and `cells1.csv` count speakers by number of tweets, without and with replies |
| `figures/` | figures of the paper and an atlas of all regions with each classifier |
| `gpu_hours.csv` | computing time |

## Pipeline

`pipeline/` records how the corpus was extracted and sampled, how the tweets were labelled, and how the classifiers were trained and applied. These steps need the two collections of tweets, which are available from their authors (Jimenez et al., 2018; Rodriguez-Diaz et al., 2018), and a GPU. Only `pipeline/figures/figures.py` runs on the released files. It needs geopandas and the country (1:50m) and first-level (1:10m) boundaries of Natural Earth, in the folder given by the variable `NE_DIR`.
