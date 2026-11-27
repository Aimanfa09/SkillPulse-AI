"""Shared helpers for the SkillPulse AI app: data loading, the skill finder, styling and small chart/card builders."""
import re
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).parent / "data"
TEAL = "#2BC4A0"
LABEL_COLOURS = {"Emerging": "#2BC4A0", "Stable": "#5B9CFF", "Declining": "#FF8A5B", "Not tracked": "#8C97A8"}
LABEL_POINTS = {"Emerging": 100, "Stable": 60, "Declining": 15}
YEARS = list(range(2011, 2027))


# ---------------------------------------------------------------- data
@st.cache_data
def load():
    trends = pd.read_csv(DATA / "skill_trends.csv").set_index("skill")
    share = pd.read_csv(DATA / "skill_year_share.csv", index_col=0)
    share.columns = share.columns.astype(int)
    preds = pd.read_csv(DATA / "rise_fall_predictions.csv").set_index("skill")
    reps = pd.read_csv(DATA / "replacements.csv")
    gap = pd.read_csv(DATA / "india_gap.csv").set_index("skill")
    so = pd.read_csv(DATA / "so_usage.csv")
    dictionary = pd.read_csv(DATA / "skill_dictionary.csv")
    rules = pd.read_csv(DATA / "skill_rules.csv")
    results = pd.read_csv(DATA / "model_results.csv")
    accuracy = pd.read_csv(DATA / "extractor_accuracy.csv")
    validation = pd.read_csv(DATA / "so_validation.csv", index_col=0)
    return dict(trends=trends, share=share, preds=preds, reps=reps, gap=gap, so=so, dictionary=dictionary,
                rules=rules, results=results, accuracy=accuracy, validation=validation)


@st.cache_resource
def skill_finder():
    """Same dictionary + context rules as the analysis notebooks."""
    d = load()
    alias_to_skill = {}
    for _, row in d["dictionary"].iterrows():
        if row["aliases"] != "(context rule)":
            for alias in row["aliases"].split("; "):
                alias_to_skill[alias] = row["skill"]
    rule_patterns = {row["skill"]: re.compile(row["pattern"]) for _, row in d["rules"].iterrows()}
    token = re.compile(r"[a-z0-9][a-z0-9+#.]*[a-z0-9+#]|[a-z0-9]")
    slashed = re.compile(r"[a-z0-9+#.]+/[a-z0-9+#.]+")

    def find(text):
        low = text.lower().replace(".net", " dotnet ")
        low = re.sub(r"(?<=[a-z0-9])\+(?=[a-z])", " ", low)
        tokens = token.findall(low)
        phrases = set(tokens)
        phrases |= {" ".join(tokens[i:i + 2]) for i in range(len(tokens) - 1)}
        phrases |= {" ".join(tokens[i:i + 3]) for i in range(len(tokens) - 2)}
        phrases.update(slashed.findall(low))
        found = {alias_to_skill[p] for p in phrases if p in alias_to_skill}
        found |= {s for s, p in rule_patterns.items() if p.search(text)}
        if "Ruby" in found and not re.search(r"\bruby\b(?!\s+on\s+rails)", low):
            found.discard("Ruby")
        return sorted(found)
    return find


# ---------------------------------------------------------------- plain-English helpers
def n(x):
    """A share written as a simple number out of 100: 21.3 -> '21', 0.4 -> 'under 1'."""
    if x is None or pd.isna(x):
        return "no data"
    if x < 1:
        return "under 1"
    return f"{x:.0f}" if x >= 10 else f"{x:.1f}".replace(".0", "")


def per100(x):
    return f"{n(x)} in 100"


# ---------------------------------------------------------------- skill facts
def status(skill):
    """Everything the app says about one skill, as a dict."""
    d = load()
    t, p = d["trends"], d["preds"]
    if skill not in t.index:
        return {"skill": skill, "label": "Not tracked", "category": category_of(skill), "prob": None, "share": latest_share(skill),
                "reason": "Too few job ads mention it to show a trend.", "verdict": "", "outlook": ""}
    row, pr = t.loc[skill], p.loc[skill] if skill in p.index else None
    prob = None if pr is None else float(pr["rise_probability"])
    return {"skill": skill, "label": row["label"], "category": row["category"], "prob": prob,
            "share": float(row["recent_share"]), "previous": float(row["previous_share"]), "peak_year": int(row["peak_year"]),
            "peak": float(row["peak_share"]), "reason": trend_reason(row), "outlook": outlook_reason(pr),
            "verdict": verdict(row["label"], prob)}


