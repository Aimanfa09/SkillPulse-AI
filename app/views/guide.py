import streamlit as st

from common import LABEL_COLOURS, setup

setup("How to read this", "A one-minute guide to the numbers in SkillPulse.")
st.markdown(f"""
**"21 in 100 companies"**: out of every 100 companies hiring that year, 21 asked for the skill in their job ad.
This is how we measure demand.

**Labels**, from comparing 2021-23 with 2024-26:
- <span style='color:{LABEL_COLOURS["Emerging"]};font-weight:600'>Emerging</span>: more and more companies ask for it
- <span style='color:{LABEL_COLOURS["Stable"]};font-weight:600'>Stable</span>: demand is steady
- <span style='color:{LABEL_COLOURS["Declining"]};font-weight:600'>Declining</span>: fewer companies ask for it

**Chance it grows**: our model's estimate that demand will grow in 2027-28. Above 50% means more likely up than down.

**Freshness score (0-100)**: how current a set of skills is. Under 40 is outdated, 70 and above is up to date.

**Replacement**: a newer skill in the same area that grew while an old skill faded.
""", unsafe_allow_html=True)
st.caption("The job ads come from Hacker News \"Who is hiring?\" posts, mostly tech companies in the US and Europe.")
