# SkillPulse AI: app test pack

Start the app (terminal):
```
cd "C:\Users\Aiman Fathima\SkillPulse\app"
py -3.12 -m streamlit run streamlit_app.py
```
Open http://localhost:8501. Tick each box as you go. If a result is different from "Expect", take a screenshot.

---

## 0. Home (opening page)
- [ ] Shows the title, a one-line intro and 6 page cards; each Open link goes to the right page

## 1. Skill Radar
- [ ] A one-line description sits under each chart; skill names on the chart don't overlap
- [ ] Hover a dot: shows the skill name, growth and chance of rising
- [ ] Categories = **Frontend** only: only frontend dots remain
- [ ] Labels = **Emerging** only: only green dots remain
- [ ] Clear all categories: a message appears instead of an empty chart (no red error)
- [ ] Look up skills: add **Hadoop** and **Kubernetes**. Expect a line for each and a card for each (Hadoop = Declining, Kubernetes = Stable)

## 2. Top movers
- [ ] Rising now: **AI** is the top bar, followed by **LLMs** and **AI Agents**
- [ ] Falling tab: shows two lists, falling now and already faded
- [ ] Likely to rise in 2027-28: a table with chance of rising
- [ ] Change the category filter: all three tabs update

## 3. Replacements
Mode "What replaced a fading skill". Try each skill below:

| Pick | Expect top 3 |
|---|---|
| jQuery | React, Next.js, Tailwind CSS |
| Angular | React, Next.js, Tailwind CSS |
| CoffeeScript | TypeScript, Go, Rust |
| Perl | TypeScript, Go, Rust |
| Heroku | Kubernetes, Terraform, Google Cloud |
| Hadoop | LLMs, Machine Learning, PyTorch (odd, see note below) |

- [ ] Under the chart, a grey line lists skills with no clear replacement: **RSpec, Selenium, TDD**
- [ ] Each card shows the match out of 100, the replacement's numbers and the year it took off; the chart shows the old skill as a dotted orange line
- [ ] Switch to "What a rising skill is replacing" and pick **TypeScript**. Expect it to be the #1 replacement for 18 declining skills, including PHP, Perl, CoffeeScript, Java and JavaScript
- [ ] Open "How the match score works": the explanation is shown

Note: Hadoop → LLMs and Jenkins → Terraform are real outputs of the method, not bugs. These are "same field, and grew while the old skill fell" matches, not true one-for-one swaps. Mention them in the viva as a known limit.

## 4. My skills check
Clear the default skills and enter each set:

| Skill set | Expect score (about) | Expect |
|---|---|---|
| PHP, jQuery, MySQL | **18** (Outdated) | all three fading; "Suggestions" shows a different replacement for each |
| Python, TypeScript, React, PostgreSQL, Docker, AWS | **58** (Mixed) | all steady; moves are "Learn …" suggestions only |
| Python, PyTorch, LLMs, AI Agents, FastAPI | **83** (Future-ready) | mostly rising fast |
| (your own skills) | – | check that it makes sense to you |

- [ ] Remove all skills: a message appears, no red error

## 5. Job ad checker
- [ ] "Try a sample ad" has 6 samples; each one fills the box and shows results

Paste each ad below into the box. Clear the box between ads.

**Ad A (old stack)**
```
Web Developer (PHP) - Bangalore
We maintain a large e-commerce site built with PHP, CodeIgniter and MySQL. The front end uses jQuery and Bootstrap. You will write AJAX calls, fix bugs in our Perl scripts and deploy with Jenkins on our own Linux servers. Knowledge of SVN and Flash is a plus.
```
Expect: **8 skills**, freshness about **23**, **7 declining** (AJAX, Bootstrap, Jenkins, MySQL, PHP, Perl, jQuery), a Suggested updates table.

**Ad B (modern stack)**
```
AI Engineer - Remote (India)
Build LLM-powered products with Python, FastAPI and PyTorch. You will design AI agents, work with RAG pipelines on PostgreSQL, ship the front end in Next.js and TypeScript with Tailwind CSS, and deploy on Kubernetes and AWS using Terraform and GitHub Actions.
```
Expect: **15 skills**, freshness about **72**, only **1 declining** (HTML/CSS, picked up from "Tailwind CSS").

