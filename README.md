# Focalising *ser* in 21 Spanish-speaking countries (code, labels and results)

Companion repository of the VarDial submission. Links that would identify the authors are anonymized
(`ANONYMOUS`); they will be restored in the camera-ready version.

## Contents

| Folder | What it holds |
|---|---|
| `scripts/` | The full pipeline, in execution order (`00`–`08`), plus `config.py` (paths, labels, forms of *ser*), `geo.py`, `preprocess.py` (verbatim copy of the RoBERTuito tweet preprocessing) and `textos.py` |
| `scripts/slurm/` | One Slurm batch file per stage and `env.sh`; edit the paths and partitions for your cluster |
| `scripts/control/` | Controls of the ablation and leave-one-country-out with three seeds: the training variants (`06g_control.py`), their Slurm file (`06g.sbatch`) and the evaluation (`09_evaluar_control.py`) |
| `data/gold_hisp_labels.csv` | Labels of the 16,070 annotated tweets from 20 countries: pointer to the source row (`fila`) in the tweet corpus, country, city, year (`anio`), sampling stratum, inclusion probability (`pi`), label (COP, EC, SF, SH), focus type and split. No tweet text or user ids |
| `data/human_audit_labels.csv` | The 200-tweet human audit outside Colombia: pointer (`fila`), country, stratum, audit group, the three LLM labels, the consensus label and the final human label (column `human`, see "Human labels" below). No tweet text |
| `data/annotation_guidelines/` | Annotation guide, protocols and the literal prompts given to the LLM annotators and reviewers |
| `data/annotation_guidelines/v3/` | Guideline v3 (guide, v3 protocol with the dependency test G5, output format) and the frozen v3 system prompt (`sistema_v3_congelado.txt`). For the guideline control, the same guideline without the test (`protocolo_control.md`, `salida_control.md`, the system prompt `sistema_control.txt`) and the differences between the two prompts (`diferencias.txt`) |
| `data/annotation_guidelines/coding/` | Tasks and full system prompts of the two three-model codings (error typology, SF in Spain) |
| `data/preregistration/` | Pre-registration of the v3 re-annotation (`prerregistro.md`), its hash, and the id lists of the 100 tuning and 100 sealed audit tweets with their hashes. Analysis plan of the guideline control (`plan_control_guia.md`) and its hashes (`hashes_plan_control_guia.txt`) |
| `data/v3_labels/` | Labels of the v3 runs and of the guideline control, one file per part, round and annotator (`ajuste_R0_*`, `ajuste_R1_*`, `sellado_FINAL_*`, and `ajuste_CTRL_*` and `sellado_CTRL_*` for the control), with `id`, `etiqueta` and `bloque` only |
| `data/coding/` | Tweet ids of the two codings (150 non-SF tweets of stratum E0 and the 61 SF of Spain) |
| `data/geo/` | City → first-level unit table and city coordinates used for the capture-circle maps |
| `results/tables/` | SF, SH and EC rates per country, first-level unit and city (with and without replies), evidence thresholds, border transects, overdispersion, cross-city duplicates, per-country F1 (`f1_sf_pais_semillas.csv` with the three-seed means behind Figure 2, `f1_sf_pais_v2_loco_hisp.csv` with seed 42), GPU hours |
| `results/eval/` | Classifier evaluation, ablation, leave-one-country-out, extraction filter validation, gold report, inter-annotator agreement and human audit |
| `results/v3_prereg/` | Pre-registered evaluation of each v3 round against the human labels (κ, paired bootstrap, SF precision and recall, confusion matrices), and the result of the guideline control (`resultados_control_guia.md`, `control_guia.csv`) |
| `results/coding/` | Labels of the three models and their majority for both codings (`etiquetas_*.csv`, ids and labels only), summary with agreement (`resumen.md`) and the table by error type with the share of errors that the full model corrects (`tabla3.md`). Hand coding of the same two samples by one of the authors (`etiquetas_manual_*.csv`, ids and codes, and for Spain the city and region of capture), its summary (`resumen_manual.md`), the error table of the paper (`tipologia_manual_tabla.csv`), the agreement with the three models (`acuerdo_manual.csv`) and the other figures that the paper quotes from it (`claves_manual.csv`) |
| `results/correction/` | Audit-corrected rates per country (two-phase estimator), models against the human labels, weighted CIs, DUDOSO sensitivity and audit κ, gaps between levels, the country table with intervals, the partial pooling of the confirmation rates, the design-weighted precision of the Colombian model against the human labels (`precision_*`) and the SF vote patterns of the three families (`votos*`), with the log of each step. `celda_discutida*` holds the sensitivity analysis of the contested cell, and `revision.md` with `revision_claves.csv` the checks added in the revision of 8 Dec 2026 |
| `results/control/` | Analysis plan of the controls and the hash of the text written before training (`plan_analisis.md`, `hashes_plan.txt`), the results (`resultados_control.md`) and their tables: weighted scores, paired differences, scores against the human labels, values per seed and leave-one-country-out per country and seed. Aggregates only |
| `results/figures/` | The figures of the paper and appendix (PDF) |
| `models/` | Model card of the hisp model (weights on the Hugging Face Hub, link anonymized: ANONYMOUS/hisp-model) |

