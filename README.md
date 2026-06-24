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
  current temperature (°C) via the free, no-API-key Open-Meteo API (geocoding + forecast
  endpoints).

No account or API key is required for weather — Open-Meteo's geocoding and forecast
endpoints are free and keyless.

## 1. Run locally

### Vercel app (React + FastAPI)
```
cd vercel-app
npm install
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
streamlit run streamlit_app.py
```

### VPS app
See `vps-app/README.md` — meant to be run on an actual server, not locally.

## 2. Deploy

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
3. Deploy. Vercel auto-detects the Vite frontend and the `api/index.py` Python function.
   No environment variables needed.

### Streamlit Community Cloud
1. https://share.streamlit.io → "New app" → pick the GitHub repo.
2. Set **Main file path** to `streamlit-app/streamlit_app.py`.
3. Deploy. No secrets needed.

### VPS
Manual/exploratory — see `vps-app/README.md` when you're ready to provision a server.
