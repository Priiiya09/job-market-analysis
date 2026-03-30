# Data-Driven Job Market Analysis

Analysed 35K+ job listings across 100+ countries to surface in-demand skills, salary trends, and role demand using Python, SQL, and Power BI.

## Features
- SQL queries across 35K+ job listings to identify top roles, salary bands, and country-wise demand
- Skill frequency analysis mapping 1,000+ job postings to salary correlations
- Matplotlib & Seaborn visualizations for trends and insights
- Exportable charts ready for Power BI dashboard integration

## Tech Stack
- **Languages:** Python, SQL
- **Libraries:** Pandas, NumPy, Matplotlib, Seaborn, SQLAlchemy
- **Database:** SQLite (swappable with MySQL)
- **BI Tool:** Power BI (dashboard file in `/dashboard`)

## Project Structure
```
job-market-analysis/
├── data/               # Raw CSV job listings (add your dataset here)
├── scripts/
│   └── analysis.py     # Main analysis script
├── sql/
│   └── queries.sql     # All SQL queries used
├── dashboard/          # Output charts + Power BI file
├── notebooks/          # Jupyter notebooks (optional exploration)
└── README.md
```

## Getting Started

```bash
pip install pandas numpy matplotlib seaborn sqlalchemy
```

Add your dataset as `data/job_listings.csv` then:

```bash
python scripts/analysis.py
```

## Dataset
This project uses the [Luke Barousse SQL Course Dataset](https://huggingface.co/datasets/lukebarousse/data_jobs) — a publicly available dataset of 35K+ real job postings. Download and place as `data/job_listings.csv`.

## Key Insights Generated
- Top 10 roles by posting volume and average salary
- Top 15 countries by job demand
- Top 25 in-demand skills by frequency
- Top 20 skills by average associated salary
- Remote vs on-site salary comparison
- Monthly job posting trends
