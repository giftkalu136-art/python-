# Delta Harvest Sales Data Pipeline

An automated cleaning and consolidation pipeline for daily warehouse sales exports, built for **Delta Harvest Distributors Ltd**.

## Background

Delta Harvest is an FMCG distributor based in Asaba, Delta State. It supplies supermarkets, mini-marts and open-market retailers (about 150 outlets) across Delta, Edo and Anambra states from three regional warehouses: **Asaba, Benin and Onitsha**.

Before this project, reporting worked like this:

- Each warehouse exported a daily sales/inventory CSV from its POS system.
- Every Monday an analyst copy-pasted all files into one workbook, cleaned them by hand and rebuilt a Power BI report. This took 1-2 days, so management saw data that was 3-4 days old.
- Manual handling caused duplicated rows, mismatched SKU codes between warehouses, and inconsistent region labels (`Asaba`, `asaba `, `ASB`).

**Goal:** cut the reporting cycle from days to minutes, remove manual errors, and feed a Power BI dashboard that refreshes each morning (sales performance, stock levels and stockout risk by warehouse and product).

## What this project does

The script `project.py` (exported from `project.ipynb`) performs the cleaning and consolidation step:

1. Scans `data/raw/` for warehouse sales CSVs.
2. Skips files already listed in `PROCESSED_FILES.TXT`, so each file is only handled once.
3. Cleans each new file:
   - standardises column names (lower case, trimmed, spaces become `_`)
   - drops rows with missing values
   - normalises `warehouse_region`, `product_name` and `category` to title case
   - repairs `sku_code` into a consistent `XXX_NNN` shape
   - parses mixed date formats (e.g. `30-May-2026`) into a proper `date` column
4. Writes the cleaned batch to `data/cleaned/`.
5. Appends the batch to the master dataset, removes duplicate rows, and saves `data/combined/MASTER_DATA.CSV`.
6. Records processed file names and writes a timestamped log to `data/logs/`.

`MASTER_DATA.CSV` is the single clean table that Power BI should connect to.

## Project structure

```
project/
├── project.py              # Pipeline script (exported from the notebook)
├── project.ipynb           # Notebook version, with example output
├── PROCESSED_FILES.TXT     # Names of raw files already ingested
├── Project_Brief.docx      # Business brief
└── data/                   # Created automatically on first run
    ├── raw/                # Drop daily warehouse CSV exports here
    ├── cleaned/            # Cleaned output of each run
    ├── combined/
    │   └── MASTER_DATA.CSV # Consolidated dataset for Power BI
    └── logs/               # pipepline_YYYY-MM-DD.log
```

## Requirements

- Python 3.9+
- pandas

```bash
pip install pandas
```

## Usage

1. Place the warehouse CSV exports in `data/raw/`.
2. Run the pipeline from the project folder (paths are relative to the current working directory):

   ```bash
   python project.py
   ```

   or open `project.ipynb` and run all cells.
3. Point Power BI at `data/combined/MASTER_DATA.CSV` and refresh.

Expected raw columns include `date`, `warehouse_region`, `sku_code`, `product_name`, `category` and `qty_sold`.

## Sample run

The first run in the notebook processed the May-June 2026 exports for the three warehouses, removed rows with missing values, dropped 9 duplicate rows, and produced a master dataset of **309 records**.

## Roadmap

Delivered so far: cleaning and consolidation of warehouse sales CSVs.

Still to do from the brief:

- Ingest supplier delivery records from the procurement workbook.
- Add stock-level and stockout-risk metrics.
- Schedule the pipeline to run each morning (e.g. Windows Task Scheduler or cron).
- Build the Power BI dashboard with automatic daily refresh.
- Map region aliases such as `ASB` to the canonical warehouse names.

## Known issues

These are bugs in the current script worth fixing before relying on it for scheduled runs:

| Area | Problem | Fix |
|---|---|---|
| Processed-file tracking | The set is loaded as `processed_files` but the `else` branch and later code use `processed_file`, so the variable is undefined when `PROCESSED_FILES.TXT` is missing. Also, `new_files` compares `Path` objects to plain strings, so nothing is ever filtered out. | Use one name consistently and compare `file.name` to the set. |
| Newline character | Logs and `PROCESSED_FILES.TXT` are written with `'/n'` instead of `'\n'`, so everything ends up on one line (this is why the processed list is a single line). | Replace `'/n'` with `'\n'`. |
| Output file name | `f'cleaned_data_(today).csv'` is missing the braces, so every run overwrites a file literally named `cleaned_data_(today).csv`. | Use `f'cleaned_data_{today}.csv'`. |
| Unused read | The "create table" step reads `all_files` (not `new_files`) and the result is never used. | Remove it or loop over `new_files`. |
| SKU casing | `.str.title()` turns `sku_014` into `Sku_014`, while the comment says upper case. | Use `.str.upper()`. |
| Region labels | Only title-casing is applied, so aliases like `ASB` are not resolved. | Add an alias mapping. |
| Empty runs | `pd.concat(cleaned_data)` raises an error when there are no new files. | Exit early if `new_files` is empty. |
| Inconsistent raw file names | Some files are named `warehouse_asaba_sales.csv_2026-06-01.csv` (extra `.csv`). | Standardise export naming at the source. |
| Onitsha coverage | No Onitsha files for 1-7 June appear in the processed list. | Confirm whether the exports are missing. |
| Master file extension | The file is saved as `MASTER_DATA.CSV` (upper-case extension). | Harmless on Windows, but a lower-case name is safer on Linux. |

## Author

Built as a data engineering project for Delta Harvest Distributors Ltd.
