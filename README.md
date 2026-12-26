# NSCLC mechanistic metastatic-seeding twin + survival ML

Code, derived data and research tool for:

> Sridharan P, Ghosh M. *Transportability of a mechanistic metastatic-seeding digital twin combined with survival machine learning for resected non-small cell lung cancer: development in TCGA and external validation in East Asian and never-smoker cohorts.* Submitted to *Journal of Translational Medicine*.

## Repository layout
```
code/      analysis scripts 01–11 (run in order by run_all.sh)
derived/   harmonized cohorts and twin outputs written by 01–02
results/   all tables and numbers reported in the paper (03–11)
figures/   all figures (03–11)
tool/      frozen model export and the self-contained research tool page
SHA256SUMS.txt   checksums of the exact public input files
```

## What each step does
| Step | Script | Output |
|---|---|---|
| Download public clinical files (cBioPortal DataHub) and verify checksums | `fetch_data.sh` | `data/` |
| Harmonize cohorts | `code/01_harmonise.py` | `derived/*.csv`, `derived/cohort_flow.json` |
| Mechanistic twin: calibration on TRACERx + features | `code/02_mechanistic.py` | `derived/mechanistic_summary.json`, twin features |
| Nested CV, final models, external validation, paired bootstrap | `code/03_models.py` | `results/*.csv` |
| Calibration, decision curves, risk groups, learning curves, SHAP | `code/04_figures.py` | `figures/`, `results/figure_numbers.json` |
| Sobol sensitivity, twin trajectories | `code/05_twin_sensitivity.py` | `results/sobol_indices.csv`, figures |
| Cohort table, design figure, tool export, supplementary figure | `code/06`–`09` | `results/`, `figures/`, `tool/model_export.json` |
| Hazard ratios, PH diagnostics, calibration slope, subgroups, sensitivity, twin vs TCGA DFS, sample size | `code/10_extended_analyses.py` | `results/extended_analyses.json`, `figures/figS4_*` |
| Twin quadrature / Monte Carlo convergence | `code/11_numerics.py` | `results/twin_numerics.json` |
| Research tool page | `tool/build_tool.py` | `tool/nsclc_twin_tool.html` |

```bash
pip install -r requirements.txt   # Python 3.13
./fetch_data.sh                   # ~3 MB of public clinical files; fails if any checksum differs
./run_all.sh                      # ~25 min on 4 cores; fixed seed 20261020
```
or `docker build -t nsclc-twin . && docker run --rm nsclc-twin`.

## Where each figure and table of the paper comes from
| Paper | File |
|---|---|
| Fig. 1 Study design | `figures/fig1_study_design.png` |
| Fig. 2 Twin behavior | `figures/fig7_twin_trajectories.png` |
| Fig. 3 Twin vs TCGA DFS | `figures/figS4_twin_vs_tcga_dfs.png` |
| Fig. 4 Risk groups | `figures/fig4_risk_groups_km.png` |
| Fig. 5 Calibration | `figures/fig2_calibration.png` |
| Fig. 6 Decision curves | `figures/fig3_decision_curve.png` |
| Fig. 7 Learning curves | `figures/fig5_learning_curves.png` |
| Table 1 Twin parameters | `derived/mechanistic_summary.json`, `derived/twin_params.json` |
| Table 2 Cohorts | `results/table1_cohorts.csv` |
| Table 3 Clinical Cox model | `results/clinical_cox_hr_ph.csv` |
| Tables 4–5 Discrimination | `results/nested_cv_summary.csv`, `results/external_validation.csv`, `results/paired_delta_c.csv` |
| Table 6 Calibration and subgroups | `results/external_calibration_slope.csv`, `results/subgroup_cindex.csv`, `results/figure_numbers.json` |
| Additional file 1, Figs. S1–S3 | `figures/figS1_calibration_surface.png`, `figures/figS2_sobol.png`, `figures/fig6_shap.png` |

## Cohorts
| Role | Study (cBioPortal id) | Analyzed n (deaths) |
|---|---|---|
| Development | TCGA LUAD + LUSC (`luad_tcga`, `lusc_tcga`) | 945 (337) |
| External 1 | OncoSG (`luad_oncosg_2020`) | 296 (88) |
| External 2 | NCI Sherlock-Lung (`lung_nci_2022`) | 169 (42) |
| Twin calibration only | TRACERx (`nsclc_tracerx_2017`) | 95 (24 relapses) |

## Key results
External Harrell's C of the clinical + twin Cox model: OncoSG 0.707 (0.649–0.763), Sherlock-Lung 0.663 (0.588–0.749). The risk ranking transported, but absolute 36-month mortality was overestimated (observed/expected 0.58 and 0.48) until the baseline hazard was re-estimated in each cohort. Twin features added no discrimination over clinical variables (paired ΔC −0.002 (−0.007 to +0.002) and +0.000 (−0.002 to +0.003)), as the span property (Proposition 3) predicts.

## Leakage safeguards
* Standardization inside scikit-learn pipelines; hyperparameters tuned by inner CV nested in outer 5×3 CV.
* External cohorts evaluated once, by models frozen after TCGA development.
* Twin parameters come from literature and TRACERx only; no TCGA, OncoSG or Sherlock-Lung outcome enters the twin.
* The ridge penalty called η in the paper is the `alpha` argument of scikit-survival.

## Research tool
`tool/nsclc_twin_tool.html` is a self-contained page reproducing the frozen primary model exactly (checked against scikit-survival in `code/08_export_tool.py`). It offers the baseline re-estimated for each external cohort. **Research use only; not a medical device.** See `MODEL_CARD.md`.

## Licence and data terms
Code: MIT. Source data remain under the terms of the original studies and cBioPortal; this repository redistributes only derived, de-identified analysis tables.

## Changes in v1.1
* Restored the folder layout (`code/`, `derived/`, `results/`, `figures/`, `tool/`) that the scripts expect; v1.0.0 had all files at the top level, so `run_all.sh` could not run as published.
* `fetch_data.sh` now checks downloads against the shipped `SHA256SUMS.txt` instead of overwriting it.
* `tool/build_tool.py` reads its numbers from `derived/` and `results/` and no longer needs the manuscript build; `run_all.sh` now rebuilds the tool page.
* No analysis code or result changed.
