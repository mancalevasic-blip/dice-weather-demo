# Dice & Weather Demo — Multi-Platform Deployment Playground

Same two features, deployed three different ways, to compare hosting workflows:

| Target | Folder | Stack |
|---|---|---|
| Vercel | `vercel-app/` | React (Vite) frontend + Python FastAPI serverless backend |
| Streamlit Community Cloud | `streamlit-app/` | Pure-Python Streamlit app |
| VPS + nginx | `vps-app/` | FastAPI backend (systemd) + nginx serving the Vercel app's React build |

See `business_requirements.md` for the full spec and rationale.

## Features
- **Dice roller**: roll two dice with a short rolling animation, see each die's value
  (1–6) and the sum, reroll anytime.
- **Weather lookup**: type a city, press Enter or click "Get temperature", see the
  current temperature (°C) via the free OpenWeatherMap API.

## 1. Get a free OpenWeatherMap API key
1. Go to https://openweathermap.org/ and create a free account.
2. Go to your account's "API keys" tab and copy the default key (or generate a new one).
3. New keys can take up to ~2 hours to activate — if you get an "Invalid API key" error
   right after signing up, wait a bit and try again.
4. Free tier ("Current Weather Data") allows 60 calls/min and 1,000,000 calls/month —
   plenty for this demo. Do not upgrade to a paid plan for this project.

## 2. Run locally

### Vercel app (React + FastAPI)
```
cd vercel-app
npm install
cp .env.example .env        # then edit .env and paste your OPENWEATHER_API_KEY
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn api.index:app --reload --port 8000   # terminal 1: backend
npm run dev                                  # terminal 2: frontend (proxies /api to :8000)
```
Open the URL Vite prints (usually http://localhost:5173).

### Streamlit app
```
cd streamlit-app
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then edit in your key
streamlit run streamlit_app.py
```

### VPS app
See `vps-app/README.md` — meant to be run on an actual server, not locally.

## 3. Deploy

### GitHub (required by both Vercel and Streamlit Cloud)
```
cd "Task 3"
git init
git add .
git commit -m "Initial dice & weather demo"
gh repo create dice-weather-demo --public --source=. --remote=origin --push
```
(Or create the repo manually on github.com and `git remote add origin <url>` then
`git push -u origin main` — ask me and I'll walk through whichever you prefer.)

### Vercel
1. https://vercel.com → "Add New… → Project" → import the GitHub repo.
2. Set **Root Directory** to `vercel-app`.
3. Add environment variable `OPENWEATHER_API_KEY` (Project Settings → Environment
   Variables) with your key.
4. Deploy. Vercel auto-detects the Vite frontend and the `api/index.py` Python function.

### Streamlit Community Cloud
1. https://share.streamlit.io → "New app" → pick the GitHub repo.
2. Set **Main file path** to `streamlit-app/streamlit_app.py`.
3. In "Advanced settings → Secrets", paste:
   ```
   OPENWEATHER_API_KEY = "your_key_here"
   ```
4. Deploy.

### VPS
Manual/exploratory — see `vps-app/README.md` when you're ready to provision a server.
