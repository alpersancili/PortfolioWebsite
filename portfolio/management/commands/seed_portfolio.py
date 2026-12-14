"""Idempotent seed: safe to run any number of times. Updates seeded rows, never duplicates them."""

from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from portfolio import models as m

PROFILE = {
    "full_name": "Alper Sancılı",
    "headline": "Industrial Engineer · Planning, Data & Operations",
    "tagline": "I build AI-powered solutions — websites, mobile apps, Excel models, dashboards, "
               "SQL analyses, automations and data science projects.",
    "short_intro": "Industrial engineer who turns data into decisions. I combine engineering thinking with AI tools "
                   "to deliver end-to-end projects: from Excel and SQL analysis and dashboards to AI "
                   "automations, data science models, and live web and mobile apps.",
    "bio": "Industrial Engineering graduate (B.Sc. 2024) with a year as an Engineering Lieutenant in the Turkish "
           "Naval Forces, planning support operations across supply, maintenance and logistics and keeping "
           "inventory audit-ready. Trained in production planning, operations research, simulation and cost "
           "analysis, and works in Excel, Python and SQL. Has built three live web products and a timed trivia "
           "game end to end, and trained reinforcement-learning agents during an Erasmus+ internship "
           "in Italy.",
    "email": "alpervssn@gmail.com",
    "phone": "+90 542 795 33 57",
    "location": "Antalya, Türkiye",
    "meta_description": "Alper Sancılı — Industrial Engineer. Websites, mobile apps, Excel, dashboards, SQL, "
                        "AI automation and data science projects.",
    "ai_content_title": "AI content creation",
    "ai_content_description": "Alongside my engineering work, I run an AI content account where I create and "
                              "publish AI-generated videos using automated workflows.",
}

# (group, platform, url). Rows whose URL is still "TODO" are skipped.
SOCIAL = [
    ("personal", "linkedin", "https://www.linkedin.com/in/alpersancili"),
    ("personal", "github", "https://github.com/alpersancili"),
    ("personal", "instagram", "https://www.instagram.com/alpersancili/"),
    ("personal", "youtube", "https://www.youtube.com/@alpersancili"),
    ("personal", "upwork", "https://www.upwork.com/freelancers/~0166dc8cb18e909036"),
    ("personal", "bionluk", "https://bionluk.com/alpersancili"),
    ("ai_content", "instagram", "https://www.instagram.com/fortysecondwonder/"),
    ("ai_content", "youtube", "https://www.youtube.com/@FortySecondWonder"),
]

CATEGORIES = ["Excel", "SQL", "Dashboards", "AI Automation", "Website", "Mobile App", "Data & ML"]

EXPERIENCE = [
    ("Engineering Lieutenant, Support Services", "Turkish Naval Forces Command", "Türkiye",
     date(2025, 8, 1), date(2026, 8, 1),
     ["Planned and scheduled support operations across supply, maintenance and logistics needs",
      "Managed inventory and stock control, keeping materials accurate and audit-ready",
      "Led teams to organise unit activities and events on schedule"]),
    ("Reinforcement Learning Intern (Erasmus+)", "UNIMORE", "Modena, Italy", date(2024, 9, 1), date(2025, 3, 1),
     ["Developed, trained and evaluated reinforcement learning agents in Python for sequential decision-making",
      "Designed experiments, tuned hyperparameters and presented results to the team"]),
    ("Logistics Intern", "Uzer Makina", "Türkiye", date(2023, 7, 1), date(2023, 8, 1),
     ["Coordinated international shipments with suppliers, customers and freight forwarders"]),
]

EDUCATION = [
    ("B.Sc. Industrial Engineering", "Balıkesir University", "2019", "2024",
     "Thesis: computer-vision software that detects surface defects in metal products. Relevant coursework: "
     "Operations Research, System Simulation, Production Planning, Cost Analysis."),
    ("Erasmus+ Exchange, Management", "EKA University of Applied Sciences, Riga", "Feb 2023", "Jul 2023", ""),
]

