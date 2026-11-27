# SkillPulse AI

See which skills are rising, fading, and what's replacing them.

## Run on your laptop
```
pip install -r requirements.txt
cd app
streamlit run streamlit_app.py
```
The app opens at http://localhost:8501.

## Pages
- Skill Relevance Radar: every tracked skill by growth and chance of rising
- Top movers: biggest risers, fallers, and skills likely to rise in 2027-28
- Replacements: what took over from a fading skill
- My skills check: freshness score and upgrade paths for your skills
- Job description checker: paste a job ad, see dated skills and better options
- India gap: employer trends vs Indian developer usage
- About the data: method, accuracy and limits

## Data
`data/` holds the small CSV outputs of notebooks 02-08 (about 250 KB). No API keys are used by the app.
