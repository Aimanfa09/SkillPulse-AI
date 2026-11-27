import pandas as pd
import streamlit as st

from common import LABEL_COLOURS, TEAL, all_skills, legend, freshness, freshness_scale, load, n, replacements_for, setup, skill_card, status

setup("My skills check", "How current are your skills, and what should you learn next?",
      "Add the skills you know. We score how current they are from 0 to 100, show how demand for each one is changing, "
      "and suggest what to replace or learn next.")
preds = load()["preds"]

mine = st.multiselect("Your skills", all_skills(), default=["JavaScript", "jQuery", "PHP", "MySQL", "React"],
                      placeholder="Type to search, e.g. Python")
if not mine:
    st.info("Add your skills to check them.")
    st.stop()

score = freshness(mine)
rows = [status(s) for s in mine]
table = pd.DataFrame(rows)

# ---- score and a quick count
c1, c2 = st.columns([3, 2])
with c1:
    if score is None:
        st.info("These skills are too rare in job ads to give a score.")
    else:
        freshness_scale(score)
with c2:
    counts = table["label"].value_counts()
    for label, word in [("Emerging", "growing"), ("Stable", "steady"), ("Declining", "fading"), ("Not tracked", "too rare to judge")]:
        if label in counts:
            colour = LABEL_COLOURS.get(label, "#8A8F98")
            st.markdown(f"<span style='color:{colour};font-weight:700'>{counts[label]} {word}</span>: "
                        f"{', '.join(table.loc[table['label'] == label, 'skill'])}", unsafe_allow_html=True)

# ---- suggestions
st.subheader("Suggestions")
tips, suggested = [], set()
for r in rows:
    if r["label"] == "Declining":
        options = [x for x in replacements_for(r["skill"])["replacement"] if x not in mine and x not in suggested]
        if options:
            new = options[0]
            suggested.add(new)
            tips.append(f"<div class='sp-tip'><div class='big'>Replace {r['skill']} with <span style='color:{TEAL}'>{new}</span></div>"
                        f"<div class='muted'>{r['skill']}: {n(r['share'])} in 100 companies. {new}: {n(status(new)['share'])} in 100.</div></div>")
cats = {r["category"] for r in rows} - {"Domain", "Other"}       # suggest tools, not fields of work
learn = preds[(preds["category"].isin(cats)) & (preds["rise_probability"] >= 0.6) & ~preds.index.isin(mine)]
for skill, r in learn.sort_values("rise_probability", ascending=False).head(3).iterrows():
    if skill not in suggested:
        tips.append(f"<div class='sp-tip'><div class='big'>Learn <span style='color:{TEAL}'>{skill}</span></div>"
                    f"<div class='muted'>Growing in {r['category']}: {r['rise_probability']:.0%} chance it grows in 2027-28.</div></div>")
if tips:
    cols = st.columns(2)
    for i, t in enumerate(tips[:6]):
        cols[i % 2].markdown(t, unsafe_allow_html=True)
else:
    st.success("Your skills look current.")

# ---- each skill
st.subheader("Your skills")
legend()
order = {"Declining": 0, "Stable": 1, "Emerging": 2, "Not tracked": 3}
cols = st.columns(2)
for i, s in enumerate(sorted(mine, key=lambda x: order.get(status(x)["label"], 4))):
    with cols[i % 2]:
        skill_card(s)
with st.expander("How the freshness score works"):
    st.write("Each skill gets points for its label (growing 100, steady 60, fading 15), averaged with its chance of growing "
             "(for example 80% = 80 points). Your score is the average over your skills.")
