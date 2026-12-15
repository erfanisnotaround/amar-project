# Alcohol Use and HDL Cholesterol in US Adults (NHANES 2021–2023)

How is alcohol use related to HDL cholesterol in US adults aged 20+,
and does HDL differ between drinking groups? Statistics course project, Track A.

## Folders
- `src/nhanes.py`: all data rules (load, merge, clean, analysis population, Phase 2 events)
- `src/survey.py`: survey-design statistics (weighted estimates, design-based SEs, CIs, tests, bootstrap)
- `notebooks/`: `01_data_prep` (Tasks 1–5, A1, A2, A4), `02_descriptive` (Tasks 6–9, A3),
  `03_probability` (Tasks 1–9, A1–A4), `04_inference` (Phase 3: Tasks 1–9, A1–A3)
- `figures/`: charts made by notebooks 02, 03 and 04
- `reports/`: phase reports (PDF) and `phase3_tests_and_cis.csv`, the Phase 3 table of tests and CIs
- `data/`: raw and processed data (not in git; see `data/README.md`)
- `PROJECT_CARD.md`: the question, variables and limitations

## How to run (Python 3.14)
1. `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
2. Download the 3 data files into `data/raw/` (see `data/README.md`).
3. Run `notebooks/01_data_prep.ipynb`. It creates `data/processed/phase1_clean.csv`.
4. Run `notebooks/02_descriptive.ipynb`. It needs the file from step 3.
5. Run `notebooks/03_probability.ipynb`. It needs the same file from step 3.
6. Run `notebooks/04_inference.ipynb`. It needs the raw files from step 2 (it rebuilds the full survey
   file so the standard errors use the whole design) and writes `reports/phase3_tests_and_cis.csv`.
