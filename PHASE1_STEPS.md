# Phase 1 checklist

Track A: alcohol use and HDL cholesterol in US adults. The original target was 2 November 2026. The course deadline was 12 Aban 1405 (3 November 2026).

## Setup, 2 November

- [x] 1. Set the population to examined adults aged 20+ with HDL and usable drinking frequency. Include age and survey design fields from `DEMO_L`. Leave `RIDRETH3` out of this analysis and record that limitation on the project card. Use frequency for the four groups and frequency times drinks per drinking day for estimated volume.
- [x] 2. Set up `src/`, `notebooks/`, `reports/`, `figures/` and `data/processed/`. Keep `src/__init__.py` so both notebooks can import the same code.
- [x] 3. Record the initial folder structure (original commit subject: `Set up project folders`).

## Data preparation, 2–3 November

- [x] 4. Resolve `data/raw/` from the location of `src/nhanes.py`. Import `Path`, NumPy, pandas and pyreadstat.
- [x] 5. Read `DEMO_L` (11,933 × 27), `ALQ_L` (6,337 × 9) and `HDL_L` (8,068 × 4) with `read_xport` and Latin-1 encoding. In the original import, UTF-8 failed on demographic labels and `read_sas` returned a tiny positive number for some zeros.
- [x] 6. Join the files on `SEQN`. Left joins keep 11,933 people. Check that each ID occurs once.
- [x] 7. Apply the variable-specific refusal and unknown codes in `SPECIAL_CODES`. Set past-year frequency to zero for lifetime abstainers. When frequency is zero, set quantity and heavy-drinking frequency to zero. Exclude the unused fields `ALQ170`, `ALQ280`, `ALQ151` and `ALQ270`.
- [x] 8. Map frequency codes to representative days, then calculate `drinks_per_year`. Use the cut points 0, 12 and 52 for `drink_group`. Restore the sex, education and marital status labels. The initial label `None` was changed to `Non-drinker` because the CSV reader treated it as missing.
- [x] 9. Apply the inclusion rules after cleaning. Counts: 11,933 interviewed, 7,809 aged 20+, 6,064 examined, 5,498 with HDL, 4,776 with usable frequency. Checking the raw field instead would give 4,367: it excludes 413 lifetime abstainers and includes four invalid codes.
- [x] 10. Record the functions (`Add NHANES loading and cleaning functions`).

## Notebook 01: data preparation

- [x] 11. Import the cleaning functions with the project environment.
- [x] 12. Document the NHANES cycle, household interview, exam and public access (Task 1).
- [x] 13. Check one record per participant in each file and the merged data (Task 2).
- [x] 14. Report the row counts and matched IDs for all three files (A1).
- [x] 15. Describe the sampling stages and age selection. Use the interview weight for the full age comparison and the blood-sample weight for HDL. NCHS reports response rates of 34.5% for interviews and 25.6% for exams (Tasks 3 and A2).
- [x] 16. Classify the variables by measurement scale and role (Task 4).
- [x] 17. Compare missingness, codes and ranges. Check for duplicate IDs, responses in skipped fields and inconsistent drinking frequencies. Compare the 722 excluded adults with those retained (Task 5).
- [x] 18. Show the successive exclusions and their counts (A4).
- [x] 19. Create `data/processed/` when absent and write `phase1_clean.csv` without a row index.
- [x] 20. Run from a fresh kernel (`Add data preparation notebook`, 3 November).

## Notebook 02: descriptive statistics

- [x] 21. Load the 4,776 records, restore ordered categories and check for missing group labels.
- [x] 22. Calculate counts and percentages for drinking frequency, sex, education and marital status (Task 6).
- [x] 23. Compare mean, median, standard deviation, quartiles and IQR. The median HDL is 52 mg/dL; Q1 and Q3 are 44 and 63, so the IQR is 19 mg/dL (Task 7).
- [x] 24. Save the HDL histogram, frequency bars, two HDL boxplots and missing-value chart to `figures/` (Task 8).
- [x] 25. Compare group summaries without a significance test. The highest-frequency group has the highest median in both sexes. Men's medians are 45, 44, 47 and 53 mg/dL (Task 9).
- [x] 26. Compare raw and weighted mean HDL (54.6 and 53.8 mg/dL) and past-year drinking (75.8% and 78.6%). Check the changes in age and sex composition (A3).
- [x] 27. Run all cells. The original work separated the descriptive figures (`5933e6d`) from `Add raw vs weighted summaries (Task A3)`.

## Report and documentation

- [x] 28. Prepare the English report with the title, student details and sections for Tasks 1–10 and A1–A4. The original plan for a Persian document changed to HTML printed to PDF.
- [x] 29. Check captions, tables and the five figures against the two notebooks.
- [x] 30. Retain the question in `PROJECT_CARD.md` and explain which observations support the comparison (Task 10).
- [x] 31. Check that the comparison stays descriptive. The local print command is `google-chrome --headless --no-pdf-header-footer --print-to-pdf=reports/phase1.pdf reports/phase1.html`. The HTML source is ignored by Git.
- [x] 32. Document setup and execution order in `README.md`.
- [x] 33. Record the download date, file names, source and rebuild steps in `data/README.md`.
- [x] 34. Check the question, population, variable types and limitations in `PROJECT_CARD.md`.
- [x] 35. Record the first report and documentation (`Add Phase 1 report and READMEs`, 3 November).
- [x] 36. Test from a fresh kernel without a processed CSV. An early run used a stale import and omitted `educ`. Restart the kernel after changes to `src/`.

## Submission and defense

- [ ] 37. Confirm the `phase-1` tag on GitHub. The local tag points to an earlier revision; publishing it would not identify the current report.
- [ ] 38. Confirm the CW upload. The archive needs the report, source code, notebooks, figures, both README files, project card and requirements. Exclude raw and processed data, `.venv/` and caches.
- [ ] 39. Be ready to explain the left joins, zero assignments, missing responses, blood-sample weight and why the median and IQR are useful for skewed distributions.
