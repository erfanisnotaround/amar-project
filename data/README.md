# NHANES data

CDC, National Center for Health Statistics. [NHANES, August 2021 to August 2023](https://wwwn.cdc.gov/nchs/nhanes/search/DataPage.aspx?Cycle=2021-2023). Downloaded 30 October 2026.

| File | Contents | Rows |
|---|---|---:|
| [`DEMO_L.xpt`](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/DEMO_L.htm) | Demographics and survey design | 11,933 |
| [`ALQ_L.xpt`](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/ALQ_L.htm) | Alcohol questionnaire | 6,337 |
| [`HDL_L.xpt`](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/HDL_L.htm) | HDL and blood-sample weights | 8,068 |

The links in the table open the codebooks. Download the XPT files from the survey page and save them under `data/raw/` using the names above. The raw and processed files stay out of Git.

After [setting up Python](../README.md), run `notebooks/01_data_prep.ipynb`. It joins the three files by `SEQN`, converts refusals and unknown responses to missing values and fills skips only when an earlier answer establishes no drinking in the past year. It then selects examined adults aged 20 or older with both HDL and a usable drinking frequency.

`data/processed/phase1_clean.csv` should contain 4,776 distinct IDs. The counts at successive steps are 11,933, 7,809, 6,064, 5,498 and 4,776. Run `notebooks/02_descriptive.ipynb` to reproduce the Phase 1 tables and plots.
