import numpy as np
import plotly.express as px
import streamlit as st

from common import TEAL, add_labels, load, note, replacements_for, setup, style_fig

setup("India gap", "Are Indian developers using the skills employers are moving towards?",
      "We compare what employers ask for in job ads with what Indian developers say they use in Stack Overflow surveys "
      "(2023-25), next to developers in the rest of the world.")
d = load()
gap, so = d["gap"].reset_index(), d["so"]

GROUPS = {"Learn next": "Growing with employers, but Indian developers use it less.",
          "India on track": "Growing with employers, and India keeps up.",
          "At risk": "Fading with employers, but Indian developers use it more."}
COLOURS = {"Learn next": TEAL, "India on track": "#8FE3CB", "At risk": "#FF8A5B", "Fading everywhere": "#FFC2A6", "Steady core": "#8C97A8"}

cols = st.columns(3)
for col, g in zip(cols, GROUPS):
    part = gap[gap["group"] == g].sort_values("ratio")
    col.markdown(f"<div class='sp-card' style='border-left-color:{COLOURS[g]}'><h4>{g} ({len(part)})</h4>"
                 f"<div class='muted'>{GROUPS[g]}</div><div style='margin-top:.35rem'>{', '.join(part['skill'])}</div></div>",
                 unsafe_allow_html=True)

plot = gap.copy()
plot["chance it grows"] = plot["rise_probability"].fillna(0.5)
fig = px.scatter(plot, x="ratio", y="chance it grows", color="group", color_discrete_map=COLOURS, hover_name="skill",
                 log_x=True, hover_data={"india_%": ":.1f", "rest_%": ":.1f", "ratio": ":.2f", "group": False},
                 labels={"ratio": "Use in India compared with the rest of the world", "chance it grows": "Chance employer demand grows",
                         "group": "", "india_%": "India (%)", "rest_%": "rest of world (%)"})
fig.update_traces(marker=dict(size=10))
xr, yr = [0.37, 2.3], [-0.03, 1.03]
fig.update_xaxes(range=[np.log10(xr[0]), np.log10(xr[1])], tickvals=[0.5, 0.75, 1, 1.5, 2], ticktext=["half", "¾", "same", "1.5×", "2×"])
fig.update_yaxes(range=yr, tickformat=".0%")
fig.add_vline(x=1, line_dash="dot", line_color="#4A5568")
fig.add_hline(y=0.5, line_dash="dot", line_color="#4A5568")
fig = add_labels(fig, plot[plot["group"].isin(["Learn next", "At risk"])], "ratio", "chance it grows", "skill", xr, yr, log_x=True, size=12)
st.plotly_chart(style_fig(fig, 500), width="stretch")
note("Left = used less in India, right = used more. Higher = employers likely to want it more. Top-left is worth learning.")

st.subheader("Compare one skill")
options = sorted(gap["skill"], key=str.lower)
skill = st.selectbox("Skill", options, index=options.index("Rust") if "Rust" in options else 0)
row = gap[gap["skill"] == skill].iloc[0]
st.markdown(f"**{skill}** ({row['group']}): used by {row['india_%']:.0f} in 100 developers in India "
            f"vs {row['rest_%']:.0f} in 100 elsewhere.")
lines = so[(so["skill"] == skill) & (so["group"] != "All")]
fig = px.line(lines, x="year", y="share", color="group", markers=True, color_discrete_map={"India": "#FF8A5B", "Rest of world": TEAL},
              labels={"share": "Developers using it (of 100)", "year": "", "group": ""})
st.plotly_chart(style_fig(fig, 340), width="stretch")
note("From Stack Overflow developer surveys, professional developers only.")
if row["group"] == "At risk":
    reps = replacements_for(skill)
    if len(reps):
        st.info(f"Employers are moving away from {skill}. Common replacements: {', '.join(reps['replacement'])}.")
