# Phase 1: step-by-step checklist

**Deadline:** 12 Aban 1405 (2026-11-03). **Our target:** finish on 2026-11-02.
**Rule:** do one step, tick it `[x]`, commit when the step says so, then go to the next one.

Each step says:
- **Where:** the file or place.
- **Do:** what to do.
- **Done when:** how you know it worked.

---

## Part A: Get ready (about 20 min)

### Step 1: Decide the open items
- **Where:** your head (and `DECISIONS.md` on the `full` branch, if you want to update it).
- **Do:** accept these decisions:
  - [x] Add from DEMO_L: `RIDAGEYR` (age), `WTMEC2YR`, `SDMVPSU`, `SDMVSTRA`. (No `RIDRETH3`: race is not used, note it as a limitation.)
  - [x] Skip pattern: if `ALQ111 = 2` (never drank), then `ALQ121 = 0` and `ALQ130 = 0`.
    Also: if `ALQ121 = 0` (no drink in the past year), then `ALQ130 = 0`. (836 people; without this their `drinks_per_year` is NaN.)
  - [x] Population: age 20+, had the MEC exam, has HDL, has an alcohol answer.
  - [x] Main alcohol number: `drinks_per_year = days_per_year × ALQ130`.
  - [x] Drinking groups: Non-drinker / ≤1 per month / ≤1 per week / 2+ per week.
  - [x] Drop `ALQ170`, `ALQ280`, `ALQ151`, `ALQ270` (too many alcohol variables).
- **Done when:** you agree with all six. ✅ Done 2026-11-02.

### Step 2: Make the folders
- **Where:** the project root.
- **Do:**
  - [x] Delete the empty folder `phase 1/`.
  - [x] Create `src/`, `notebooks/`, `figures/`, `reports/`, `data/processed/`.
  - [x] Create an empty file `src/__init__.py`.
  - [x] Add an empty `.gitkeep` in `notebooks/`, `figures/`, `reports/` (git does not save empty folders).
- **Done when:** running `ls` shows the new folders. ✅ Done 2026-11-02.

### Step 3: First commit
- [x] `git add -A && git commit -m "Set up project folders"` ✅ Done 2026-11-02.

---

## Part B: The cleaning code, `src/nhanes.py` (about 1 h)

This file holds every data rule. All notebooks (in all 5 phases) will use it.

### Step 4: Imports and the data path
- **Where:** `src/nhanes.py` (new file).
- **Do:**
  - [x] Import `numpy`, `pandas`, `pyreadstat`, and `Path`.
  - [x] Make a `RAW` variable that points to `data/raw/`.
- **Done when:** `.venv/bin/python -c "import src.nhanes"` runs with no error. ✅ Done 2026-11-02.

### Step 5: Function `load_raw()`
- **Do:**
  - [x] Read the 3 files with `pyreadstat.read_xport(path, encoding="latin1")`. Without `encoding`, DEMO_L crashes with `UnicodeDecodeError`. **Do not use `pd.read_sas`**: it turns 0 into 5.4e-79.
  - [x] Return `demo, alq, hdl`.
- **Done when:** the shapes are DEMO (11933, 27), ALQ (6337, 9) and HDL (8068, 4). ✅ Done 2026-11-02.

### Step 6: Function `merge_files()`
- **Do:**
  - [x] Left-merge DEMO ← ALQ ← HDL on `SEQN`.
  - [x] Add `assert df["SEQN"].is_unique` (the duplicate check).
- **Done when:** the result has 11,933 rows. ✅ Done 2026-11-02.

### Step 7: Function `clean()`
- **Do:**
  - [x] Make a dictionary of the special codes:
    - `DMDEDUC2`: 7, 9
    - `DMDMARTZ`: 77, 99
    - `ALQ111`: 7, 9
    - `ALQ121`: 77, 99
    - `ALQ130`: 777, 999
    - `ALQ142`: 77, 99
  - [x] Replace those codes with `np.nan`.
  - [x] Apply the skip pattern from Step 1 (both parts: `ALQ111 = 2` and `ALQ121 = 0`). `ALQ142` is skipped too, so set it to 0 when `ALQ121 = 0` (fixed 2026-11-03).
  - [x] Drop `ALQ170`, `ALQ280`, `ALQ151`, `ALQ270`.