CERTS = [
    ("Deep Learning with Keras", "BTK Akademi", 2025),
    ("Prompt Engineering", "Udemy", 2025),
    ("Machine Learning with Python", "BTK Akademi", 2024),
    ("LangChain, RAG, LLM", "Udemy", 2024),
]

LANGUAGES = [("Turkish", "Native"), ("English", "B2, professional working"), ("German", "A1, learning")]

SKILLS = [
    ("Data analysis", "Excel, Python (pandas, NumPy, scikit-learn), SQL, Matplotlib, Seaborn"),
    ("Operations", "Inventory and production planning, Process improvement, Cost analysis"),
    ("Methods", "Forecasting, Regression, Clustering, Optimisation, Simulation, Reinforcement learning"),
    ("Product building", "Django, DRF, PostgreSQL, Vue 3, HTML/CSS/JS, Docker, Git, Claude Code"),
]

PROJECTS = [
    {"title": "RapidQuiz — timed trivia game", "slug": "rapidquiz", "date": date(2026, 1, 1), "featured": True,
     "summary": "Timed trivia game with server-side scoring, 5 categories and an all-time leaderboard.",
     "categories": ["Website"], "tools": ["Django REST Framework", "Vue 3", "PostgreSQL", "Docker"],
     "overview": "- Designed the game loop: 5-second questions, 5 categories, each round draws 20 questions at random "
                 "from a 25-question pool, plus an all-time leaderboard.\n"
                 "- Timing is measured and scores are computed on the server so results cannot be faked; rate "
                 "limiting, automated tests and API docs.\n- Native iPhone and Android apps use the same API."},
    {"title": "Peakform — fitness platform", "slug": "peakform", "date": date(2026, 1, 1), "featured": True,
     "summary": "Gamified fitness platform with AI food logging and an AI coach. Live, 305 automated tests.",
     "categories": ["Website"], "tools": ["Django", "PostgreSQL", "AI integration"],
     "github": "https://github.com/alpersancili/Peakform",
     "overview": "- Built solo end to end, with XP levels, streaks, badges and skill-progression trees to keep users "
                 "coming back.\n- AI food logging and an AI coach grounded in each user's data; 305 automated tests."},
    {"title": "Undecided — social polling web app", "slug": "undecided", "date": date(2026, 1, 1), "featured": True,
     "summary": "Live polling app with guest and member voting, reactions, EN/TR interface and PWA install.",
     "categories": ["Website"], "tools": ["Django", "PostgreSQL", "Vercel"],
     "overview": "- Live-updating results, guest and member voting, reactions and comments, EN/TR interface, "
                 "installable as a PWA."},
    {"title": "Flappy Bird reinforcement learning agent", "slug": "flappy-bird-rl-agent", "date": date(2025, 1, 1),
     "summary": "Deep Q-Learning agent (Double and Dueling DQN) trained to play Flappy Bird.",
     "categories": ["Data & ML"], "tools": ["PyTorch", "Gymnasium"],
     "github": "https://github.com/alpersancili/Deep-Q-Learning-Agents-with-PyTorch-Gymnasium",
     "overview": "- Trained a Deep Q-Learning agent (Double and Dueling DQN, experience replay) and tracked rewards "
                 "and exploration in real time."},
    {"title": "Metal surface defect detection (B.Sc. thesis)", "slug": "metal-surface-defect-detection",
     "date": date(2024, 6, 1),
     "summary": "Computer-vision software that detects surface defects in metal products.",
     "categories": ["Data & ML"], "tools": ["Python", "Computer vision"],
     "overview": "Computer-vision software that detects surface defects in metal products."},
    {"title": "Excel stock, sales and cost tracker", "slug": "excel-stock-sales-tracker", "date": date(2026, 12, 3),
     "summary": "Sample Excel workbook for a small business: stock alerts, sales records and a profit summary.",
     "categories": ["Excel"], "tools": ["Excel", "Python", "openpyxl"],
     "github": "https://github.com/alpersancili/excel-stock-sales-sample",
     "overview": "- Products sheet: price, cost and stock inputs, gross margin, and a reorder alert when stock falls "
                 "below the minimum.\n"
                 "- Sales sheet: 120 sample sales; category, revenue, cost and profit fill in with INDEX/MATCH.\n"
                 "- Summary sheet: SUMIFS totals by category and month, gross margin, reorder count and a monthly "
                 "revenue and profit chart.\n"
                 "- All data is made up for the sample. The workbook is in Turkish. Built with Claude Code."},
    {"title": "RapidQuiz mobile apps for iPhone and Android", "slug": "rapidquiz-mobile-apps", "date": date(2026, 12, 2),
     "summary": "Native SwiftUI and Jetpack Compose versions of the RapidQuiz trivia game.",
     "categories": ["Mobile App"], "tools": ["Swift", "SwiftUI", "Kotlin", "Jetpack Compose"],
     "overview": "- Two native apps with the same screens as the web game: home, quiz, result and leaderboard.\n"
                 "- iPhone: Swift 6 and SwiftUI, with no third-party packages. Android: Kotlin and Jetpack Compose.\n"
                 "- Scoring and timing stay on the server, so the app never knows the right answer early.\n"
                 "- Both have automated tests. Built with Claude Code."},
    {"title": "Data-quality audit before model training", "slug": "data-quality-audit", "date": date(2026, 12, 1),
     "summary": "Finds missing values, duplicates, source bias and wrong labels before a model is trained.",
     "categories": ["Data & ML"], "tools": ["Python", "pandas", "scikit-learn"],
     "github": "https://github.com/alpersancili/data-quality-audit",
     "overview": "- Known problems were added to the Wisconsin Breast Cancer dataset on purpose, so each check can be "
                 "measured.\n"
                 "- Found all 10 exact duplicates and all 8 near-duplicate groups.\n"
                 "- Flagged 25 rows as likely wrong labels; 20 were real (80% precision, 91% recall).\n"
                 "- Fixing those labels did not raise accuracy here, and the notebook explains why. "
                 "Built with Claude Code."},
    {"title": "Warehouse robot with reinforcement learning", "slug": "warehouse-robot-rl", "date": date(2025, 5, 29),
     "summary": "A simulated robot learns short routes to a target in a warehouse grid.",
     "categories": ["Data & ML"], "tools": ["Python", "Gymnasium"],
     "github": "https://github.com/alpersancili/Warehouse-Robot-Reinforcement-Learning-Project",
     "overview": "- Custom Gymnasium environment: a robot moves on a warehouse grid to reach a target.\n"
                 "- Trained with Q-learning; the code can also train an A2C agent with Stable-Baselines3.\n"
                 "- Learning project, made by following Johnny Code's YouTube tutorial series."},
    {"title": "YouTube transcript summarizer", "slug": "youtube-transcript-summarizer", "date": date(2025, 3, 21),
     "summary": "Web app that pulls a YouTube transcript and summarizes or translates it with Gemini.",
     "categories": ["AI Automation"], "tools": ["Python", "Gradio", "Gemini API"],
     "github": "https://github.com/alpersancili/YouTube-Video-Transcript-Summarizer-",
     "overview": "- Paste a video link and the app gets the transcript.\n"
                 "- Gemini writes a summary of 50 to 1,000 words, or a full translation.\n"
                 "- Output in Turkish, English, German, Russian or Spanish."},
    {"title": "Supermarket sales analysis in SQL", "slug": "supermarket-sql-analysis", "date": date(2026, 12, 14),
     "summary": "Seven business questions answered with SQL on 1,000 supermarket invoices.",
     "categories": ["SQL"], "tools": ["SQL", "SQLite"],
     "github": "https://github.com/alpersancili/supermarket-sql-analysis",
     "overview": "- Loaded a public sample dataset (three branches, January to March 2019) into a small star schema, "
                 "with data checks.\n"
                 "- Used joins, CTEs and window functions: RANK, LAG, NTILE and a moving average.\n"
                 "- The biggest 20% of invoices bring in 45.1% of revenue.\n"
                 "- The three branches are almost equal: 34.2%, 32.9% and 32.9% of revenue.\n"
                 "- 19:00 is the busiest hour by revenue. Built with Claude Code."},
    {"title": "Supermarket sales dashboard", "slug": "supermarket-sales-dashboard", "date": date(2026, 12, 14),
     "summary": "Interactive dashboard of 1,000 invoices, with filters for month, branch and customer type.",
     "categories": ["Dashboards"], "tools": ["JavaScript", "HTML/CSS"],
     "github": "https://github.com/alpersancili/supermarket-sales-dashboard",
     "live": "https://alpersancili.github.io/supermarket-sales-dashboard/",
     "overview": "- Shows revenue, invoice count, average invoice and rating, all following the filters.\n"
                 "- Charts for daily revenue, product lines and busy hours, with a table view.\n"
                 "- Totals are tested against my separate SQL analysis of the same public dataset.\n"
                 "- Plain JavaScript with no libraries. Built with Claude Code."},
    {"title": "Inventory calculator", "slug": "inventory-calculator", "date": date(2026, 12, 14),
     "summary": "Web tool that tells a shop how much to order and when.",
     "categories": ["Website"], "tools": ["JavaScript", "HTML/CSS"],
     "github": "https://github.com/alpersancili/inventory-calculator",
     "live": "https://alpersancili.github.io/inventory-calculator/",
     "overview": "- Works out the order quantity, safety stock, reorder point and yearly cost.\n"
                 "- A cost curve shows why the suggested quantity is the cheapest.\n"
                 "- Assumes steady average demand and a fixed delivery time; the page lists its limits.\n"
                 "- Has automated tests. Built with Claude Code."},
    {"title": "Production planner in Excel", "slug": "excel-production-planner", "date": date(2026, 12, 14),
     "summary": "Excel workbook that compares three ways to staff 12 months of production.",
     "categories": ["Excel"], "tools": ["Excel", "Python", "openpyxl"],
     "github": "https://github.com/alpersancili/excel-production-planner",
     "overview": "- Compares a steady workforce, hiring to follow demand, and your own plan.\n"
                 "- Adds up wages, hiring and layoffs, stock holding and late units, with charts and warnings.\n"
                 "- Change the blue input cells and the whole workbook updates.\n"
                 "- Formulas are checked against a separate Python calculation. Data is made up. Built with Claude Code."},
    {"title": "Inventory control in SQL", "slug": "inventory-control-sql", "date": date(2026, 12, 14),
     "summary": "SQLite stock database that blocks impossible sales and answers daily stock questions.",
     "categories": ["SQL"], "tools": ["SQL", "SQLite"],
     "github": "https://github.com/alpersancili/inventory-control-sql",
     "overview": "- Triggers refuse a sale larger than the stock and lock the movement history.\n"
                 "- Reports: ABC classes, what to reorder, lost sales and fill rate, and stock that does not move.\n"
                 "- Uses constraints, a view, CTEs and window functions.\n"
                 "- Data is made up: 12 products over 180 days. Built with Claude Code."},
    {"title": "Sales forecast with a fair test", "slug": "sales-forecast-backtest", "date": date(2026, 12, 14),
     "summary": "Three forecasts of quarterly sales, judged only on quarters they had not seen.",
     "categories": ["Data & ML"], "tools": ["Python", "pandas", "statsmodels"],
     "github": "https://github.com/alpersancili/sales-forecast-backtest",
     "overview": "- Tested at 37 points in time, each using only the past, on Adidas quarterly sales.\n"
                 "- Holt-Winters was off by 5.7% on average, SARIMA by 6.5%, and repeating last year by 8.8%.\n"
                 "- All three missed 2020 by 32% to 45%: past sales cannot show a pandemic coming.\n"
                 "- Built with Claude Code."},
    {"title": "Customer message triage with Claude", "slug": "message-triage-claude", "date": date(2026, 12, 14),
     "summary": "Sorts customer messages with Claude and drafts replies for a person to review.",
     "categories": ["AI Automation"], "tools": ["Python", "Claude API"],
     "github": "https://github.com/alpersancili/message-triage-claude",
     "overview": "- Finds the topic and order number, and drafts a reply in the customer's language.\n"
                 "- Refunds and complaints always go to a person. Nothing is sent automatically.\n"
                 "- If the AI fails or gives an order number that is not in the message, a person takes over.\n"
                 "- Tested offline with a fake client; not yet scored on the live API. Built with Claude Code."},
    {"title": "Stock Count for iPhone", "slug": "stock-count-ios", "date": date(2026, 12, 14),
     "summary": "iPhone app for counting shelves and finding what is missing.",
     "categories": ["Mobile App"], "tools": ["Swift", "SwiftUI"],
     "github": "https://github.com/alpersancili/stock-count-ios",
     "overview": "- Type what you count and see what is missing or extra.\n"
                 "- Show only the differences, and export the result as CSV.\n"
                 "- Works offline, with no third-party packages.\n"
                 "- Runs from Xcode; not in the App Store. Built with Claude Code."},
]


