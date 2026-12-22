# Alcohol Use and HDL Cholesterol in US Adults (NHANES 2021–2023)

How is alcohol use related to HDL cholesterol in US adults aged 20+, and does HDL differ
between drinking groups? Statistics course project, Track A.

## Files
- `src/nhanes.py`: loads and joins the three NHANES files, applies the inclusion rules and defines the Phase 2 events
- `src/survey.py`: survey-design statistics (weighted estimates, design-based SEs, CIs, tests, bootstrap)
- `notebooks/`: `01_data_prep` (Phase 1: Tasks 1–5, A1, A2, A4), `02_descriptive` (Tasks 6–9, A3),
  `03_probability` (Phase 2: Tasks 1–9, A1–A4), `04_inference` (Phase 3: Tasks 1–9, A1–A3)
- `figures/`: charts from notebooks 02, 03 and 04
- `reports/`: phase reports, including the final Phase 1 question (Task 10) in `phase1.pdf`, and `phase3_tests_and_cis.csv`
- `data/`: raw and processed data, not in git (see `data/README.md`)
- `PROJECT_CARD.md`: the question, variables and limitations

## How to run (Python 3.14)

From the project root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Download the three files listed in [data/README.md](data/README.md) to `data/raw/`. Start Jupyter with `.venv/bin/jupyter lab`. Open each notebook in `notebooks/` and run all its cells from a fresh kernel. The relative paths assume the notebook directory is the working directory.

1. `01_data_prep.ipynb` creates `data/processed/phase1_clean.csv`. The merge retains 11,933 interview records. The final file has 4,776 adults.
2. `02_descriptive.ipynb` reads that CSV and writes figures 1–5. Median HDL is 52 mg/dL and the interquartile range is 19 mg/dL.
3. `03_probability.ipynb` reads the same CSV and writes figures 6–9.
4. `04_inference.ipynb` rebuilds the survey design from the raw files and writes figures 10–13 and `reports/phase3_tests_and_cis.csv`.

The PDFs are separate reports. Running the notebooks regenerates the analysis and figures, not the PDFs.
