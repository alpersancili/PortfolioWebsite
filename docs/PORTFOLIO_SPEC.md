# Portfolio Website — Build Spec for Claude Code

> Owner: **Alper Sancılı**, Industrial Engineer (Planning, Data & Operations)
> Goal: a minimal, clean, professional **English** portfolio where Alper shows his
> **Excel, SQL, Power BI, AI automation, website and mobile app** projects, and adds new
> ones himself through the Django admin. It must be hosted **for free**.

Claude Code: read this whole file before you start. Build in the phases in §12, run the
tests after each phase, and only stop to ask Alper for things you cannot do yourself
(accounts, passwords, API keys).

---

## 1. Decisions already made

| Topic | Decision |
|---|---|
| Framework | Django 5.x (latest stable), Python 3.12 |
| Content management | Django admin. Alper adds and edits projects, images, files and links there |
| Hosting | Vercel (free Hobby plan), Python runtime |
| Database | Supabase Postgres (free tier) |
| Media storage | Supabase Storage (S3-compatible) through `django-storages` |
| Domain | Free Vercel subdomain for now (for example `alpersancili.vercel.app`). Custom domain can be added later |
| Language | English only |
| Style | Minimal, clean, professional. Lots of white space, one accent color, no clutter |

Assumptions (Alper can change these later):
- No blog and no contact form for v1. The contact section shows email, all social media links (LinkedIn, GitHub, Instagram, and more) and a "Download CV" button.
- Alper also runs an **AI content creator account** (Instagram + YouTube). The site shows it in its own section (see §3 and §4).
- **Phone number and email are both shown** on the public site (contact section and About page).
- Headline + tagline are defined in §10.1. All profile text is editable in the admin.

---

## 2. Tech stack

- **Backend:** Django 5.x, `dj-database-url`, `psycopg[binary]`, `django-storages[s3]` + `boto3`, `whitenoise`, `python-dotenv` (local only), `Pillow`
- **Frontend:** Django templates + **Tailwind CSS** (built with the Tailwind standalone CLI or npm; the compiled CSS file is committed so Vercel does not need Node at build time). Small vanilla JS only (gallery lightbox, dark-mode toggle, mobile menu). No React/Vue.
- **Font:** Inter (self-hosted woff2 files in `static/`, no Google Fonts call)
- **Icons:** inline SVG (Lucide or Heroicons, copied as SVG, no icon font)
- **Tests:** `pytest` + `pytest-django`
- **Lint/format:** `ruff`

---

## 3. Site structure (pages)

1. **Home** `/`
   - Hero: name, headline, tagline, 2–3 sentence intro, buttons: "View projects", "Download CV"
   - "What I build" row right under the hero: 7 small cards/chips with icons — Websites · Mobile apps · Excel models · Power BI dashboards · SQL analysis · AI automations · Data science & ML. Each links to the matching project category filter.
   - "Featured projects" grid (projects with `is_featured=True`, max 6)
   - "What I work with" strip: grouped skills (Data analysis, Operations, Methods, Product building)
   - **"AI content creation" section:** short description of Alper's AI content account, buttons/cards for its **Instagram** and **YouTube** channels (icon, handle, "Follow" / "Subscribe" link), and an optional embedded featured YouTube video
   - Short contact call-to-action at the bottom with social icons
2. **Projects** `/projects/`
   - Grid of project cards (cover image, title, one-line summary, category badges, tool tags)
   - Filter by category with simple links (`/projects/?category=power-bi`), no page reload JS needed
   - Friendly empty state when a category has no projects yet ("Projects coming soon")
3. **Project detail** `/projects/<slug>/`
   - Title, date, categories, tools
   - Buttons (only shown if filled): Live demo, GitHub, App Store, Google Play
   - Sections (only shown if filled): Overview, Problem, Approach, Results / impact
   - **Embedded Power BI report** (if `powerbi_embed_url` is set) in a responsive 16:9 frame
   - **Embedded video** (YouTube or Loom) if `video_url` is set
   - **Screenshot gallery** with click-to-enlarge lightbox and captions
   - **Downloads** list (Excel workbooks, SQL scripts, PDFs) with file type and size
   - "Next / previous project" links
