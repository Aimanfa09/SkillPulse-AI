import plotly.express as px
import streamlit as st

from common import LABEL_COLOURS, add_labels, legend, load, note, setup, skill_card, style_fig, tracked_skills, trend_chart

setup("Skill Radar", "Where every skill stands today and where it is heading.",
      "Use this map to spot skills worth betting on. Skills in the top-right are growing and likely to keep growing; "
      "skills in the bottom-left are fading. Hover over any bubble to see its name and numbers.")
legend()
d = load()
trends, preds = d["trends"], d["preds"]

cats = sorted(trends["category"].unique())
c1, c2 = st.columns([3, 1])
chosen_cats = c1.multiselect("Categories", cats, default=[], placeholder="All categories")
labels = c2.multiselect("Labels", ["Emerging", "Stable", "Declining"], default=[], placeholder="All labels")

radar = trends.join(preds[["rise_probability"]]).reset_index()
radar["growth %"] = (radar["relative_change"] * 100).clip(-100, 200)          # capped so a few new skills don't squash the rest
radar["chance it grows"] = radar["rise_probability"]
if chosen_cats:
    radar = radar[radar["category"].isin(chosen_cats)]
if labels:
    radar = radar[radar["label"].isin(labels)]

if radar.empty:
    st.info("No skills match these filters.")
else:
    fig = px.scatter(radar, x="growth %", y="chance it grows", color="label", size="recent_share", size_max=38,
                     hover_name="skill", color_discrete_map=LABEL_COLOURS,
                     hover_data={"category": True, "recent_share": ":.1f", "growth %": ":.0f", "chance it grows": ":.0%", "label": False},
                     labels={"growth %": "Growth in demand since 2021-23", "chance it grows": "Chance it grows in 2027-28",
                             "recent_share": "companies asking (of 100)", "label": ""})
    xr, yr = [-115, 235], [0, 1.05]
    fig.update_xaxes(range=xr, ticksuffix="%")
    fig.update_yaxes(range=yr, tickformat=".0%")
    fig.add_hline(y=0.5, line_dash="dot", line_color="#4A5568")
    fig.add_vline(x=0, line_dash="dot", line_color="#4A5568")
    named = radar.nlargest(10, "recent_share").copy()
    named["radius"] = 19 * (named["recent_share"] / radar["recent_share"].max()) ** 0.5   # bubble radius in pixels
    fig = add_labels(fig, named, "growth %", "chance it grows", "skill", xr, yr, radius="radius")
    st.plotly_chart(style_fig(fig, 540), width="stretch")
    note("Each bubble is a skill. Further right = demand grew more since 2021-23. Higher = more likely to keep growing. "
         "Bigger = more companies ask for it today.")

st.subheader("Look up skills")
default = [s for s in ["Python", "TypeScript", "Rust", "jQuery", "AI Agents"] if s in trends.index]
picked = st.multiselect("Pick up to 8 skills", tracked_skills(), default=default, max_selections=8)
if picked:
    st.plotly_chart(trend_chart(picked), width="stretch")
    note("How many in 100 hiring companies asked for each skill, year by year. A rising line means growing demand. "
         "The shaded part is the last three years (2026 = January to November).")
    cols = st.columns(2)
    for i, s in enumerate(picked):
        with cols[i % 2]:
            skill_card(s)
