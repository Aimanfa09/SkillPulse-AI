import pandas as pd
import streamlit as st

from common import badge, legend, freshness, freshness_scale, load, n, replacements_for, setup, skill_finder, status

setup("Job ad checker", "Paste a job ad to see which skills it asks for and how current they are.",
      "Paste any job description or try a sample. We pick out the skills, flag the outdated ones and suggest "
      "current alternatives. Useful for job seekers and for anyone writing a job ad.")
preds = load()["preds"]

SAMPLES = {
    "Full stack engineer (mixed stack)":
        "Senior Full Stack Engineer | Remote (US/EU) | Full-time\nWe're looking for an engineer to work on our web platform. "
        "Our stack: jQuery, PHP and MySQL on the backend, with some newer services in Node.js and React. You'll deploy to AWS "
        "with Jenkins. Experience with CoffeeScript or Backbone.js is a plus. Bonus: interest in LLMs and AI agents.",
    "PHP web developer (older stack)":
        "Web Developer (PHP) - Bangalore\nWe maintain a large e-commerce site built with PHP, CodeIgniter and MySQL. The front end "
        "uses jQuery and Bootstrap. You will write AJAX calls, fix bugs in our Perl scripts and deploy with Jenkins on our own "
        "Linux servers. Knowledge of SVN and Flash is a plus.",
    "AI engineer (modern stack)":
        "AI Engineer - Remote (India)\nBuild LLM-powered products with Python, FastAPI and PyTorch. You will design AI agents, "
        "work with RAG pipelines on PostgreSQL, ship the front end in Next.js and TypeScript with Tailwind CSS, and deploy on "
        "Kubernetes and AWS using Terraform and GitHub Actions.",
    "Data analyst":
        "Data Analyst - Hyderabad\nStrong SQL and Excel. Build dashboards in Tableau or Power BI. Python (pandas) for cleaning "
        "data. Experience with Snowflake or Databricks and Apache Spark is a bonus. Hadoop experience welcome.",
    "Backend engineer (Go)":
        "Backend Engineer - Pune\nBuild Go (Golang) and C++ services and Node.js + Express APIs. CI/CD with GitLab, Docker and "
        "Kubernetes. Some work on a legacy Ruby on Rails app. Kafka and Redis experience preferred.",
    "Mobile app developer":
        "Mobile Developer - Chennai\nBuild our Android and iOS apps in Kotlin and Swift. Help maintain older Objective-C code and "
        "move new screens to Flutter. Work with Firebase, GraphQL and REST APIs, and write tests.",
}

if "jd" not in st.session_state:
    st.session_state.jd = ""


def load_sample():
    if st.session_state.sample:
        st.session_state.jd = SAMPLES[st.session_state.sample]


c1, c2 = st.columns([4, 1])
c1.selectbox("Try a sample ad", list(SAMPLES), index=None, key="sample", on_change=load_sample, placeholder="Choose a sample…")
c2.write("")
if c2.button("Clear", width="stretch"):
    st.session_state.jd = ""
text = st.text_area("Job ad", key="jd", height=170, placeholder="Paste the job ad here…")

if not text.strip():
    st.stop()

found = skill_finder()(text)
if not found:
    st.warning("No tech skills found in this text.")
    st.stop()

rows = pd.DataFrame([status(s) for s in found])
score = freshness(found)
old = rows[rows["label"] == "Declining"]

c1, c2 = st.columns(2)
with c1:
    if score is not None:
        freshness_scale(score, "job ad")
with c2:
    st.markdown(f"**{len(found)} skills found**")
    legend()
    st.markdown(" ".join(f"<span style='display:inline-block;margin:0 .8rem .45rem 0'>{s}{badge(l)}</span>"
                        for s, l in zip(rows["skill"], rows["label"])), unsafe_allow_html=True)

st.subheader("Suggestions")
if len(old):
    tips = []
    for s in old["skill"]:
        reps = replacements_for(s)
        alt = ", ".join(reps["replacement"].head(2)) if len(reps) else "no clear replacement"
        tips.append({"outdated skill": s, "companies asking now": f"{n(status(s)['share'])} in 100", "use instead": alt})
    st.dataframe(pd.DataFrame(tips), hide_index=True, width="stretch")
else:
    st.success("No outdated skills: this ad looks current.")

cats = set(rows["category"]) - {"Domain", "Other"}            # suggest tools, not fields of work
hot = preds[preds["category"].isin(cats) & (preds["rise_probability"] >= 0.6) & ~preds.index.isin(found)]
hot = hot.sort_values("rise_probability", ascending=False).head(5)
if len(hot):
    st.markdown("**Growing skills the ad could add:** " + ", ".join(hot.index))