4. **About** `/about/`
   - Longer bio + photo (optional)
   - Experience timeline, Education, Certifications, Languages
   - The "AI content creation" block also appears here (same partial template as on Home)
5. **Contact** — a section on Home and About (no separate page needed): email (mailto), phone (`tel:` link, plus a WhatsApp `https://wa.me/905427953357` button), all **personal** social links (LinkedIn, GitHub, Instagram, and any others Alper adds), Download CV
6. **System pages:** custom `404.html` and `500.html`, `sitemap.xml`, `robots.txt`

Navigation: Home · Projects · About · (CV button). Footer: © year, name, and **icon links for every personal social account** (LinkedIn, GitHub, Instagram, …), plus a small "AI content" link group (Instagram, YouTube).

### Social links — rules
- All social links come from the `SocialLink` model (§4), so Alper can add, remove or reorder accounts in the admin without touching code.
- Two groups: **Personal** (LinkedIn, GitHub, Instagram, X, etc.) and **AI content** (the creator account's Instagram and YouTube; TikTok etc. can be added later).
- Each platform gets its own SVG icon (LinkedIn, GitHub, Instagram, YouTube, X, TikTok, Facebook, Medium, Kaggle, website/other as fallback). Icons have `aria-label` with the platform name.
- External links open in a new tab with `rel="noopener noreferrer me"` (`me` helps link profiles to the site).
- Social profile URLs are also added to the site's JSON-LD `Person` schema (`sameAs`) for SEO.

---

## 4. Data models (app name: `portfolio`)

```python
class SiteProfile(models.Model):          # singleton: only one row allowed
    full_name, headline, tagline (CharField 200), short_intro (TextField), bio (TextField)
    email, phone (CharField, shown as "+90 542 795 33 57"), show_whatsapp (bool, default True), location
    photo (ImageField, optional), cv_file (FileField, PDF)
    meta_description (CharField 160)       # for SEO
    # AI content creator section
    show_ai_content (bool, default True)
    ai_content_title (CharField)           # e.g. "AI content creation"
    ai_content_description (TextField)     # 1–3 sentences about the account
    ai_content_featured_video_url (URLField, optional)  # YouTube, embedded on the section

class SocialLink(models.Model):           # inline on SiteProfile admin
    PLATFORM_CHOICES = linkedin, github, instagram, youtube, x, tiktok, facebook, medium, kaggle, website, other
    GROUP_CHOICES = personal, ai_content
    platform (choices), group (choices)
    url (URLField), handle (CharField, optional, e.g. "@alpersancili")
    label (CharField, optional)            # override display text
    show_in_footer (bool, default True)
    is_active (bool, default True), order (PositiveIntegerField)
    class Meta: ordering = ["group", "order"]

class Category(models.Model):             # Excel, SQL, Power BI, AI Automation, Website, Mobile App, Data & ML
    name, slug (unique), order (PositiveIntegerField)

class Tool(models.Model):                 # e.g. Excel, Power Query, SQL, Power BI, DAX, Python, Django, Vue, n8n...
    name, slug (unique)

class Project(models.Model):
    title, slug (unique, auto from title)
    summary (CharField 200)               # card text
    overview, problem, approach, results (TextField, all optional, Markdown allowed)
    cover_image (ImageField)
    categories (M2M Category), tools (M2M Tool)
    date (DateField)                      # shown as "Mon YYYY"
    live_url, github_url, app_store_url, play_store_url (URLField, optional)
    powerbi_embed_url (URLField, optional)
    video_url (URLField, optional)        # YouTube or Loom
    is_featured (bool), is_published (bool, default False)
    order (PositiveIntegerField), created_at, updated_at
    class Meta: ordering = ["order", "-date"]

class ProjectImage(models.Model):         # gallery, inline in Project admin
    project (FK), image, caption, order

class ProjectFile(models.Model):          # downloads, inline in Project admin
    project (FK), file, label, order      # show extension + size on the page

class Experience(models.Model):  role, organisation, location, start_date, end_date (null = present), bullets (TextField, one per line), order
class Education(models.Model):   degree, school, start_year, end_year, note (TextField), order
class Certification(models.Model): name, issuer, year, url (optional), order
class Language(models.Model):    name, level, order
class SkillGroup(models.Model):  title, items (TextField, comma-separated), order
```

Rules:
- Only `is_published=True` projects appear on the public site.
- Markdown in long text fields is rendered with `markdown` + `bleach` (sanitised; no raw HTML from the database is trusted).
- **Embeds are built from URLs, never from pasted HTML.** Validate in `clean()`:
  - `powerbi_embed_url` must start with `https://app.powerbi.com/view?r=` (Power BI "Publish to web" link)
  - `video_url` must be YouTube (`youtube.com`, `youtu.be`) or Loom (`loom.com/share`); convert to the embed URL in a template filter / model property
- Images: validate type (jpg/png/webp) and max size; use `loading="lazy"` and set width/height.

---

## 5. Django admin

- Clean admin with `list_display`, `list_filter` (category, published, featured), `search_fields`, `prepopulated_fields={"slug": ("title",)}`.
- `ProjectImage` and `ProjectFile` as **inlines** on Project (sortable by `order`).
- Thumbnail preview of the cover image in the list and form.
- `SiteProfile` admin blocks adding a second row and deleting the only row. `SocialLink` is an inline on it (sortable, grouped Personal / AI content).
- Validate social URLs: the URL host must match the chosen platform (e.g. `instagram.com` for Instagram, `youtube.com`/`youtu.be` for YouTube); `website`/`other` accept any https URL.
- Admin URL path comes from env var `ADMIN_URL` (for example `manage-ab12/`), not `/admin/`.
- Site header: "Alper Sancılı — Portfolio admin".

---

## 6. Design guidelines

- **Look:** minimal and calm. Neutral greys (Tailwind `zinc`/`slate`), white background, **one accent color** (deep blue, for example `#1E40AF`) used for links and primary buttons.
- **Dark mode:** follows the system setting by default, plus a toggle in the navbar (choice saved in `localStorage`, wrapped in try/catch).
- **Typography:** Inter. Body 16–18px, line height ~1.6, max text width ~70 characters. Clear heading scale.
- **Layout:** max content width ~1100px, generous spacing, cards with subtle border and small radius, no heavy shadows, no gradients, no animations beyond small hover transitions.
- **Responsive:** mobile-first; project grid 1 column (mobile) → 2 (tablet) → 3 (desktop).
- **Accessibility:** semantic HTML, alt text on images (fall back to project title), visible focus states, color contrast AA, keyboard-usable lightbox (Esc closes, arrows navigate).
- **Performance target:** Lighthouse 95+ on Performance, Accessibility, Best Practices, SEO.

---

## 7. SEO and sharing

- Per-page `<title>` and meta description (project pages use `summary`).
- Open Graph + Twitter card tags (project cover image as `og:image`).
- `sitemap.xml` via `django.contrib.sitemaps` (home, projects, about, each published project).
- `robots.txt` that disallows the admin path.
- Favicon set (simple monogram "AS").
- Canonical URLs.

---

## 8. Hosting setup (free)

### 8.1 Vercel
- Use Vercel's Python runtime. **Check the current Vercel docs for Django** first (Vercel has added zero-config Django support; if it is available, use it). Otherwise use this fallback:
  - `vercel.json` routes everything to the WSGI app (`config/wsgi.py` exposing `app = application`)
  - `requirements.txt` at the repo root
  - Static files: run `collectstatic` in the build step and serve with **WhiteNoise**
- Vercel's filesystem is read-only and temporary → **all uploads must go to Supabase Storage**, never to local disk.
- **Request body limit on Vercel is about 4.5 MB.** Admin uploads larger than this will fail. Handle it:
  - Compress screenshots to WebP before upload (document this for Alper)
  - For large files (big Excel workbooks, videos) Alper uploads directly in the Supabase dashboard and the `ProjectFile` admin also accepts an **external URL** instead of a file (add optional `external_url` field; one of the two is required)
  - Show a clear admin help text about the limit

### 8.2 Supabase
- One free project. Use the **connection pooler** connection string (transaction mode, port 6543) in `DATABASE_URL`.
- Django settings for the pooler: `CONN_MAX_AGE = 0`, `DISABLE_SERVER_SIDE_CURSORS = True`.
- Storage: create a **public bucket** `portfolio-media`; create S3 access keys in Supabase (Storage → S3 connection). Configure `django-storages` S3 backend with Supabase's S3 endpoint, region and keys; `default_acl=None`, `querystring_auth=False` (public URLs).
- Free Supabase projects **pause after about 1 week without activity**. Add a GitHub Actions workflow (`.github/workflows/keepalive.yml`) that requests the homepage once a day so the database stays awake.

### 8.3 Environment variables
```
SECRET_KEY=
DEBUG=False
ALLOWED_HOSTS=.vercel.app,localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=https://*.vercel.app
DATABASE_URL=postgresql://...pooler.supabase.com:6543/postgres
SUPABASE_S3_ENDPOINT=https://<project-ref>.supabase.co/storage/v1/s3
SUPABASE_S3_REGION=
SUPABASE_S3_ACCESS_KEY_ID=
SUPABASE_S3_SECRET_ACCESS_KEY=
SUPABASE_STORAGE_BUCKET=portfolio-media
SUPABASE_PUBLIC_MEDIA_URL=https://<project-ref>.supabase.co/storage/v1/object/public/portfolio-media/
ADMIN_URL=manage-xxxx/
```
Provide `.env.example`. Local development uses SQLite + local media when `DATABASE_URL` is not set.

### 8.4 Migrations and first admin user
Run from Alper's computer against the Supabase database (not in the Vercel build):
```
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_portfolio
```

---

## 9. Security

- `DEBUG=False` in production, `SECRET_KEY` from env only, never committed.
- `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, HSTS, `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")`.
- `X_FRAME_OPTIONS = "DENY"` for our pages; a Content-Security-Policy that allows frames only from `app.powerbi.com`, `www.youtube-nocookie.com`, `www.loom.com`.
- Use `youtube-nocookie.com` for YouTube embeds.
- `.gitignore`: `.env`, `media/`, `db.sqlite3`, `__pycache__/`, `staticfiles/`.

---

## 10. Seed content (`python manage.py seed_portfolio`)

Idempotent management command (safe to run twice). It creates the categories, tools and the content below.
Projects are created with `is_published=True` unless marked otherwise; links Alper does not have yet are left empty.

### 10.1 Profile
- **Name:** Alper Sancılı
- **Headline:** Industrial Engineer · Planning, Data & Operations
- **Tagline (under the headline):** I build AI-powered solutions — websites, mobile apps, Excel models, Power BI dashboards, SQL analyses, automations and data science projects.
- **Location:** Antalya, Türkiye · Open to relocation
- **Email:** alpervssn@gmail.com
- **Phone:** +90 542 795 33 57 (store as `+905427953357` for `tel:` and WhatsApp links)

### 10.1a Social links (seed)
| Group | Platform | URL |
|---|---|---|
| Personal | LinkedIn | https://www.linkedin.com/in/alpersancili |
| Personal | GitHub | https://github.com/alpersancili |
| Personal | Instagram | `TODO` — ask Alper for his personal Instagram URL |
| AI content | Instagram | `TODO` — ask Alper for the AI content account's Instagram URL |
| AI content | YouTube | `TODO` — ask Alper for the AI content account's YouTube channel URL |

The seed command must **skip** any row whose URL is still `TODO` (do not create broken links). Before seeding, Claude Code asks Alper for the three missing URLs and the AI account's name; if he doesn't have them yet, he adds them later in the admin.

- **AI content section text (draft, editable):** title "AI content creation"; description "Alongside my engineering work, I run an AI content account where I create and publish AI-generated videos using automated workflows."
- **Short intro:** Industrial engineer who turns data into decisions. I combine engineering thinking with AI tools to deliver end-to-end projects: from Excel and SQL analysis and Power BI dashboards to AI automations, data science models, and live web and mobile apps.
- **Bio:** Industrial Engineering graduate (B.Sc. 2024) with a year as an Engineering Lieutenant in the Turkish Naval Forces, planning support operations across supply, maintenance and logistics and keeping inventory audit-ready. Trained in production planning, operations research, simulation and cost analysis, and works in Excel, Python and SQL. Has built three live web products and a timed trivia game end to end, and trained reinforcement-learning agents during an Erasmus+ research internship in Italy.
- **CV file:** Alper uploads his CV PDF in the admin.

### 10.2 Categories (in this order)
Excel · SQL · Power BI · AI Automation · Website · Mobile App · Data & ML

### 10.3 Experience
1. **Engineering Lieutenant, Support Services** — Turkish Naval Forces Command, Türkiye — Aug 2025 – Aug 2026
   - Planned and scheduled support operations across supply, maintenance and logistics needs
   - Managed inventory and stock control, keeping materials accurate and audit-ready
   - Led teams to organise unit activities and events on schedule
2. **Reinforcement Learning Intern (Erasmus+)** — UNIMORE, Modena, Italy — Sep 2024 – Mar 2025
   - Developed, trained and evaluated reinforcement learning agents in Python for sequential decision-making
   - Designed experiments, tuned hyperparameters and presented results to the research group
3. **Logistics Intern** — Uzer Makina, Türkiye — Jul 2023 – Aug 2023
   - Coordinated international shipments with suppliers, customers and freight forwarders

### 10.4 Education
- **B.Sc. Industrial Engineering** — Balıkesir University — 2019–2024. Thesis: computer-vision software that detects surface defects in metal products. Relevant coursework: Operations Research, System Simulation, Production Planning, Cost Analysis.
- **Erasmus+ Exchange, Management** — EKA University of Applied Sciences, Riga — Feb–Jul 2023

### 10.5 Certifications
- Deep Learning with Keras — BTK Akademi, 2025
- Prompt Engineering — Udemy, 2025
- Machine Learning with Python — BTK Akademi, 2024
- LangChain, RAG, LLM — Udemy, 2024

### 10.6 Languages
Turkish — Native · English — B2, professional working · German — A1, learning

### 10.7 Skill groups
- **Data analysis:** Excel, Python (pandas, NumPy, scikit-learn), SQL, Matplotlib, Seaborn
- **Operations:** Inventory and production planning, Process improvement, Cost analysis
- **Methods:** Forecasting, Regression, Clustering, Optimisation, Simulation, Reinforcement learning
- **Product building:** Django, DRF, PostgreSQL, Vue 3, HTML/CSS/JS, Docker, Git, Claude Code

### 10.8 Projects
1. **RapidQuiz — timed trivia game** (2026) · Categories: Website · Tools: Django REST Framework, Vue 3, PostgreSQL, Docker · Featured
   - Designed the game loop: 5-second questions, 5 categories, each round draws 20 questions at random from a 25-question pool, plus an all-time leaderboard.
   - Timing is measured and scores are computed on the server so results cannot be faked; rate limiting, automated tests and API docs.
   - Note: mobile version planned.
2. **Peakform — fitness platform** (2026, live) · Categories: Website, AI Automation · Tools: Django, PostgreSQL, AI integration · Featured
   - Built solo end to end, with XP levels, streaks, badges and skill-progression trees to keep users coming back.
   - AI food logging and an AI coach grounded in each user's data; 305 automated tests.
3. **Undecided — social polling web app** (2026, live) · Categories: Website · Tools: Django, PostgreSQL, Vercel · Featured
   - Live-updating results, guest and member voting, reactions and comments, EN/TR interface, installable as a PWA.
4. **Flappy Bird reinforcement learning agent** · Categories: Data & ML · Tools: PyTorch, Gymnasium
   - Trained a Deep Q-Learning agent (Double and Dueling DQN, experience replay) and tracked rewards and exploration in real time.
5. **Metal surface defect detection (B.Sc. thesis)** (2024) · Categories: Data & ML · Tools: Python, Computer vision
   - Computer-vision software that detects surface defects in metal products.

Excel, SQL and Power BI projects: **no seed data**. Alper adds them in the admin. The Projects page shows "coming soon" for empty categories.
Seed projects get a neutral placeholder cover image (generated SVG/PNG with the project title) until Alper uploads real screenshots.

---

## 11. Project layout

```
portfolio-site/
├── config/            settings.py, urls.py, wsgi.py
├── portfolio/         models, admin, views, urls, sitemaps, templatetags/, management/commands/seed_portfolio.py, tests/
├── templates/         base.html, partials/, home.html, projects/list.html, projects/detail.html, about.html, 404.html, 500.html
├── static/            css/ (tailwind input + compiled), js/, fonts/, img/
├── .github/workflows/ keepalive.yml
├── requirements.txt
├── vercel.json        (only if zero-config Django is not available)
├── tailwind.config.js
├── .env.example
└── README.md          setup, local dev, deploy, "how to add a project" guide for Alper
```

---

## 12. Build phases (Claude Code)

1. **Scaffold:** Django project, settings split by env, SQLite locally, Tailwind build, base template, navbar/footer (with social icons), dark mode.
2. **Models + admin:** all models, migrations, admin with inlines, validation, seed command.
3. **Public pages:** home, projects list with filter, project detail (embeds, gallery, downloads), about, 404/500.
4. **SEO + polish:** meta/OG tags, sitemap, robots, favicon, accessibility pass, responsive check.
5. **Storage + production settings:** Supabase Postgres + Storage, WhiteNoise, security settings, `.env.example`.
6. **Deploy:** Vercel config, keepalive workflow, README with step-by-step deploy guide.
7. **Tests:** model validation (embed URLs, social URL host matches platform), inactive social links hidden, AI content section hidden when `show_ai_content=False`, published/unpublished visibility, page status codes, sitemap, seed command idempotency. All tests pass.

### Definition of done
- Site runs locally with `python manage.py runserver` and seed data.
- Deployed on Vercel, admin login works, uploading a screenshot and a small Excel file works and they show on the project page.
- Power BI and YouTube embeds render on a test project.
- Lighthouse ≥ 95 on the home page (mobile).
- README explains: how to add a project, how to compress images, how to handle files over 4.5 MB, how to add a custom domain later.

---

## 13. What Alper needs to do (Claude Code should guide him step by step)

1. Create a GitHub repo `portfolio-site` and push the code.
2. Create a Supabase project → copy the pooler connection string → create bucket `portfolio-media` (public) → create S3 access keys.
3. Import the repo in Vercel → add the env vars from §8.3 → deploy.
4. On his computer: set `DATABASE_URL` to Supabase, run `migrate`, `createsuperuser`, `seed_portfolio`.
5. Log in to the admin, upload CV PDF, photo, project screenshots; add GitHub/live links to the seeded projects; add or check all social links (personal Instagram, AI content Instagram + YouTube) under Site profile → Social links.
6. For Power BI projects: in Power BI Service use **File → Embed report → Publish to web (public)** and paste the link. Note: this makes the report public, so only use non-confidential data.
