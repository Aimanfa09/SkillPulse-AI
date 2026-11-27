import plotly.express as px
import streamlit as st

from common import LABEL_COLOURS, legend, load, note, setup, style_fig

setup("Top movers", "The skills gaining and losing the most demand.",
      "Compare 2021-23 with 2024-26 to see which skills companies now want more, which they want less, "
      "and which our model expects to grow next.")
d = load()
trends, preds = d["trends"], d["preds"]

cats = sorted(trends["category"].unique())
chosen = st.multiselect("Categories", cats, default=[], placeholder="All categories")
t = trends[trends["category"].isin(chosen)] if chosen else trends
p = preds[preds["category"].isin(chosen)] if chosen else preds

tab1, tab2, tab3 = st.tabs(["Rising now", "Falling", "Likely to grow in 2027-28"])

with tab1:
    em = t[t["label"] == "Emerging"].sort_values("absolute_change", ascending=False).reset_index()
    em["growth %"] = em["relative_change"] * 100
    if em.empty:
        st.info("No Emerging skills in these categories.")
    else:
        fig = px.bar(em, x="absolute_change", y="skill", orientation="h", color_discrete_sequence=[LABEL_COLOURS["Emerging"]],
                     labels={"absolute_change": "Extra companies asking (out of 100)", "skill": "",
                             "previous_share": "2021-23 (out of 100)", "recent_share": "2024-26 (out of 100)"},
                     hover_data={"previous_share": ":.1f", "recent_share": ":.1f"})
        fig.update_yaxes(autorange="reversed")
        fig.update_traces(texttemplate="+%{x:.1f}", textposition="outside", cliponaxis=False)
        st.plotly_chart(style_fig(fig, 80 + 30 * len(em)), width="stretch")
        note("Extra companies (out of 100) asking for each skill in 2024-26 compared with 2021-23.")
        st.dataframe(em[["skill", "category", "previous_share", "recent_share", "growth %"]]
                     .rename(columns={"previous_share": "2021-23 (out of 100)", "recent_share": "2024-26 (out of 100)", "growth %": "growth"}),
                     hide_index=True, width="stretch",
                     column_config={"growth": st.column_config.NumberColumn(format="+%.0f%%"),
                                    "2021-23 (out of 100)": st.column_config.NumberColumn(format="%.1f"),
                                    "2024-26 (out of 100)": st.column_config.NumberColumn(format="%.1f")})

with tab2:
    dec = t[t["label"] == "Declining"].copy()
    falling = dec[dec["reason"].str.startswith("fell")].sort_values("absolute_change").reset_index()
    faded = dec[dec["reason"].str.startswith("faded")].sort_values("peak_share", ascending=False).reset_index()
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Falling now** (biggest drops since 2021-23)")
        if falling.empty:
            st.info("None in these categories.")
        else:
            top = falling.head(15)
            fig = px.bar(top, x="absolute_change", y="skill", orientation="h", color_discrete_sequence=[LABEL_COLOURS["Declining"]],
                         labels={"absolute_change": "Fewer companies asking (out of 100)", "skill": ""})
            fig.update_yaxes(autorange="reversed")
            fig.update_traces(texttemplate="%{x:.1f}", textposition="outside", cliponaxis=False)
            st.plotly_chart(style_fig(fig, 80 + 30 * len(top)), width="stretch")
            note("Fewer companies (out of 100) asking for it in 2024-26 than in 2021-23.")
    with c2:
        st.markdown("**Faded earlier** (far below their peak)")
        if faded.empty:
            st.info("None in these categories.")
        else:
            st.dataframe(faded[["skill", "peak_year", "peak_share", "recent_share"]].head(20)
                         .rename(columns={"peak_year": "peak year", "peak_share": "at peak (out of 100)", "recent_share": "now (out of 100)"}),
                         hide_index=True, width="stretch",
                         column_config={"at peak (out of 100)": st.column_config.NumberColumn(format="%.1f"),
                                        "now (out of 100)": st.column_config.NumberColumn(format="%.1f")})

with tab3:
    likely = p.sort_values("rise_probability", ascending=False).reset_index().head(25)
    fig = px.bar(likely, x="rise_probability", y="skill", orientation="h", color="day3_label", color_discrete_map=LABEL_COLOURS,
                 labels={"rise_probability": "Chance it grows in 2027-28", "skill": "", "day3_label": ""})
    fig.update_yaxes(autorange="reversed")
    fig.add_vline(x=0.5, line_dash="dot", line_color="#4A5568")
    fig.update_xaxes(tickformat=".0%", range=[0, 1.08])
    fig.update_traces(texttemplate="%{x:.0%}", textposition="outside", cliponaxis=False)
    st.plotly_chart(style_fig(fig, 60 + 26 * len(likely)), width="stretch")
    note("Our model's chance that demand grows in 2027-28. Past the dotted line = more likely up than down.")
    stable_up = p[(p["day3_label"] == "Stable") & (p["rise_probability"] >= 0.5)].sort_values("rise_probability", ascending=False)
    if len(stable_up):
        st.markdown("**Steady skills likely to grow again:** " + ", ".join(stable_up.index[:12]))