## Pipeline

| Step | Script | Where | What it does |
|---|---|---|---|
| 0 | `00_unidades.py` | CPU | Splits the parquet files into work units of ~1 M tweets |
| 1a | `01_extraer.py` | CPU array | Vectorized regex for all finite forms of *ser*; tweets with an unambiguous form go straight in |
| 1b | `01b_spacy.py` | GPU array | spaCy `es_dep_news_trf` only on tweets whose only candidates are ambiguous (*fue*, *era*, *son*…) |
| 1c | `01c_unir.py`, `01d_validar.py` | CPU | Merges units per country; validates the filter against a full spaCy pass (recall 0.986, precision 0.962) |
| 2 | `02_classify.py` | GPU | Classifies every tweet with *ser* |
| 3 | `03_muestra.py` | CPU | Stratified annotation sample with inclusion probabilities |
| 4 | `04_anotador_abierto.py`, `04b_acuerdo.py`, `04c_auditoria.py` | GPU / CPU | Open-weight LLM annotators (vLLM), agreement and human audit |
| 5 | `05_gold.py` | CPU | Consensus labels and splits |
| 6 | `06_train.py`, `06b_evaluar.py`, `06c_loco.py`, `06d_ablacion.py` | GPU | Fine-tuning (RoBERTuito and BETO, 3 seeds), evaluation, leave-one-country-out, ablation of the non-Colombian positives |
| 7 | `07a_geo.py`, `07_agregar.py` | CPU | City → first-level unit; rates per speaker-capped sample (≤ 10 tweets per speaker), bootstrap CIs and design-based estimates |
| 7b | `07b_geo_analisis.py`, `07c_duplicados.py`, `07g_umbral.py`, `07h_coord_colombia.py`, `07i_dedup_efecto.py` | CPU | Evidence levels, transects and overdispersion; cross-city duplicates; threshold stability; Colombian city coordinates; effect of the deduplication on the country rates (`results/tables/dedup_efecto.md`, at most 0.10‰) |
| 8 | `08_figuras.py`, `08b_atlas.py`, `08c_mapa_circulos.py` | CPU | Figures; capture-circle maps (15 mi / 24 km or 7 mi / 11 km around each city). The maps need two Natural Earth shapefiles that are not in the repository (see below) |
| 8d | `08d_figuras_corregidas.py` | CPU | Figure 1 of the paper (`fig_tasas_pais`, the three rates per country, with the audit-corrected rates of `results/tables/tasas_corregidas.csv`) and Figure 2 (`fig_f1_pais`, F1 per country, with the full model and LOCO as means of three seeds, from `results/tables/f1_sf_pais_semillas.csv`). Both figures group the countries by the level of the paper (core, secondary and the rest, from `results/tables/niveles_pais.csv`), with a gap and a label for each group (Core, Secondary, Other), and keep the earlier order inside a group (classifier rate in `fig_tasas_pais`, F1 of the full model in `fig_f1_pais`) |
| 11 | `11_horas_gpu.py` | CPU | GPU hours reconstructed from the job logs |
| v3 | `v3/01_split.py`, `v3/00_armar_prompts.py`, `v3/04v3_anotador.py`, `v3/02_evaluar.py`, `v3/04f_fable.py`, `v3/05f_evaluar.py` | CPU / GPU | Pre-registered split of the audit, v3 prompt and blocks, open-weight v3 annotator, evaluation |
| v3 control | `v3/00_armar_control.py`, `v3/04v3_anotador_sistema.py`, `v3/04v3_control.sbatch`, `v3/01_evaluar_control_guia.py` | CPU / GPU | Guideline control: the control guideline (v3 without the deletion test), the open-weight annotator with a system prompt of choice, its Slurm file and the evaluation |
| c | `coding/00_armar.py`, `coding/04c_codificador.py`, `coding/02_resumir.py`, `coding/03_tabla3.py`, `coding/05_manual.py` | CPU / GPU | Three-model codings of the error typology and of the SF in Spain, summary, table by error type, tables of the hand coding |
| g | `control/06g_control.py`, `control/06g.sbatch`, `control/09_evaluar_control.py` | GPU / CPU | Controls of the ablation (class proportions, easy and hard negatives) and leave-one-country-out with seeds 1337 and 2024, and the evaluation of both |
| a | `correction/00_datos.py` to `10_votos.py`, `correction/run_all.sh` | CPU | Audit correction of rates and metrics (`comun.py` holds the shared estimator). `06_brecha_niveles.py` defines the gap between levels and adds mean and median gaps, `07_tabla_paises.py` writes the country table with intervals and the Jeffreys alternative for S4 and C0, and `08_pooling_parcial.py` shrinks the three confirmation rates with a beta-binomial model. `09_precision_humana_diseno.py` estimates the precision of the Colombian model against the human labels over all tweets that it labels SF in the 20 countries (stratum E0), with the design weights and the two-phase bootstrap, and lists the unweighted audit proportions of every model with numerators and denominators. `10_votos.py` tabulates the SF vote patterns of the three families; the Gemma and Mistral votes are original records, and the Claude vote is an original record only for the 200 audited tweets and is rebuilt elsewhere (header of the script). Two further scripts run on their own after these. `11_celda_discutida.py` gives other rates to the 154 contested tweets that the audit did not cover. `12_reanalisis_revision.py` holds the checks of the revision of 8 Dec 2026, none of which relabels a tweet or trains a model: the gaps between levels with a pooled Jeffreys rate per country, the rates when the rows outside the audited cells receive the share of missed SF, Spain with the share of the hand coding, the threshold and the base-rate correction against the human labels, SF precision by family in the guideline control, the allocation of the audit by country, stratum and level, and the audit tweets touched by the four clarifications of the guideline |

