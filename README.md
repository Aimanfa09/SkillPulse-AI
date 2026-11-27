# SkillPulse AI

See which skills are rising, fading, and what's replacing them.

SkillPulse AI tracks 140 tech skills across 85,235 Hacker News "Who is hiring?" job ads (2011-2026), labels each skill Emerging, Stable or Declining, predicts which skills will keep rising in 2027-28, finds what replaced fading skills, and compares employer trends with what Indian developers use (Stack Overflow surveys 2017-2025).

## Project layout
| Folder | What is in it |
|---|---|
| `notebooks/` | The full analysis, in order: 00 setup → 01 cleaning → 02 EDA → 03 skill extraction → 04a/04b accuracy check → 05 trends → 06 rise/fall model → 07/07a replacements → 08 Stack Overflow and India |
| `outputs/` | Tables produced by the notebooks (skill trends, predictions, replacements, India gap...) |
| `charts/` | Every chart saved by the notebooks |
| `daily_reports/` | Day-by-day PDF reports explaining every step and decision |
| `app/` | The Streamlit web app |

## Run the app
```
cd app
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Rerun the notebooks
The raw data is not in this repo (too large). Download it into `data/`:
- Hacker News hiring posts: Hugging Face dataset `brusic/hacker-news-who-is-hiring-posts` → `data/hn/hiring.parquet`
- ESCO v1.2.1 classification (English, CSV), European Commission → `data/esco/`
- Stack Overflow Developer Survey 2017-2025 → `data/StackOverflow/so_<year>.csv`
- Indeed Hiring Lab job postings by sector (US) → `data/Indeed/`
- LinkedIn Job Postings 2023-24 (Kaggle, arshkon) → `data/Linkedin/archive/`

Notebook 04a needs a Gemini API key in a `.env` file (`GEMINI_API_KEY=...`). The `.env` file is never uploaded.
