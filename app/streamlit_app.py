import streamlit as st

st.set_page_config(page_title="SkillPulse AI", page_icon=":material/monitoring:", layout="wide")

pages = [
    st.Page("views/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("views/radar.py", title="Skill Radar", icon=":material/radar:"),
    st.Page("views/movers.py", title="Top movers", icon=":material/trending_up:"),
    st.Page("views/replacements.py", title="Replacements", icon=":material/swap_horiz:"),
    st.Page("views/my_skills.py", title="My skills check", icon=":material/person_check:"),
    st.Page("views/jd_checker.py", title="Job ad checker", icon=":material/description:"),
    st.Page("views/india_gap.py", title="India gap", icon=":material/public:"),
    st.Page("views/guide.py", title="How to read this", icon=":material/help:"),
    st.Page("views/about.py", title="About the data", icon=":material/info:"),
]
with st.sidebar:
    st.markdown("### SkillPulse AI")
    st.caption("See which skills are rising, fading, and what's replacing them.")
nav = st.navigation(pages)
nav.run()
