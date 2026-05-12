# RawMind Analytics

A personal data analytics workspace I've been building to make sense of messy real-world datasets. Started this after getting tired of switching between 5 different tools with no structure — now everything lives here.

---

## What's inside

This repo covers the full analytics pipeline from raw data to final report:

- **SQL** — queries I actually use for data extraction and transformation
- **Python** — cleaning, analysis, and automation scripts (Pandas + NumPy heavy)
- **Excel** — templates for stakeholder-friendly reporting
- **Power BI** — `.pbix` files and DAX snippets for dashboards

---

## Folder structure

```
RawMind-Analytics/
│
├── data/
│   ├── raw/              # Original, untouched source files
│   ├── processed/        # Cleaned and transformed data
│   └── exports/          # Final output files (CSV, Excel)
│
├── notebooks/            # Jupyter notebooks for EDA and analysis
├── sql/                  # SQL scripts (queries, views, procedures)
├── excel_templates/      # Excel files with formulas and pivot tables
├── powerbi/              # Power BI reports and DAX measures
├── scripts/              # Standalone Python scripts
├── reports/              # PDF/HTML output reports
└── docs/                 # Notes, data dictionaries, process docs
```

---

## Stack

| Tool | Purpose |
|------|---------|
| Python 3.11 | Core analysis language |
| Pandas | Data manipulation |
| NumPy | Numerical computation |
| SQL (PostgreSQL / SQLite) | Data querying |
| Excel | Quick reporting & sharing |
| Power BI | Interactive dashboards |
| Jupyter | Exploratory analysis |

---

## Getting started

```bash
git clone https://github.com/yourusername/RawMind-Analytics.git
cd RawMind-Analytics
pip install -r requirements.txt
jupyter notebook
```

---

## Requirements

```
pandas>=2.0
numpy>=1.24
openpyxl>=3.1
sqlalchemy>=2.0
matplotlib>=3.7
seaborn>=0.12
jupyter>=1.0
```

---

## Notes

I update this regularly as I work through new datasets. Some notebooks are rough — that's intentional. This is a working repo, not a polished portfolio piece.

If something looks broken or you have suggestions, open an issue.