Rates are SF per 1,000 tweets containing *ser*. A speaker is a user in a city. Before aggregation, tweets that the source corpus assigns to more than one city (identical text and date; up to 33% of rows in Costa Rica) are kept once, in the city with more tweets; first-level units in which more than 20% of the kept tweets come from pairs of cities farther than 60 km apart are flagged as unreliable (`fiable = False`). Units enter maps and tables with at least 5,000 tweets with *ser* after the cap, and carry an evidence level (the size class of the paper): A (≥ 20,000), B (10,000–19,999) or C (5,000–9,999); maps hatch levels B and C.

## Guideline control (21 Nov 2026)

### What the control is

The revised guideline (v3) brought each model family closer to the human labels of the audit. Between the annotation of October and that of November, however, the guideline, the Claude model, the input format and the voting rule changed together. The control isolates one of these factors, the deletion test (section G5 of the revised guideline). The same three models label the same blocks of 10 tweets with the same structure of system prompt, once with the revised guideline (the runs of 19 Nov, `ajuste_R1` and `sellado_FINAL`) and once with the control guideline (`ajuste_CTRL` and `sellado_CTRL`). Each condition takes a plain majority of three votes.

The control guideline is the revised guideline without the test. It drops the section on the test with its five steps and six examples, the mentions of the test in the introduction, in the definition of SF and in clarification 13, and the output field `prueba` (11 lines removed and 6 changed, listed in `data/annotation_guidelines/v3/diferencias.txt`). Its definition of SF carries the sentence of the earlier protocol, by which the sentence keeps its meaning if *ser* is removed. The labels (ERRATA included), the clarifications and the order of the decisions do not change.

### Models and date

All runs took place on 21 Nov 2026. Claude (`claude-opus-5-5`) ran as Claude Code agents with reasoning, in two agent runs that labelled the 200 audit tweets once more and that both reported this model id. The plan says `sin razonamiento` for the three models, which holds for the open-weight models only. `gemma-4-31B-it` and `Mistral-Medium-3.5-128B` ran with vLLM, without reasoning, at temperature 0 and with seed 42. Their four runs (two models, two parts) took about 0.6 GPU hours (1,984 GPU-seconds by the scheduler). No answer was invalid.

### Analysis plan