- **Done when:** `df["ALQ130"].max()` is 15 or less (no 777/999 left). ✅ Done 2026-11-02.

### Step 8: Function `add_variables()` (new variables)
- **Do:**
  - [x] `days_per_year` = `ALQ121` mapped as 0→0, 1→365, 2→286, 3→182, 4→104, 5→52, 6→30, 7→12, 8→9, 9→4.5, 10→1.5.
  - [x] `drinks_per_year` = `days_per_year × ALQ130`.
  - [x] `drink_group` = `pd.cut(days_per_year, [-1, 0, 12, 52, 366])` with the 4 labels.
  - [x] `sex` = a label version of `RIAGENDR` (1 = Male, 2 = Female), for nicer tables.
  - [x] `educ` and `marital` = label versions of `DMDEDUC2` and `DMDMARTZ` (labels from the CDC codebook). Added 2026-11-03.
  - The first drinking group is called "Non-drinker", not "None": `pd.read_csv` reads the text "None" as missing (fixed 2026-11-03).
- **Done when:** `df["drink_group"].value_counts()` shows 4 groups and no strange values. ✅ Done 2026-11-02.

### Step 9: Function `analysis_population()`
- **Do:**
  - [x] Filter in this order: age ≥ 20 → `RIDSTATR == 2` → HDL not missing → `ALQ121` not missing.
  - [x] After each filter, save the step name and the row count.
  - [x] Return the filtered data **and** a flow table (step, n, dropped).
  - **Run it on the cleaned data** (after `clean()`). Otherwise the never-drinkers have no `ALQ121` and are dropped (4,367 instead of 4,776).
- **Done when:** the flow table goes 11,933 → 7,809 → 6,064 → 5,498 → 4,776. ✅ Done 2026-11-02.

### Step 10: Commit
- [x] `git add src PHASE1_STEPS.md && git commit -m "Add NHANES loading and cleaning functions"` ✅ Done 2026-11-02.

---

## Part C: Notebook 1, `notebooks/01_data_prep.ipynb` (about 2 h)

Use a mix of **markdown cells** (your explanations) and **code cells**.
Open it in VS Code and pick the `.venv` kernel.

### Step 11: Setup cell
- [x] A code cell with `sys.path.append("..")` and the imports from `src.nhanes`.

### Step 12: Task 1, where the data came from (markdown)
- [x] Source: CDC / NCHS, NHANES, August 2021 – August 2023.
- [x] How it was made: a home interview plus the MEC exam (mobile exam truck, blood tests).
- [x] Type: a national survey that is observational and cross-sectional (one time point).
- [x] Access: public, free, no login.

### Step 13: Task 2, what one row means
- [x] Markdown: one row = one person. No repeated visits.
- [x] Code: `df["SEQN"].is_unique` → `True`.

### Step 14: Task A1, files and merge
- [x] Markdown: the 3 files, the key `SEQN`, and why we used a left merge.
- [x] Code: print the row counts of each file and of the merged table.

### Step 15: Task 3 and Task A2, sampling and weights (markdown)
- [x] The 4 stages: counties (PSUs) → small areas → houses → people.
- [x] Oversampling: everyone aged 0–19 and 60+ in a chosen house; random adults aged 20–59.
- [x] So each person has a weight = how many Americans they stand for.
- [x] We use `WTPH2YR` (the blood-sample weight), because HDL comes from blood.
- [x] Response rates: interview about 35%, exam about 26%. So results generalize only with care.
- ✅ Steps 11–15 done 2026-11-02. Response rates checked on the CDC page (2026-11-03): interview 34.5%, exam 25.6%.

### Step 16: Task 4, variable types (markdown)
- [x] A table with each variable, its meaning, its type (continuous, ordinal, etc.) and its role (response, explanatory, control).

