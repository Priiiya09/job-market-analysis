-- ============================================================
-- Job Market Analysis — SQL Queries
-- Dataset: 35K+ job listings across 100+ countries
-- ============================================================

-- 1. Top 10 job roles by posting volume
SELECT
    job_title_short,
    COUNT(*) AS total_postings,
    ROUND(AVG(salary_year_avg), 0) AS avg_salary_usd
FROM job_listings
WHERE salary_year_avg IS NOT NULL
GROUP BY job_title_short
ORDER BY total_postings DESC
LIMIT 10;

-- 2. Top 15 countries by job demand
SELECT
    job_country,
    COUNT(*) AS total_postings,
    ROUND(AVG(salary_year_avg), 0) AS avg_salary_usd
FROM job_listings
GROUP BY job_country
ORDER BY total_postings DESC
LIMIT 15;

-- 3. Remote vs on-site salary comparison
SELECT
    job_work_from_home AS is_remote,
    COUNT(*) AS total_postings,
    ROUND(AVG(salary_year_avg), 0) AS avg_salary,
    ROUND(MIN(salary_year_avg), 0) AS min_salary,
    ROUND(MAX(salary_year_avg), 0) AS max_salary
FROM job_listings
WHERE salary_year_avg IS NOT NULL
GROUP BY job_work_from_home;

-- 4. Monthly job posting trend
SELECT
    DATE_FORMAT(job_posted_date, '%Y-%m') AS month,
    COUNT(*) AS postings
FROM job_listings
WHERE job_posted_date IS NOT NULL
GROUP BY month
ORDER BY month;

-- 5. Salary percentiles by role
SELECT
    job_title_short,
    COUNT(*) AS count,
    ROUND(AVG(salary_year_avg), 0) AS avg_salary,
    ROUND(MIN(salary_year_avg), 0) AS min_salary,
    ROUND(MAX(salary_year_avg), 0) AS max_salary
FROM job_listings
WHERE salary_year_avg IS NOT NULL
GROUP BY job_title_short
HAVING count >= 100
ORDER BY avg_salary DESC;

-- 6. Top skills by frequency (if skills stored in separate table)
SELECT
    skill_name,
    COUNT(*) AS frequency,
    ROUND(AVG(j.salary_year_avg), 0) AS avg_salary
FROM job_skills js
JOIN job_listings j ON js.job_id = j.job_id
WHERE j.salary_year_avg IS NOT NULL
GROUP BY skill_name
ORDER BY frequency DESC
LIMIT 25;

-- 7. Skill-to-salary correlation (top paying skills)
SELECT
    skill_name,
    COUNT(*) AS frequency,
    ROUND(AVG(j.salary_year_avg), 0) AS avg_salary
FROM job_skills js
JOIN job_listings j ON js.job_id = j.job_id
WHERE j.salary_year_avg IS NOT NULL
GROUP BY skill_name
HAVING frequency >= 50
ORDER BY avg_salary DESC
LIMIT 20;

-- 8. Upskilling insight: roles with best salary-to-demand ratio
SELECT
    job_title_short,
    COUNT(*) AS demand,
    ROUND(AVG(salary_year_avg), 0) AS avg_salary,
    ROUND(AVG(salary_year_avg) / COUNT(*), 2) AS salary_per_demand_unit
FROM job_listings
WHERE salary_year_avg IS NOT NULL
GROUP BY job_title_short
HAVING demand >= 50
ORDER BY salary_per_demand_unit DESC
LIMIT 10;