class Command(BaseCommand):
    help = "Create or update the portfolio's starting content. Safe to run more than once."

    @transaction.atomic
    def handle(self, *args, **opts):
        profile = m.SiteProfile.load()
        if profile is None:
            profile = m.SiteProfile(**PROFILE)
            profile.save()
            self.stdout.write("Created site profile")
        else:
            self.stdout.write("Site profile exists — left unchanged (edit it in the admin)")

        for order, (group, platform, url) in enumerate(SOCIAL):
            if url == "TODO":
                self.stdout.write(self.style.WARNING(f"Skipped {group}/{platform}: URL not set yet (add it in admin)"))
                continue
            m.SocialLink.objects.update_or_create(
                profile=profile, group=group, platform=platform, defaults={"url": url, "order": order})

        cats = {}
        for order, name in enumerate(CATEGORIES):
            cats[name], _ = m.Category.objects.update_or_create(
                slug=slugify(name), defaults={"name": name, "order": order})

        for order, (role, org, loc, start, end, bullets) in enumerate(EXPERIENCE):
            m.Experience.objects.update_or_create(role=role, organisation=org, defaults={
                "location": loc, "start_date": start, "end_date": end, "bullets": "\n".join(bullets), "order": order})
        for order, (degree, school, sy, ey, note) in enumerate(EDUCATION):
            m.Education.objects.update_or_create(degree=degree, school=school, defaults={
                "start_year": sy, "end_year": ey, "note": note, "order": order})
        for order, (name, issuer, year) in enumerate(CERTS):
            m.Certification.objects.update_or_create(name=name, defaults={"issuer": issuer, "year": year, "order": order})
        for order, (name, level) in enumerate(LANGUAGES):
            m.Language.objects.update_or_create(name=name, defaults={"level": level, "order": order})
        for order, (title, items) in enumerate(SKILLS):
            m.SkillGroup.objects.update_or_create(title=title, defaults={"items": items, "order": order})

        for order, p in enumerate(PROJECTS):
            project, created = m.Project.objects.get_or_create(slug=p["slug"], defaults={
                "title": p["title"], "summary": p["summary"], "overview": p["overview"], "date": p["date"],
                "github_url": p.get("github", ""), "live_url": p.get("live", ""),
                "is_featured": p.get("featured", False),
                "is_published": True, "order": order})
            if created:  # never overwrite edits Alper made in the admin
                project.categories.set([cats[c] for c in p["categories"]])
                tools = [m.Tool.objects.get_or_create(slug=slugify(t), defaults={"name": t})[0] for t in p["tools"]]
                project.tools.set(tools)

        self.stdout.write(self.style.SUCCESS("Seed complete."))