def category_of(skill):
    d = load()["dictionary"].set_index("skill")
    return d.loc[skill, "category"] if skill in d.index else "Unknown"


def latest_share(skill):
    s = load()["share"]
    return float(s.loc[skill, [2024, 2025, 2026]].mean()) if skill in s.index else 0.0


def trend_reason(row):
    """One short sentence about demand."""
    if row["label"] == "Declining" and str(row["reason"]).startswith("faded"):
        return f"Now {n(row['recent_share'])} in 100 companies ask for it (was {n(row['peak_share'])} in {int(row['peak_year'])})."
    return f"Now {n(row['recent_share'])} in 100 companies ask for it (was {n(row['previous_share'])})."


def outlook_reason(pr):
    return "" if pr is None else f"{float(pr['rise_probability']):.0%} chance it grows in 2027-28."


def verdict(label, prob):
    """Short action word for a skill."""
    prob = 0.5 if prob is None else prob
    if label == "Emerging":
        return "Great pick"
    if label == "Declining":
        return "Time to upgrade" if prob < 0.5 else "Fading slowly"
    return "Safe to keep" if prob >= 0.5 else "Keep, but watch it"


def freshness(skills):
    """0-100: half from the trend label, half from the chance of rising (tracked skills only)."""
    scores = []
    for s in skills:
        st_ = status(s)
        if st_["label"] in LABEL_POINTS:
            prob = st_["prob"] if st_["prob"] is not None else 0.5
            scores.append(0.5 * LABEL_POINTS[st_["label"]] + 0.5 * prob * 100)
    return round(sum(scores) / len(scores)) if scores else None


def replacements_for(skill):
    r = load()["reps"]
    return r[r["declining"] == skill].sort_values("rank")


def replacement_story(row):
    """Short evidence lines with real years and numbers."""
    d = load()
    s, t = d["share"], d["trends"]
    old, new = row["declining"], row["replacement"]
    lines = []
    if old in t.index and new in s.index:
        o = t.loc[old]
        fall = int(o["peak_year"])
        lines.append(f"{new}: {n(s.loc[new, fall])} in 100 in {fall}, now {n(s.loc[new, [2024, 2025, 2026]].mean())}.")
        took_off = next((y for y in YEARS if s.loc[new, y] >= 0.2 * s.loc[new].max()), None)
        if took_off is not None:
            lines.append(f"Took off in {took_off}.")
    return "<br>".join(lines)


def score_parts(row):
    """The three checks behind the match score, each on a 0-100 scale."""
    return {"Same job": round(row["context"] * 100), "Right timing": round(row["timing"] * 100), "Growth": round(row["growth"] * 100)}


