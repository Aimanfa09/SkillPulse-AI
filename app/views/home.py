import streamlit as st

from common import CSS, LABEL_COLOURS, TEAL, load, metric_row, n

st.markdown(CSS, unsafe_allow_html=True)
trends = load()["trends"]

st.markdown("<div class='sp-panel'><h1>SkillPulse AI</h1>"
            "<div class='sp-tag'>See which skills are rising, fading, and what's replacing them.</div>"
            "<div style='font-size:1.3rem;font-weight:600;color:#FFFFFF;margin-top:.2rem'>Spend your learning time on skills that last.</div>"
            "<div style='color:#B5C1D1;font-size:1.05rem;margin-top:.6rem'>We read 85,235 tech job ads from 2011 to 2026 and tracked "
            "how often companies ask for 140 skills.</div></div>", unsafe_allow_html=True)

metric_row([("job ads read", "85,235"), ("skills tracked", len(trends)),
            ("growing", int((trends["label"] == "Emerging").sum())), ("fading", int((trends["label"] == "Declining").sum()))])
st.write("")

st.subheader("Choose what you want to check")
PAGES = [
    ("views/my_skills.py", ":material/person_check:", "My skills check", "See how current your skills are and what to learn next."),
    ("views/jd_checker.py", ":material/description:", "Job ad checker", "Paste a job ad and spot outdated skills."),
    ("views/replacements.py", ":material/swap_horiz:", "Replacements", "See which new skills took over from old ones."),
    ("views/radar.py", ":material/radar:", "Skill Radar", "All 140 skills on one map."),
    ("views/movers.py", ":material/trending_up:", "Top movers", "The biggest risers and fallers."),
    ("views/india_gap.py", ":material/public:", "India gap", "Indian developers vs global demand."),
]
for row in range(0, len(PAGES), 3):
    cols = st.columns(3)
    for col, (path, icon, title, text) in zip(cols, PAGES[row:row + 3]):
        with col:
            with st.container(border=True, height=150):
                st.markdown(f"<div style='font-size:1.2rem;font-weight:700'>{title}</div>"
                            f"<div style='color:#A9B4C5;min-height:2.8rem'>{text}</div>", unsafe_allow_html=True)
                st.page_link(path, label="Open", icon=icon)

st.subheader("Right now in tech hiring")
up = trends[trends["label"] == "Emerging"].sort_values("absolute_change", ascending=False).head(5)
down = trends[(trends["label"] == "Declining") & trends["reason"].str.startswith("fell")].sort_values("absolute_change").head(5)
c1, c2 = st.columns(2)
with c1:
    st.markdown(f"<div style='color:{LABEL_COLOURS['Emerging']};font-weight:700;margin-bottom:.4rem'>Growing the most</div>"
                + "".join(f"<span class='sp-chip'>{s} &nbsp;<span style='color:{TEAL}'>{n(r['previous_share'])} → {n(r['recent_share'])}</span></span>"
                          for s, r in up.iterrows()), unsafe_allow_html=True)
with c2:
    st.markdown(f"<div style='color:{LABEL_COLOURS['Declining']};font-weight:700;margin-bottom:.4rem'>Dropping the most</div>"
                + "".join(f"<span class='sp-chip'>{s} &nbsp;<span style='color:{LABEL_COLOURS['Declining']}'>{n(r['previous_share'])} → {n(r['recent_share'])}</span></span>"
                          for s, r in down.iterrows()), unsafe_allow_html=True)
st.caption("Companies (out of 100) asking for the skill, 2021-23 → 2024-26. New here? See \"How to read this\" in the menu.")
