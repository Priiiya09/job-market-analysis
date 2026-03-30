"""
Data-Driven Job Market Analysis
Analyses 35K+ job listings to identify in-demand skills, salary trends,
and role demand across 100+ countries.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine, text
import warnings
warnings.filterwarnings("ignore")

# ── CONFIG ──────────────────────────────────────────────────────────────────
DB_URL = "sqlite:///data/jobs.db"  # Replace with your MySQL URL if needed
DATA_PATH = "data/job_listings.csv"

# ── LOAD DATA ────────────────────────────────────────────────────────────────
def load_data(path=DATA_PATH):
    """Load and clean raw job listings CSV."""
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    df.drop_duplicates(inplace=True)
    df["salary_year_avg"] = pd.to_numeric(df.get("salary_year_avg", np.nan), errors="coerce")
    df["job_posted_date"] = pd.to_datetime(df.get("job_posted_date", pd.NaT), errors="coerce")
    print(f"Loaded {len(df):,} job listings from {df['job_country'].nunique()} countries.")
    return df


# ── SQL ANALYTICS ────────────────────────────────────────────────────────────
def run_sql_analysis(df):
    """Push dataframe to SQLite and run analytical SQL queries."""
    engine = create_engine(DB_URL)
    df.to_sql("job_listings", engine, if_exists="replace", index=False)

    queries = {
        "top_10_roles": """
            SELECT job_title_short, COUNT(*) AS total_postings,
                   ROUND(AVG(salary_year_avg), 0) AS avg_salary
            FROM job_listings
            WHERE salary_year_avg IS NOT NULL
            GROUP BY job_title_short
            ORDER BY total_postings DESC
            LIMIT 10
        """,
        "top_countries": """
            SELECT job_country, COUNT(*) AS postings
            FROM job_listings
            GROUP BY job_country
            ORDER BY postings DESC
            LIMIT 15
        """,
        "salary_by_experience": """
            SELECT job_schedule_type,
                   ROUND(AVG(salary_year_avg), 0) AS avg_salary,
                   COUNT(*) AS count
            FROM job_listings
            WHERE salary_year_avg IS NOT NULL
            GROUP BY job_schedule_type
            ORDER BY avg_salary DESC
        """,
        "remote_vs_onsite": """
            SELECT job_work_from_home,
                   COUNT(*) AS count,
                   ROUND(AVG(salary_year_avg), 0) AS avg_salary
            FROM job_listings
            WHERE salary_year_avg IS NOT NULL
            GROUP BY job_work_from_home
        """,
    }

    results = {}
    with engine.connect() as conn:
        for name, q in queries.items():
            results[name] = pd.read_sql(text(q), conn)
            print(f"\n── {name.upper()} ──")
            print(results[name].to_string(index=False))

    return results


# ── SKILL FREQUENCY ANALYSIS ─────────────────────────────────────────────────
def analyse_skills(df):
    """Extract and rank skills by frequency and associated salary."""
    skill_cols = [c for c in df.columns if c.startswith("job_skills")]
    if not skill_cols:
        # Fallback: parse a comma-separated 'skills' column if present
        if "skills" not in df.columns:
            print("No skill columns found — skipping skill analysis.")
            return pd.DataFrame()
        df["skills_list"] = df["skills"].str.split(",")
    else:
        df["skills_list"] = df[skill_cols].apply(
            lambda row: [s for s in row if pd.notna(s)], axis=1
        )

    skill_rows = []
    for _, row in df.iterrows():
        for skill in row.get("skills_list", []):
            skill_rows.append({"skill": skill.strip().lower(), "salary": row.get("salary_year_avg", np.nan)})

    skill_df = pd.DataFrame(skill_rows)
    summary = (
        skill_df.groupby("skill")
        .agg(frequency=("skill", "count"), avg_salary=("salary", "mean"))
        .reset_index()
        .sort_values("frequency", ascending=False)
    )
    print("\n── TOP 20 SKILLS BY FREQUENCY ──")
    print(summary.head(20).to_string(index=False))
    return summary


# ── VISUALISATIONS ───────────────────────────────────────────────────────────
def plot_results(results, skill_summary):
    sns.set_theme(style="whitegrid", palette="muted")
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle("Job Market Analysis Dashboard", fontsize=18, fontweight="bold", y=1.01)

    # 1. Top roles by postings
    if "top_10_roles" in results:
        df_r = results["top_10_roles"]
        axes[0, 0].barh(df_r["job_title_short"], df_r["total_postings"], color="#6366f1")
        axes[0, 0].set_title("Top 10 Roles by Job Postings")
        axes[0, 0].set_xlabel("Number of Postings")

    # 2. Avg salary by role
    if "top_10_roles" in results:
        df_r = results["top_10_roles"].dropna(subset=["avg_salary"])
        axes[0, 1].barh(df_r["job_title_short"], df_r["avg_salary"], color="#10b981")
        axes[0, 1].set_title("Average Salary by Role (USD/year)")
        axes[0, 1].set_xlabel("Average Salary")

    # 3. Top countries
    if "top_countries" in results:
        df_c = results["top_countries"].head(10)
        axes[1, 0].bar(df_c["job_country"], df_c["postings"], color="#f59e0b")
        axes[1, 0].set_title("Top 10 Countries by Job Postings")
        axes[1, 0].tick_params(axis="x", rotation=45)

    # 4. Top skills by frequency
    if not skill_summary.empty:
        top_skills = skill_summary.head(15)
        axes[1, 1].barh(top_skills["skill"][::-1], top_skills["frequency"][::-1], color="#ef4444")
        axes[1, 1].set_title("Top 15 In-Demand Skills")
        axes[1, 1].set_xlabel("Frequency")

    plt.tight_layout()
    plt.savefig("dashboard/job_market_analysis.png", dpi=150, bbox_inches="tight")
    print("\nChart saved to dashboard/job_market_analysis.png")
    plt.show()


# ── SALARY-SKILL CORRELATION ─────────────────────────────────────────────────
def skill_salary_correlation(skill_summary, top_n=20):
    """Show which skills command the highest salaries."""
    df = skill_summary.dropna(subset=["avg_salary"]).head(top_n * 3)
    df = df[df["frequency"] >= 50]  # filter rare skills
    top = df.nlargest(top_n, "avg_salary")
    print("\n── TOP SKILLS BY AVERAGE SALARY ──")
    print(top[["skill", "frequency", "avg_salary"]].to_string(index=False))

    plt.figure(figsize=(10, 6))
    plt.barh(top["skill"][::-1], top["avg_salary"][::-1], color="#8b5cf6")
    plt.title("Top Skills by Average Associated Salary")
    plt.xlabel("Average Salary (USD/year)")
    plt.tight_layout()
    plt.savefig("dashboard/skill_salary_correlation.png", dpi=150, bbox_inches="tight")
    print("Chart saved to dashboard/skill_salary_correlation.png")
    plt.show()


# ── MAIN ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    df = load_data()
    results = run_sql_analysis(df)
    skill_summary = analyse_skills(df)
    plot_results(results, skill_summary)
    skill_salary_correlation(skill_summary)
    print("\nAnalysis complete!")