**Ad C (data analyst)**
```
Data Analyst - Hyderabad
Strong SQL and Excel. Build dashboards in Tableau or Power BI. Python (pandas) for cleaning data, some R is fine. Experience with Snowflake or Databricks and Apache Spark is a bonus. Hadoop experience welcome.
```
Expect: **9 skills**, freshness about **54**, 1 declining (**Hadoop**). Note: Excel and "R" are not counted (R is only found with clear context like "R programming").

**Ad D (no tech skills)**
```
We are looking for a friendly, hard-working person with good communication skills who can join immediately and work in shifts.
```
Expect: a warning that no skills were found. No red error.

**Ad E (tricky words)**
```
Backend engineer: Go (Golang) and C++ services, Node.js + Express APIs, CI/CD with GitLab. We are a go-getter team; C-level executives review the roadmap. Ruby on Rails legacy app.
```
Expect: **6 skills**: Go, C++, Node.js, Express, CI/CD, Ruby on Rails. "go-getter" must NOT count as Go, "C-level" must NOT count as C, and Ruby on Rails must not also add Ruby.

- [ ] Also paste one real job ad from LinkedIn or Naukri and check the skills it finds

## 6. India gap
- [ ] Three cards: Learn next (8), India on track (11), At risk (10)
- [ ] Pick **Rust**: Learn next. India 6.2% vs rest of world 12.9%
- [ ] Pick **Java**: At risk. India 38.0% vs 29.8%
- [ ] Pick **Angular**: At risk. India 25.0% vs 18.3%
- [ ] Pick **Python**: India on track (46.1% vs 47.7%)
- [ ] Open "Full table": 70 rows

## 7. About the data
- [ ] Shows 85,235 job ads, the accuracy table (F1 0.957) and the model table (XGBoost 0.731 ROC-AUC)

## 8. General
- [ ] Every page in the sidebar opens, including "How to read this"
- [ ] Make the browser window narrow (or open on your phone): pages still readable
- [ ] Refresh the page (F5): the app comes back
- [ ] No red error box anywhere

---

# After testing: put it online

## Step 1 · Create the GitHub repo (browser)
1. Go to github.com → **+** (top right) → **New repository**
2. Name: `SkillPulse-AI` · Public · do **not** tick "Add a README" (we already have one) → **Create repository**
3. Keep the page open. You need the link it shows, like `https://github.com/<your-username>/SkillPulse-AI.git`

## Step 2 · Upload the project (terminal)
Do not drag the folder into the GitHub website: the website ignores `.gitignore` and would upload `.env` and the raw data. Use these commands:
```
cd "C:\Users\Aiman Fathima\SkillPulse"
git --version
```
If that says git is not recognised, install it from git-scm.com (all default options), close and reopen the terminal, then continue.

First time using git on this laptop only:
```
git config --global user.name "Your Name"
git config --global user.email "the-email-you-use-on-github"
```
Then:
```
git init
git add .
git status
```
**Stop and check the list:** `.env` and `data/` must NOT appear. If they do, do not continue. Send a screenshot instead.
```
git commit -m "SkillPulse AI capstone project"
git branch -M main
git remote add origin https://github.com/<your-username>/SkillPulse-AI.git
git push -u origin main
```
A browser window will ask you to sign in to GitHub the first time. Refresh the repo page. You should see app, charts, daily_reports, notebooks, outputs and README.md.

## Step 3 · Deploy on Streamlit Community Cloud (browser)
1. Go to share.streamlit.io and sign in with GitHub
2. **Create app** → **Deploy a public app from GitHub**
3. Repository: `<your-username>/SkillPulse-AI` · Branch: `main` · Main file path: `app/streamlit_app.py`
4. App URL: choose something like `skillpulse-ai`
5. **Advanced settings** → Python version **3.12** (no secrets needed: the app uses no API key)
6. **Deploy**. The first start takes 2–5 minutes. Send me the link when it opens.

## Step 4 · Before the presentation
A free Streamlit app goes to sleep after several hours with no visitors. Open the link 5 minutes before you present and click "Yes, get this app back up" if you see it.