# ---------------------------------------------------------------- look and feel
CSS = f"""
<style>
.block-container {{padding-top: 2.2rem; max-width: 1180px;}}
.stMarkdown p, .stMarkdown li {{font-size: 1.05rem;}}
.sp-hero h1 {{margin-bottom: .25rem; font-size: 2.6rem; color: #FFFFFF;}}
.sp-tag {{display: inline-block; background: rgba(43,196,160,.14); color: #5FE6C4; font-weight: 600; font-size: 1.15rem;
         padding: .35rem .9rem; border-radius: 8px; margin-bottom: .7rem; border: 1px solid rgba(43,196,160,.35);}}
.sp-card {{background: #182030; border: 1px solid #263147; border-left: 4px solid {TEAL};
          border-radius: 12px; padding: .95rem 1.1rem; margin-bottom: .75rem; line-height: 1.6;}}
.sp-card h4 {{margin: 0 0 .3rem 0; font-size: 1.2rem; color: #FFFFFF;}}
.sp-card .muted {{color: #A9B4C5; font-size: 1.02rem;}}
.sp-badge {{display: inline-block; padding: .1rem .55rem; border-radius: 999px; font-size: .82rem; font-weight: 700;
           color: #0F1420; margin-left: .45rem; vertical-align: middle;}}
.sp-metric {{background: #182030; border: 1px solid #263147; border-radius: 12px; padding: .85rem 1.1rem;}}
.sp-metric .v {{font-size: 1.9rem; font-weight: 800; color: {TEAL};}}
.sp-metric .l {{color: #A9B4C5; font-size: 1rem;}}
.sp-tip {{background: #15261F; border: 1px solid #22473A; border-radius: 12px; padding: .85rem 1.1rem; margin-bottom: .7rem;}}
.sp-tip .big {{font-size: 1.2rem; font-weight: 700; color: #FFFFFF;}}
.sp-tip .muted {{color: #B5C1D1; font-size: 1.02rem;}}
.sp-scale {{position: relative; height: 14px; border-radius: 7px; margin: .55rem 0 .3rem 0;
           background: linear-gradient(90deg, #7A3A24 0%, #7A3A24 40%, #3A4458 40%, #3A4458 70%, #1C6E5A 70%, #1C6E5A 100%);}}
.sp-scale .pin {{position: absolute; top: -6px; width: 6px; height: 26px; background: #FFFFFF; border-radius: 3px;}}
.sp-scale-labels {{display: flex; color: #A9B4C5; font-size: .92rem;}}
.sp-intro {{color: #B5C1D1; font-size: 1.08rem; margin: -.1rem 0 1rem 0; max-width: 900px; line-height: 1.6;}}
.sp-legend {{color: #A9B4C5; font-size: .95rem; margin: .1rem 0 .7rem 0;}}
.sp-legend b {{font-weight: 700;}}
.sp-card {{transition: transform .15s ease, border-color .15s ease;}}
.sp-card:hover {{transform: translateY(-2px); border-color: #35425C;}}
section[data-testid="stSidebar"] {{background: linear-gradient(180deg, #0D2B2B 0%, #10202C 55%, #121A28 100%);
                                    border-right: 1px solid #1E3B3B;}}
section[data-testid="stSidebar"] a span {{font-size: 1.02rem;}}
.sp-panel {{background: linear-gradient(135deg, rgba(43,196,160,.16) 0%, rgba(91,156,255,.10) 60%, rgba(24,32,48,.6) 100%);
           border: 1px solid #23415A; border-radius: 16px; padding: 1.6rem 1.8rem 1.3rem 1.8rem; margin-bottom: 1.2rem;}}
.sp-panel h1 {{font-size: 2.9rem; margin: 0 0 .5rem 0; color: #FFFFFF;}}
.sp-chip {{display: inline-block; background: #182030; border: 1px solid #263147; border-radius: 999px;
          padding: .3rem .8rem; margin: 0 .45rem .5rem 0; font-size: .98rem;}}
</style>
"""


def setup(title, subtitle, intro=None):
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(f"<div class='sp-hero'><h1>{title}</h1><div class='sp-tag'>{subtitle}</div></div>", unsafe_allow_html=True)
    if intro:
        st.markdown(f"<div class='sp-intro'>{intro}</div>", unsafe_allow_html=True)


def legend():
    """What the three labels mean, in one line."""
    st.markdown(f"<div class='sp-legend'><b style='color:{LABEL_COLOURS['Emerging']}'>Emerging</b>: more companies ask for it each year"
                f" &nbsp;·&nbsp; <b style='color:{LABEL_COLOURS['Stable']}'>Stable</b>: steady demand"
                f" &nbsp;·&nbsp; <b style='color:{LABEL_COLOURS['Declining']}'>Declining</b>: fewer companies ask for it</div>",
                unsafe_allow_html=True)


def note(text):
    """One-line description placed under a chart."""
    st.caption(text)


def badge(label):
    colour = LABEL_COLOURS.get(label, "#8A8F98")
    return f"<span class='sp-badge' style='background:{colour}'>{label}</span>"


def metric_row(items):
    cols = st.columns(len(items))
    for col, (label, value) in zip(cols, items):
        col.markdown(f"<div class='sp-metric'><div class='v'>{value}</div><div class='l'>{label}</div></div>",
                     unsafe_allow_html=True)


def skill_card(skill):
    s = status(skill)
    colour = LABEL_COLOURS.get(s["label"], "#8A8F98")
    st.markdown(f"<div class='sp-card' style='border-left-color:{colour}'><h4>{skill}{badge(s['label'])}"
                f"<span style='float:right;font-size:1rem;font-weight:700;color:{colour}'>{s['verdict']}</span></h4>"
                f"<div class='muted'>{s['reason']} {s['outlook']}</div></div>", unsafe_allow_html=True)


def freshness_scale(score, what="skill set"):
    """A simple 0-100 bar with three named zones."""
    zone, colour = (("Outdated", "#FF8A5B") if score < 40 else ("Mixed", "#A9B4C5") if score < 70 else ("Up to date", TEAL))
    st.markdown(f"<div style='color:#A9B4C5;font-size:1.05rem'>Freshness score</div>"
                f"<div style='font-size:2.8rem;font-weight:800;line-height:1.1'>{score}<span style='font-size:1.15rem;color:#A9B4C5'> / 100</span>"
                f" &nbsp;<span style='font-size:1.1rem;color:{colour}'>{zone}</span></div>"
                f"<div class='sp-scale'><div class='pin' style='left:calc({score}% - 3px)'></div></div>"
                f"<div class='sp-scale-labels'><span style='width:40%'>Outdated</span><span style='width:30%'>Mixed</span>"
                f"<span>Up to date</span></div>", unsafe_allow_html=True)


