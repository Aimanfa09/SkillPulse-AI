import streamlit as st

from common import load, metric_row, setup

setup("About the data", "Where the numbers come from and how far to trust them.")
d = load()

metric_row([("job ads", "85,235"), ("years", "2011-2026"), ("skills tracked", "140"), ("developers surveyed", "455,000")])
st.write("")
st.markdown("""
**How it works**
1. We collected every Hacker News "Who is hiring?" job ad from 2011 to 2026 and counted each company once per year.
2. We found the skills in each ad using a skill list and a few rules for tricky names like Go or R.
3. For each skill and year we counted how many in 100 hiring companies asked for it, and labelled it Emerging, Stable or Declining.
4. A prediction model (XGBoost) estimates the chance that demand grows in 2027-28.
5. Stack Overflow developer surveys (2017-2025) were used to check the trends and to compare India with the rest of the world.
""")
c1, c2 = st.columns(2)
with c1:
    st.markdown("**How well the skill finder works**")
    st.dataframe(d["accuracy"][["sample", "precision", "recall", "F1"]], hide_index=True, width="stretch")
with c2:
    st.markdown("**How well the prediction model works**")
    res = d["results"][d["results"]["model"].str.contains("tuned|Persistence|Majority")]
    st.dataframe(res[["model", "F1 (rise)", "ROC-AUC"]].fillna("–"), hide_index=True, width="stretch")
st.markdown("""
**Limits**
- The ads come mostly from tech companies and startups in the US and Europe.
- Basic skills like Git or SQL are often expected but not written in ads.
- Predictions are signals, not promises. 2026 covers January to November.
- The India page compares what developers use, not what Indian employers ask for.
""")
st.caption("Data: Hacker News hiring posts (Hugging Face, brusic) · ESCO (European Commission) · Stack Overflow Developer Survey · "
           "Indeed Hiring Lab · LinkedIn job postings (Kaggle, arshkon).")