`data/preregistration/plan_control_guia.md` was written on 21 Nov 2026 before any run with the control guideline. It fixes the two conditions, the main metric (five-class Cohen's κ against the human labels on the 100 held-out tweets, for each family and for the majority, with a paired bootstrap of 10,000 replicates and seed 1), the secondary metrics (SF precision and recall, the unanimous SF that the linguists confirm, and all of them on the tuning half and on the 200 tweets), a single run per model and part, and the reading of the result. The plan has no external timestamp.

`data/preregistration/hashes_plan_control_guia.txt` holds five SHA-256 hashes. The hash of the plan is that of the text written before the runs. The section "Resultado" was appended afterwards, and the text before that heading, ending in one line break, still gives the recorded hash. The other hashes are those of `sistema_control.txt`, of the two result files, which the evaluation script reproduces, and of the work copy of `00_armar_control.py`, from which the released script differs in its paths. The plan and the hash file name the files by their place in the work folders. There, `b_prereg/` is `data/preregistration/` (the frozen prompt is in `data/annotation_guidelines/v3/`), `e_guia_control/` holds what is now in `data/annotation_guidelines/v3/`, `scripts/v3/` and `results/v3_prereg/`, and `out/control_guia.csv` is `results/v3_prereg/control_guia.csv`.

### How to run

Run the commands from the repository root.

| Part | Command | Needs |
|---|---|---|
| Control guideline | `python scripts/v3/00_armar_control.py` | Nothing else. It rebuilds the four control files in `data/annotation_guidelines/v3/` from the revised guideline and prints the hash of `sistema_control.txt` |
| Open-weight annotators | `sbatch scripts/v3/04v3_control.sbatch --modelo gemma-4-31B-it --tag gemma_v3 --chat-kwargs '{"enable_thinking": false}' --sistema sistema_control.txt --parte sellado --ronda CTRL` (also `--parte ajuste`) | `scripts/v3/04v3_anotador_sistema.py`, `sistema_control.txt` and the blocks written by `scripts/v3/00_armar_prompts.py` copied to `$VH/work_b_v3/`; the Mistral call is in the header of the sbatch file |
| Evaluation | `python scripts/v3/01_evaluar_control_guia.py` | Nothing else. It reads `data/v3_labels/`, `data/human_audit_labels.csv` and `data/preregistration/ids_*.txt`. A few minutes on CPU |

No script runs the Claude agents. Each one read `sistema_control.txt` and the same blocks and returned one CSV per part.

The evaluation writes `results/v3_prereg/resultados_control_guia.md` and `control_guia.csv`. For the held-out half (`Sellados`), the tuning half (`Ajuste`) and the 200 tweets, they give the κ of each family and of the majority (`consenso`) without the test (`control`, `kappa_ctrl`) and with it (`guía revisada`, `kappa_rev`), the paired difference with its 95% interval, SF precision and recall as counts, the unanimous SF that the linguists confirm, and the numbers of ERRATA labels and of invalid answers.

### Result

On the 100 held-out tweets, κ against the human labels rises with the test from .499 to .554 for Claude (+.055 [−.032, +.142]), from .220 to .388 for Gemma (+.167 [+.030, +.307]), from .095 to .182 for Mistral (+.087 [−.014, +.186]) and from .272 to .477 for the majority (+.205 [+.089, +.320]). The values with the test are those of `results/v3_prereg/eval_sellado_FINAL.md`, which the script reproduces first. SF precision of the majority is 18/52 without the test and 17/33 with it, and SF recall is 18/21 and 17/21. On the 200 tweets, κ of the majority rises from .204 to .379 (+.175 [+.098, +.252]). Each condition ran once, so the intervals leave out the variation between runs.

### Label files without text

As for the v3 runs, the release keeps only `id`, `etiqueta` and `bloque` of the control labels (`data/v3_labels/*_CTRL_*.csv`). The notes of the annotators can quote the tweet, and the raw responses of the open-weight models are not released for the same reason.

## Controls of the ablation and leave-one-country-out with three seeds (20 Nov 2026)

### What the controls are

In the ablation, adding the non-SF tweets of the 20 other countries to the Colombian training data (`solo_neg`, "+negatives" in the paper) raises the precision of SF outside Colombia from .51 to .90. Those 5,054 tweets were selected through strata defined by the Colombian model, and they also lower the share of SF in the training data from 27.0% to 15.8%. Three further configurations separate these factors. All of them keep the Colombian training data, and the test sets do not change.

| Configuration | Name in the paper | Training tweets (SF %) | What it adds to the Colombian data |
|---|---|---|---|
| `solo_col` | COL only | 7,108 (27.0) | nothing |
| `col_prior` | Repeated | 12,162 (15.8) | 5,054 Colombian non-SF tweets, repeated (drawn with replacement, seed 0), with the labels of the negatives of `solo_neg`. Only the class proportions change |
| `neg_faciles` | Easy | 8,498 (22.6) | 1,390 non-SF tweets of the other countries from strata SH, EC, S3, S4 and C0 (SF probability below .05 for the Colombian model), with the labels of the hard set (sampling seed 0) |
| `neg_dificiles` | Hard | 8,498 (22.6) | the 1,390 non-SF tweets of the other countries from strata E0, S1 and S2 (SF probability of .05 or more) |
| `solo_neg` | +negatives | 12,162 (15.8) | all 5,054 non-SF tweets of the other countries |
| full | full | 12,769 (19.8) | the 5,054 non-SF tweets and the 607 SF of the other countries |

A matched set of new Colombian hard negatives cannot be built, because the labelled Colombian hard negatives are already in the Colombian training data. The controls therefore vary difficulty among the tweets of other varieties. They do not vary the variety of hard negatives.

The leave-one-country-out models (the full training data without one country) existed for seed 42. The same script trains them for seeds 1337 and 2024, for the 21 countries.

### Models, seeds and date

All runs fine-tune RoBERTuito (`pysentimiento/robertuito-base-cased`, as in `06_train.py`) with the hyperparameters of `06_train.py` and seeds 42, 1337 and 2024. The 51 new runs (9 for the controls and 42 for leave-one-country-out) ran on 20 Nov 2026 on single A100, L40 or H100 GPUs and took one to five minutes each. `solo_col`, `solo_neg`, the full model and the leave-one-country-out models of seed 42 come from the earlier runs of `06_train.py`. The model weights of the 51 new runs were not kept, because `06g_control.py` deletes each model after it has predicted test and test_geo (`--guardar` keeps it). Only the prediction files remain, and they stay in `$PRIV`.

### Analysis plan and deviations

`results/control/plan_analisis.md` was written on 20 Nov 2026 before any model of this block was trained. It fixes the configurations, the main metric (weighted precision, recall and F1 of SF on test_geo outside Colombia against the consensus), the secondary metric (the same against the human labels of the audit, unweighted), the four paired differences and what is reported. `results/control/hashes_plan.txt` holds the SHA-256 hashes of the plan and of `06g_control.py` as they were before training. The plan has no external timestamp.

Four things changed afterwards, and none of them changes a configuration, the sampling or the training.

1. The one deviation logged in the plan. The three `col_prior` runs failed at start because of the line that prints the summary of the added rows (`pd.crosstab` does not accept repeated indices in the pandas of the cluster). That line now uses a `groupby`, and the runs were sent again. The note was appended to the plan, so the current hashes of `plan_analisis.md` and `06g_control.py` differ from those in `hashes_plan.txt`. The text of the plan before that note was not kept as a separate file.
2. After the first results, section B of `09_evaluar_control.py` was extended with a LOCO row against the human labels (each audited tweet scored by the model of the same seed that did not see its country, three seeds) and its paired difference from the full model. The plan does not list this row. In the paper it replaces the one-seed LOCO row of `scripts/correction/02_modelos_vs_humano.py`.
3. At the same time the script began to write `control_semillas.csv`, the values of each seed whose mean and standard deviation were already in the tables.
4. The plan says that it answers a pre-submission review. The file path of that review was removed from the released copy, as were all paths of internal files. This is one more reason why the hash of the released plan differs from the one in `hashes_plan.txt`.

Changes 2 and 3 use the same bootstrap replicates and draw no new random numbers, so every other number is identical to the first run.

### How to run

| Part | Command | Needs |
|---|---|---|
| Sizes of the training sets | `$PY scripts/control/06g_control.py --control 0 --solo-datos` (also 3 and 6 for the other variants) | `$VH` with `scripts/06_train.py` and the splits. No GPU |
| Controls | `sbatch --array=0-8 scripts/control/06g.sbatch --control` | `06g_control.py` copied to `$VH/work_d_control/`. Task `i` is variant `i // 3` (`neg_dificiles`, `neg_faciles`, `col_prior`) with seed `i % 3` |
| Leave-one-country-out, seeds 1337 and 2024 | `sbatch --array=0-41 scripts/control/06g.sbatch --loco` | As above. Task `i` is country `i // 2` |
| Evaluation | `PRIV=/path/to/private python scripts/control/09_evaluar_control.py` | `$PRIV/a_lustre/preds/pred_*.parquet` (copies of `$VH/out/train_hisp`) and `$PRIV/a_correccion/ids.csv` from `scripts/correction/00_datos.py`. About three minutes on CPU |
| Figure 2 (F1 per country) | `python scripts/08d_figuras_corregidas.py --solo f1 [--preds $PRIV/a_lustre/preds]` | Without `--preds` it reads `results/tables/f1_sf_pais_semillas.csv` |

The evaluation writes `results/control/resultados_control.md` and five tables. `control_ponderado.csv` has the weighted scores against the consensus with bootstrap intervals and the standard deviation across seeds, `control_pares.csv` the paired differences against the consensus and against the human labels, `control_humano.csv` the scores against the human labels, `control_semillas.csv` the values of each seed and `loco_semillas.csv` the F1 of the full model and of LOCO per country and seed. The bootstrap intervals resample tweets and do not include the variation between seeds. For `col_prior` that variation is as large as its effect (precision .56, .55 and .65 in the three seeds, against .48, .55 and .51 for `solo_col`).

### Natural Earth shapefiles for the maps

The maps need two Natural Earth shapefiles (public domain, https://www.naturalearthdata.com, version 5.1.1) that are not in the repository, `ne_10m_admin_1_states_provinces/ne_10m_admin_1_states_provinces.shp` and `ne_50m/ne_50m_admin_0_countries.shp`. Download them once and put them in `data/geo/` or in the folder given by the environment variable `NE_DIR` (see `scripts/geo.py`). `07a_geo.py`, `08_figuras.py` and `08b_atlas.py` read them through `geo.py`. `07a_geo.py` and `07h_coord_colombia.py` also read `ne_10m_populated_places/ne_10m_populated_places.shp` from `data/geo/`.

## Guideline v3, pre-registration, codings and audit correction (19 Nov 2026)

### Annotators

Three annotators labelled the v3 rounds and the two codings on 19 Nov 2026. Claude (`claude-opus-5-5`) ran as blind Claude Code agents with reasoning. The pre-registration (`data/preregistration/prerregistro.md`) says `todos sin razonamiento`, which holds for the open-weight models only: Claude reasoned before answering in every round, as in October. `gemma-4-31B-it` and `Mistral-Medium-3.5-128B` ran with vLLM, without reasoning, at temperature 0 and with seed 42. All three received the same system prompt and the same blocks of 10 shuffled tweets (seed 7), with id and text only.

### Pre-registration

`data/preregistration/prerregistro.md` was written before any v3 run. It fixes the split of the 200 audit tweets into 100 tuning and 100 sealed tweets, the metric (five-class Cohen's κ of the majority of the three annotators against the human labels), at most one tuning round after R0, and a single run on the sealed part with the frozen guideline. Deviations and the sealed result were appended at the end, with their dates, as the document itself allows. The guideline was frozen after R1 (`data/annotation_guidelines/v3/sistema_v3_congelado.txt`).

### How to run each part

Run the commands from the repository root.

| Part | Command | Needs |
|---|---|---|
| Split check | `python scripts/v3/01_split.py` | Nothing else. It rebuilds both id lists and checks them against `data/preregistration/hashes.txt`. With `PRIV` set, it also writes the texts of each part |
| v3 prompt and blocks | `PRIV=/path/to/private python scripts/v3/00_armar_prompts.py ajuste` (or `sellado`) | `$PRIV/auditoria_<part>.csv` (id, tweet) |
| v3 open-weight annotators | `sbatch scripts/slurm/04v3.sbatch --modelo gemma-4-31B-it --tag gemma_v3 --chat-kwargs '{"enable_thinking": false}' --parte ajuste --ronda R0` | The script, `sistema_v3.txt` and the blocks copied to `$VH/work_b_v3/`; the Mistral call is in the header of the sbatch file |
| v3 evaluation | `python scripts/v3/02_evaluar.py ajuste R0` (also `ajuste R1`, `sellado FINAL`) | Nothing else. It reads `data/v3_labels/` and `data/human_audit_labels.csv` |
| Coding prompts and blocks | `PRIV=/path/to/private python scripts/coding/00_armar.py` | `$PRIV/ciega.csv` (id, tweet) |
| Coding with open-weight models | `sbatch scripts/slurm/04c.sbatch --modelo gemma-4-31B-it --tag gemma --chat-kwargs '{"enable_thinking": false}' --tarea tipologia` | As for v3, with `sistema_<task>.txt` and `bloques_<task>.jsonl` |
| Coding summary | `python scripts/coding/02_resumir.py` | Nothing else. It reads the labels in `results/coding/etiquetas_*.csv` |
| Table by error type (three models) | `python scripts/coding/03_tabla3.py --preds $VH/out/train_hisp` | `pred_robertuito_seed42.parquet` from `06_train.py` (the released run) and, if present, those of seeds 1337 and 2024. Besides the table by category, it gives the share that the full model corrects among the tweets whose majority category is an error type. The tweets that the majority codes as SF and those without a majority are reported apart |
| Hand coding tables | `python scripts/coding/05_manual.py --preds $VH/out/train_hisp` | The prediction files `pred_robertuito_seed42.parquet`, `pred_robertuito_seed1337.parquet` and `pred_robertuito_seed2024.parquet` from `06_train.py`. It reads the hand codes and the model labels in `results/coding/` and the city rates in `results/tables/tasas_ciudad.csv` |
| Audit correction | `PRIV=/path/to/private sh scripts/correction/run_all.sh [--traer]` | The copies listed in the header of `scripts/correction/00_datos.py`. Without `PRIV`, only `05_auditoria_tasas_kappa.py` runs, from `data/human_audit_labels.csv` |

No script runs the Claude agents. Each one read the same system prompt and blocks and returned one CSV per round; their labels are in `data/v3_labels/` and `results/coding/`.

### Label files without text

The annotators also wrote a note per tweet, and the Claude agents in R1 and the sealed run wrote the sentence left after deleting *ser* (`prueba`). Both fields can quote the tweet, so the release keeps only `id`, `etiqueta` and `bloque`. The raw responses of the open-weight models are not released for the same reason. The ids are the sample ids of `data/gold_hisp_labels.csv` and `data/human_audit_labels.csv`, which link them to `fila`.

### Hand coding (8 Dec 2026)

One of the authors coded by hand the 150 false positives of the Colombian model and the 61 Spanish SF on 8 Dec 2026. The error table of the paper and its paragraphs on Spain rest on this coding, and the three-model codings of 19 Nov stay in the release for comparison (`resumen_manual.md` gives the agreement between the two). The sheet with the tweet texts and the coder's notes is not released, because the notes can quote the tweets. `etiquetas_manual_tipologia.csv` keeps the id, the code (`manual`) and `repeated_ser`, which marks the typos that repeat a form of *ser*. `etiquetas_manual_espana.csv` keeps the id, the code, `typo` for the tweets rejected as typos, and the city and region of capture.

### Claude Fable 5.2 with the revised guideline (8 Dec 2026)

As a check outside the pre-registration, Claude Fable 5.2 (`claude-fable-5-2`) labelled the same blocks as the three families, once and through the provider's API. It labelled the 200 audit tweets with the frozen v3 prompt (`data/v3_labels/sellado_POST_fable.csv` and `ajuste_POST_fable.csv`), the 150 false positives and the 61 Spanish SF (`results/coding/etiquetas_fable_*.csv`). The model always reasons and takes no temperature or seed, so the run cannot be repeated bit by bit, and no fallback model was configured. `scripts/v3/04f_fable.py` makes the requests. It needs `PRIV` with the blocks and an API key, in `ANTHROPIC_API_KEY` or in a file given with `--key-file`. `scripts/v3/05f_evaluar.py` writes `results/v3_prereg/resultados_fable.md` and `claves_fable.csv` from the label files alone. Against the human labels, κ is .58 on the held-out half and .56 on the 200 tweets, against .55 and .51 for `claude-opus-5-5`.

### Results that the paper mentions without printing them

The paper points to the repository for results that it does not print. Duplicates by country are in `results/tables/duplicados_pais.csv`. F1 per country for the Colombian model, the full model and LOCO is in `results/tables/f1_sf_pais_semillas.csv`, and the values per seed are in `results/control/loco_semillas.csv`. The design-based country rates under each label source are in `results/eval/evaluacion_final_diseno_fuentes.csv`. Rates by first-level unit and the check of the size classes are in `results/tables/tasas_adm1.csv` and `umbral_fiabilidad.md`. The variation within countries and the border transects of the core are in `results/tables/sobredispersion.csv`, `transectos.csv` and `geo_analisis.md`.

### Removed files

`results/eval/errores_v2_counts.md` and `results/tables/sf_espana_counts.md` held earlier codings of the same two samples by a single annotator (3 Nov 2026). The three-model codings in `results/coding/` replace them.

### What cannot be reproduced

The original annotation of October 2026 was done by Claude Fable 5.2 agents, which did not log their model identifier. Their per-tweet blind votes were not kept, and neither were the file that selected the 2,748 rows sent to the reviewers nor `mayoria.csv`. The rule that selected them is the one in `data/annotation_guidelines/revisores.md` (rows without a majority, SF with two votes and SF voted only by Claude), whereas `04b_acuerdo.py` flags a wider set, every SF vote that is not unanimous (3,858 rows in `results/eval/acuerdo.md`). So `05_gold.py` cannot be rerun from the votes, and `data/gold_hisp_labels.csv` and the `claude` column of `data/human_audit_labels.csv` are the record of that annotation. The audit correction rebuilds the Claude SF vote from the SF type that only Claude assigned (`scripts/correction/00_datos.py` explains the rule and checks it on the audit). Without the final per-row file, rows labelled SIN_SER or OTRA_LENGUA cannot be told apart from DUDOSO rows and typos, so the correction tests three variants of that discount. The Claude Code agents are not deterministic, so a new run would not give exactly the same labels.

`data/preregistration/prerregistro.sha256` is the hash of the text written before the runs, and the current file no longer matches it because the deviations and the result were appended; the earlier text was not kept as a separate file. The hash of the frozen prompt in the pre-registration (53a671…) is that of the file on disk, with Windows line endings, while `00_armar_prompts.py` prints a728bc… for the same text in memory.

The model weights of the 51 runs of 20 Nov 2026 (controls and leave-one-country-out with seeds 1337 and 2024) were not kept, so their predictions can only be regenerated by training again.

### Paths

No script holds a real user path. `$VH` is the project folder on the cluster (`/path/to/vardial_hisp`, set in `scripts/slurm/env.sh`). `$PRIV` (default `/path/to/private`) is a local folder with the copies that hold text or the full sample and are not distributed: `ciega.csv`, `clave.csv`, `auditoria_<part>.csv`, `a_lustre/` (copies of `splits_hisp.parquet`, the open-model votes, `poblacion.csv`, `pred_*.parquet` and `pred_corpus_muestra.csv` from `$VH`), `a_correccion/ids.csv` (written by `scripts/correction/00_datos.py`) and `c_out/`.

## Data and ethics

No tweet text is redistributed, in line with the X/Twitter terms of service and to protect the authors of the
tweets. The tweets come from two collections of geolocated tweets compiled in earlier work. The
21-country collection (Jiménez et al., 2018) covers cities with more than 100,000 inhabitants. Its compilers report
333 cities, and the tweets with *ser* used here come from 332. All comparisons between countries use this
collection. The Colombian collection (Rodríguez-Díaz et al., 2018) is used only for Colombia, and the two are never
pooled. Researchers can request access from the compilers. `fila` is the row index of each annotated tweet in the
21-country collection (files in numeric order), so that labels can be matched to the texts by anyone with access.
The release contains no user ids, and the city is kept only at the level used in the analysis. Tweet dates are
reduced to the year (column `anio` of `data/gold_hisp_labels.csv`, which replaces the earlier `fecha`); the full
dates are in the source corpus, which is not distributed, and the steps that use them (the removal of tweets
repeated across cities by text and date in `07_agregar.py` and `07c_duplicados.py`) read them there. The 11,449
Colombian tweets of the earlier reference set are not included for the same reason.

### Human labels

Two linguists labelled the 200 tweets of the audit independently (Cohen's κ = .94), and a third linguist, one of
the authors, settled the remaining cases. The column `human` of `data/human_audit_labels.csv` holds the final label,
and the two separate label sets are not in the repository. Earlier documents in the repository, written during the work (the analysis plans and the
audit reports), refer to "la anotadora" in the singular.

Jiménez et al. (2018). Automatic detection of regional words for Pan-Hispanic Spanish on Twitter. In *Advances in
Artificial Intelligence, IBERAMIA 2018*, Lecture Notes in Computer Science 11238, 404–416. Springer.

Rodríguez-Díaz et al. (2018). Dialectones: Finding statistically significant dialectal boundaries using Twitter data.
*Computación y Sistemas*, 22(4), 1213–1222.
