# Alper Sancılı — Portfolio

**Live:** https://alpersancili.vercel.app

> 🤖 I built this website with **[Claude Code](https://claude.com/claude-code)**, Anthropic's AI coding agent. I wrote the spec ([docs/PORTFOLIO_SPEC.md](docs/PORTFOLIO_SPEC.md)), and Claude Code built and tested it with me, then deployed it: Django models and admin, templates, a pytest suite, security hardening and the Vercel + Neon + Supabase setup.

**Stack:** Django 5 · Tailwind CSS · Neon Postgres · Supabase Storage · Vercel · pytest

Django 5 portfolio site. Content is managed in the Django admin. It is hosted for free on **Vercel**, with the database on **Neon** and file storage in a **Supabase** bucket (`portfolio-media` in the `kararsizim` project). Full spec: [docs/PORTFOLIO_SPEC.md](docs/PORTFOLIO_SPEC.md).

## Local development

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env            # then set DEBUG=True and ADMIN_URL=manage/ ; leave DATABASE_URL empty for SQLite
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_portfolio
python manage.py runserver      # http://localhost:8000  — admin at http://localhost:8000/manage/
```

**CSS:** Tailwind is compiled into `static/css/site.css`, which is committed so Vercel doesn't need Node. After you change templates or `static/css/input.css`, rebuild it:

```bash
npm install
npm run build:css     # or: npm run watch:css while editing
```

**Tests and lint:**

```bash
pytest
ruff check .
```

## Deploy (all free)

### 1. GitHub
Push this folder to a new GitHub repo, for example `portfolio-site`.

### 2. Neon (database)
1. Sign up at neon.tech (free plan) and create a project, for example `portfolio`, in region **AWS Europe Central (Frankfurt)**.
2. On the dashboard, click **Connect**, turn on **Connection pooling**, and copy the connection string. It contains `-pooler` and ends with `?sslmode=require`. That is your `DATABASE_URL`.

### 2b. Supabase Storage (files)
1. The public bucket `portfolio-media` already exists in the `kararsizim` project.
2. **Project Settings → Storage → S3 Connection**: note the **Endpoint** and **Region**, then **New access key** to get an Access key ID and Secret.
3. The public media URL is `https://onyrhbidiwjspsvkomnk.supabase.co/storage/v1/object/public/portfolio-media/`.

### 3. Create the database tables (from your computer)
Put the Neon `DATABASE_URL` and the `SUPABASE_*` keys in your local `.env`, then run:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_portfolio
```

Then set `DATABASE_URL` back to empty if you want to keep developing on SQLite.

### 4. Vercel
1. vercel.com → **Add New → Project** → import the GitHub repo. Leave the framework preset as **Other**.
2. **Environment Variables**: add every key from `.env.example` with real values. Set `DEBUG=False`, use a long random `SECRET_KEY`, and pick an `ADMIN_URL` that's hard to guess.
   Generate a key with: `python -c "import secrets; print(secrets.token_urlsafe(50))"`
3. Deploy. The site is live at `https://<project>.vercel.app`, and the admin is at `https://<project>.vercel.app/<ADMIN_URL>`.

### 5. Keep the free services awake
Free Supabase projects pause after about a week without traffic (Neon wakes up by itself, just slowly on the first request). In the GitHub repo, go to **Settings → Secrets and variables → Actions → Variables** and add `SITE_URL` = your Vercel URL. The `keepalive` workflow then pings the site every day.

## How to add a project
1. Admin → **Projects → Add project**.
2. Fill in the title (the slug fills itself), a one-line summary, the date, categories and tools.
3. Upload a **cover image**. Optionally write **Overview / Problem / Approach / Results** (Markdown works).
4. Add links (Live demo, GitHub, App Store, Google Play). Buttons only appear for links you fill in.
5. **Power BI:** in Power BI Service go to **File → Embed report → Publish to web (public)** and paste the link (`https://app.powerbi.com/view?r=...`). ⚠️ This makes the report public, so only use non-confidential data.
6. **Video:** paste a YouTube or Loom link.
7. **Screenshots** and **Downloads** go in the boxes at the bottom of the form.
8. Tick **Is published**, and tick **Is featured** to show it on the home page (6 at most). Save.

Profile text, social links, the CV and your photo are under **Site profile**. Experience, education and the other sections each have their own admin page.

## Image and file size (important)
Vercel rejects uploads larger than **4.5 MB**, so the admin limits images to 4 MB.

- **Compress screenshots to WebP** first: use [squoosh.app](https://squoosh.app) (WebP, quality ~75, width ~1600px), or `cwebp -q 75 in.png -o out.webp`.
- **Large files** (big Excel workbooks, PDFs, videos): upload them in **Supabase → kararsizim → Storage → portfolio-media**, click the file, **Get URL**, and paste that link into the download's **External url** field instead of uploading it.

## Custom domain later
Vercel → Project → **Settings → Domains → Add** your domain and follow the DNS instructions. Then add the domain to the `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` environment variables (for example `alpersancili.com` and `https://alpersancili.com`) and redeploy.
