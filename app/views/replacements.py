import pandas as pd
import streamlit as st

from common import badge, load, note, replacement_story, replacements_for, score_parts, setup, status, trend_chart

setup("Replacements", "When a skill fades, which newer skills take over?",
      "Technology keeps changing: jQuery gave way to React, CoffeeScript to TypeScript. Pick a fading skill to see "
      "which skills companies hire for instead, so you know what to learn next.")
d = load()
reps, trends = d["reps"], d["trends"]

mode = st.radio("Show", ["What replaced a fading skill", "What a rising skill replaced"], horizontal=True)

if mode.startswith("What replaced"):
    declining = sorted(reps["declining"].unique(), key=str.lower)
    no_rep = sorted(set(trends[(trends["label"] == "Declining") & ~trends["category"].isin(["Domain", "Other"])].index) - set(declining))
    skill = st.selectbox("Fading skill", declining, index=declining.index("jQuery") if "jQuery" in declining else 0)
    s = status(skill)
    st.markdown(f"**{skill}** {badge(s['label'])} &nbsp; {s['reason']}", unsafe_allow_html=True)
    rows = replacements_for(skill)

    cols = st.columns(len(rows))
    for col, (_, r) in zip(cols, rows.iterrows()):
        with col:
            st.markdown(
                f"<div class='sp-card'><h4>{int(r['rank'])}. {r['replacement']}{badge(r['replacement_label'])}</h4>"
                f"<div class='muted'>Match {r['score'] * 100:.0f}/100</div>"
                f"<div style='margin-top:.35rem;font-size:.92rem'>{replacement_story(r)}</div></div>", unsafe_allow_html=True)

    st.plotly_chart(trend_chart([skill] + rows["replacement"].tolist(), highlight=skill), width="stretch")
    note(f"Companies (out of 100) asking for each skill per year. {skill} is the dotted orange line: when it drops while "
         "another line rises, that skill is taking over its job.")

    with st.expander("How the match score works"):
        st.write(f"It averages three checks, each out of 100: does it do the same job as {skill} (used with the same tools), "
                 f"did it grow while {skill} fell, and how much did it grow. It found the right answer first for 12 of 17 "
                 "well-known changes, like jQuery to React.")
        parts = pd.DataFrame([{"skill": r["replacement"], **score_parts(r), "Match": round(r["score"] * 100)}
                              for _, r in rows.iterrows()])
        st.dataframe(parts, hide_index=True, width="stretch",
                     column_config={c: st.column_config.ProgressColumn(c, format="%d", min_value=0, max_value=100)
                                    for c in parts.columns if c != "skill"})
    if no_rep:
        st.caption("No clear replacement found for: " + ", ".join(no_rep))
else:
    rising = sorted(reps["replacement"].unique(), key=str.lower)
    skill = st.selectbox("Rising skill", rising, index=rising.index("TypeScript") if "TypeScript" in rising else 0)
    replaced = reps[(reps["replacement"] == skill)].sort_values(["rank", "score"], ascending=[True, False])
    first = replaced[replaced["rank"] == 1].sort_values("score", ascending=False)
    st.markdown(f"**{skill}** is the top replacement for **{len(first)}** fading skills.")
    if len(first):
        st.write(", ".join(first["declining"]))
        top = first["declining"].head(4).tolist()
        fig = trend_chart([skill] + top, highlight=skill)
        fig.for_each_trace(lambda t: t.update(line=dict(color="#2BC4A0")) if t.name == skill else ())
        st.plotly_chart(fig, width="stretch")
        note(f"Companies (out of 100) asking for each skill per year. {skill} is the dotted green line.")