### Step 17: Task 5, data quality (code + markdown)
- [x] Code: missing % for each main variable (`df.isna().mean() * 100`).
- [x] Code: how many special codes (7/9, 77/99, 777/999) were found **before** cleaning.
- [x] Code: min/max of HDL, age and `ALQ130`. Look for impossible values.
- [x] Code: the duplicate check (`SEQN` is unique).
- [x] Code: a logic check: anyone with `ALQ111 = 2` who still answered `ALQ121`?
- [x] Code: the 722 adults who have HDL but no alcohol answer (717 left every answer empty, 5 said refused / don't know). Compare their mean age and % female with the people we keep.
- [x] Markdown: for each problem, write **what we do** and **why**.

### Step 18: Task A4, analysis population
- [x] Code: show the flow table from `analysis_population()`.
- [x] Markdown: write the inclusion rules in words.

### Step 19: Save the clean data
- [x] Code: `Path("../data/processed").mkdir(parents=True, exist_ok=True)` first. Git ignores this folder, so a fresh clone does not have it.
- [x] Code: `pop.to_csv("../data/processed/phase1_clean.csv", index=False)` (the analysis population, 4,776 rows)
- **Done when:** the file exists (git ignores it, which is correct). ✅ Done 2026-11-03.

### Step 20: Run everything and commit
- [x] "Restart kernel & Run all". There must be no errors.
- [x] `git add notebooks && git commit -m "Add data preparation notebook"` ✅ Done 2026-11-03.

---

## Part D: Notebook 2, `notebooks/02_descriptive.ipynb` (about 2.5 h)

### Step 21: Setup
- [x] Imports, plus `df = load_clean()` from `src/nhanes.py`.
- [x] `load_clean()` makes `drink_group`, `educ` and `marital` categories again (CSV forgets the order).
- [x] A check cell: 4,776 rows, no missing `drink_group`.

### Step 22: Task 6, frequency tables
- [x] Counts **and** % for `drink_group`, `sex`, `DMDEDUC2` and `DMDMARTZ`.
- [x] Markdown: 2–3 sentences on what stands out.

### Step 23: Task 7, center and spread
- [x] One table for HDL, age, `ALQ130` and `drinks_per_year`, with mean, median, SD, Q1, Q3 and IQR.
- [x] Markdown: HDL is right-skewed (mean > median), so the median and IQR describe it better. `drinks_per_year` is very skewed, so the mean is misleading for it.

### Step 24: Task 8, charts (save each one to `figures/`)
- [x] `fig1_hdl_hist.png`: histogram of HDL.
- [x] `fig2_drink_groups_bar.png`: bar chart of the drinking groups.
- [x] `fig3_hdl_by_drink_group_box.png`: boxplot of HDL by drinking group.
- [x] `fig4_hdl_by_sex_box.png`: boxplot of HDL by sex.
- [x] (Optional) `fig5_missing_bar.png`: missing % per variable.
- [x] Every chart needs a title, axis labels **with units**, and no cut-off axes.

### Step 25: Task 9, descriptive group comparison
- [x] Table: HDL count, mean, median and IQR **per drinking group**.
- [x] Markdown: describe the pattern only. **No** words like "significant" or "test".
- ✅ Steps 21–25 done 2026-11-03.

### Step 26: Task A3, raw vs weighted
- [x] Mean HDL: raw vs weighted (`np.average(..., weights=df["WTPH2YR"])`).
- [x] % who drank in the past year: raw vs weighted.
- [x] Markdown: why they differ (older people were oversampled, and the weights fix that).
- ✅ Done 2026-11-03. Result: HDL 54.6 → 53.8 mg/dL, drank 75.8% → 78.6%. Also shows age, % 60+ and % female, to explain why.

### Step 27: Run everything and commit
- [x] "Restart kernel & Run all". There must be no errors.
- [x] `git add notebooks PHASE1_STEPS.md && git commit -m "Add raw vs weighted summaries (Task A3)"`
- ✅ Done 2026-11-03. Tasks 6–9 and the figures were already committed in `5933e6d`, so this commit only adds A3.

---

## Part E: The report, `reports/phase1.pdf` (about 2.5 h)

Write it in Persian in Google Docs or Word, then export it to PDF.

### Step 28: Report outline
- [x] Title, your name, date.
- [x] Short intro: the question and the data (3–4 lines).
- [x] One section per task: 1, 2, 3, 4, 5, 6, 7, 8, 9, then A1, A2, A3, A4, then 10.
- Written in English as `reports/phase1.html` (HTML, not Google Docs; the Persian version was dropped) and printed to PDF with headless Chrome. Name and student number added; no date (2026-11-03).

### Step 29: Fill the sections
- [x] Copy the text from your notebook markdown and translate it.
- [x] Make tables as **real tables**. Never use a screenshot.
- [x] Insert the figures from `figures/`, each with a caption ("Figure 1: …").
- [x] Under every table or figure: 1–3 sentences on what it means.
- ✅ Done 2026-11-03.

### Step 30: Task 10, the final question
- [x] Write the final question (it can stay the same as in `PROJECT_CARD.md`).
- [x] Explain why this data can answer it (enough people, HDL is measured in a lab, weights exist).
- ✅ Done 2026-11-03. The question stays the same as in `PROJECT_CARD.md`.

### Step 31: Final check of the report
- [x] Search for "معنی‌دار", "p-value", "آزمون" and "اثبات". Remove all of them.
- [x] No claims of cause ("alcohol raises HDL" ❌, "is associated with" ✅).
- [x] Export as `reports/phase1.pdf`.
- Build: `google-chrome --headless --no-pdf-header-footer --print-to-pdf=reports/phase1.pdf reports/phase1.html`
- ✅ Done 2026-11-03. `pdftotext | grep` finds none of the words.

---

## Part F: READMEs and the project card (about 30 min)

### Step 32: `README.md` (project root)
- [x] Title and the question in 2 lines.
- [x] The folder layout.
- [x] How to run it: create `.venv` → `pip install -r requirements.txt` → download the data (see `data/README.md`) → run notebook 01, then 02.
- ✅ Done 2026-11-03.

### Step 33: `data/README.md`
- [x] Source link: https://wwwn.cdc.gov/nchs/nhanes/search/datapage.aspx?Cycle=2021-2023
- [x] The 3 files: `DEMO_L.xpt`, `ALQ_L.xpt`, `HDL_L.xpt`.
- [x] Download date: 2026-10-30.
- [x] Put them in `data/raw/`, then run notebook 01.
- [x] Expected row counts, so a reader can check the download.
- ✅ Done 2026-11-03.

### Step 34: `PROJECT_CARD.md`
- [x] Update it only if the question or the population changed in Step 30.
- [x] Question and population did not change. Added limitation 4: race (`RIDRETH3`) is not used (the Step 1 decision). ✅ Done 2026-11-03.

### Step 35: Commit
- [x] `git add -A && git commit -m "Add Phase 1 report and READMEs"`
- ✅ Done 2026-11-03.

---

## Part G: Hand in (about 20 min)

### Step 36: Fresh-run test
- [x] Delete `data/processed/phase1_clean.csv`.
- [x] Run notebook 01, then 02, from the top. Both must work.
- ✅ Done 2026-11-03. It found a stale kernel: notebook 01 had an old `nhanes.py` loaded, so the CSV had no `educ`. Restart the kernel after editing `src/`.

### Step 37: Tag and push
- [ ] If there is no GitHub remote yet: `git remote add origin <your repo url>`.
- [ ] `git tag phase-1`
- [ ] `git push origin main --tags`
- [ ] Open GitHub and check that the tag `phase-1` is there.

### Step 38: CW ZIP
- [ ] ZIP: `reports/phase1.pdf`, `src/`, `notebooks/`, `figures/`, `README.md`, `data/README.md`, `PROJECT_CARD.md`, `requirements.txt`.
- [ ] **Do not include** `data/raw/`, `data/processed/` or `.venv/`.
- [ ] Upload it to CW.

### Step 39: Defense prep (any time before the defense)
- [ ] Read `src/nhanes.py` line by line. Can you explain each line?
- [ ] Can you explain why we used a left merge, why we use the weights, and why the median fits HDL better?