def style_fig(fig, height=420):
    fig.update_layout(template="plotly_dark", height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=-0.18, font=dict(size=16), title=""),
                      font=dict(size=16, color="#E8EDF4"), hoverlabel=dict(font_size=16))
    fig.update_xaxes(title_font=dict(size=16, color="#C3CCDA"), tickfont=dict(size=15, color="#C3CCDA"), gridcolor="#232C3D", zeroline=False)
    fig.update_yaxes(title_font=dict(size=16, color="#C3CCDA"), tickfont=dict(size=15, color="#C3CCDA"), gridcolor="#232C3D", zeroline=False)
    return fig


def add_labels(fig, df, x, y, text, xr, yr, width=1050, height=480, log_x=False, size=14, radius=None):
    """Put skill names next to their dots without overlapping each other (simple label repel)."""
    import math
    tx = (lambda v: math.log10(v)) if log_x else (lambda v: v)
    x0, x1 = tx(xr[0]), tx(xr[1])
    def to_px(r):
        return (tx(r[x]) - x0) / (x1 - x0) * width, (yr[1] - r[y]) / (yr[1] - yr[0]) * height

    placed = []                                                  # bubbles of named skills count as obstacles too
    for _, r in df.iterrows():
        cx, cy = to_px(r)
        rad = r[radius] if radius else 6
        placed.append((cx - rad, cy - rad, cx + rad, cy + rad))
    for _, r in df.iterrows():
        rad = r[radius] if radius else 6                       # bubble radius in pixels, so labels sit outside the bubble
        v = rad + 14
        tries = [(0, -v), (0, v), (1, 0), (-1, 0), (1, -v), (-1, -v), (1, v), (-1, v), (0, -v - 26), (0, v + 26), (1, -v - 26), (-1, -v - 26), (1, v + 26), (-1, v + 26),
                 (-1, -v - 52), (1, -v - 52), (-1, v + 52), (1, v + 52)]
        px_, py_ = to_px(r)
        w, h = len(r[text]) * size * 0.62 + 10, size + 8
        for side, dy in tries:
            dx = side * (w / 2 + rad + 10)
            box = (px_ + dx - w / 2, py_ + dy - h / 2, px_ + dx + w / 2, py_ + dy + h / 2)
            if all(box[2] < b[0] or box[0] > b[2] or box[3] < b[1] or box[1] > b[3] for b in placed):
                break
        placed.append(box)
        fig.add_annotation(x=tx(r[x]) if log_x else r[x], y=r[y], text=r[text], ax=dx, ay=dy, showarrow=True,
                           arrowhead=0, arrowwidth=1, arrowcolor="#6B7789", font=dict(size=size, color="#FFFFFF"),
                           bgcolor="rgba(15,20,32,0.88)", borderpad=2)
    return fig


def trend_chart(skills, title="", highlight=None):
    share = load()["share"]
    rows = [{"year": y, "skill": s, "share": share.loc[s, y]} for s in skills if s in share.index for y in YEARS]
    if not rows:
        return None
    palette = ["#5B9CFF", "#2BC4A0", "#B98CFF", "#FFD166", "#4CD3F5", "#FF6FB5", "#A8B3C4", "#FFFFFF"]
    if highlight:                                           # keep orange for the highlighted (old) skill only
        palette = ["#FF8A5B"] + palette
        skills = [highlight] + [s for s in skills if s != highlight]
        rows = [{"year": y, "skill": s, "share": share.loc[s, y]} for s in skills if s in share.index for y in YEARS]
    fig = px.line(pd.DataFrame(rows), x="year", y="share", color="skill", markers=True, title=title,
                  color_discrete_sequence=palette, labels={"share": "Companies asking for it (out of 100)", "year": "", "skill": ""})
    if highlight:
        fig.for_each_trace(lambda t: t.update(line=dict(dash="dot", width=4)) if t.name == highlight else ())
    fig.add_vrect(x0=2023.5, x1=2026.5, fillcolor=TEAL, opacity=0.09, line_width=0)
    return style_fig(fig)


def all_skills():
    return sorted(load()["dictionary"]["skill"].unique(), key=str.lower)


def tracked_skills():
    return sorted(load()["trends"].index, key=str.lower)
