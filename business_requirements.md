# Business Requirements — Multi-Platform Deployment Demo

## Goal
Build one demo app (dice roller + city weather lookup) and deploy it through several
"easy deployment" paths to learn the differences between them:
1. **Vercel** — React frontend + Python (FastAPI) serverless backend.
2. **Streamlit Community Cloud** — pure-Python equivalent UI.
3. **VPS + nginx** (later/optional) — same React build + FastAPI backend, served by nginx
   as a reverse proxy, run as a systemd service.

## Features (identical behavior across all three targets)
1. **Dice roller**
   - Button "Roll dice" rolls two dice.
   - Both dice show a brief rolling/revolving animation, then land on a result.
   - Display each die's individual result (1–6) AND the sum.
   - Button can be pressed again to re-roll (new random animation + values each time).
2. **Weather lookup**
   - Text input for a city name.
   - Pressing Enter in the field OR clicking "Get temperature" fetches and displays the
     current temperature for that city.
   - Uses the OpenWeatherMap free tier ("Current Weather Data" API, free plan: 60
     calls/min, 1,000,000 calls/month, sufficient for a demo).
   - I will guide the user through creating a free OpenWeatherMap account and generating
     an API key (https://openweathermap.org/api -> sign up -> API keys tab). Key is never
     committed to git; it is supplied via environment variables
     (`OPENWEATHER_API_KEY`) per platform.

## Architecture decisions (confirmed with user)
- **Streamlit ≠ React**: Streamlit is Python-only and does not naturally host a separate
  React frontend. Decision: build a **separate, pure-Python Streamlit app** that
  replicates the same two features using native Streamlit widgets (st.button, st.text_input,
  a simple CSS/emoji-based dice animation). The Vercel target keeps the real React
  frontend + Python backend, matching the user's original spec.
- **Backend framework**: FastAPI (for both Vercel serverless functions and, later, the
  standalone VPS service via uvicorn/gunicorn behind nginx).
- **Repo structure**: single GitHub monorepo, with independent subfolders so each
  platform's "root directory" / "main file" setting can point at the right place:
  ```
  /vercel-app/        React (Vite) frontend + /api Python serverless functions
  /streamlit-app/     Pure-Python Streamlit app (streamlit_app.py)
  /vps-app/           FastAPI backend + built React static frontend + nginx config + systemd unit
  business_requirements.md
  README.md
  .gitignore
  ```

## Shared dice logic
- Dice rolls (1–6 per die) are generated server-side conceptually, but for simplicity and
  responsiveness the actual random number can be generated client-side (React state) /
  Streamlit (Python `random.randint`) — no network round trip needed for dice, since it
  doesn't depend on the weather API. This keeps the dice feature instant and offline-safe.
  (If the user wants the dice roll to go through the Python backend as a "real" API call,
  that's a trivial follow-up: add a `GET /api/roll` FastAPI endpoint.)

## Weather API contract
- Backend endpoint: `GET /api/weather?city={city}`
- Calls `https://api.openweathermap.org/data/2.5/weather?q={city}&appid={KEY}&units=metric`
- Returns JSON: `{ "city": str, "temperature_c": float }` or a 404-style error if the city
  isn't found.
- Frontend/Streamlit displays temperature in °C, and a clear "city not found" message on
  error.

## Secrets handling per platform
- **Local dev**: `.env` file (gitignored) with `OPENWEATHER_API_KEY=...`.
- **Vercel**: set `OPENWEATHER_API_KEY` in Project Settings → Environment Variables.
- **Streamlit Cloud**: set `OPENWEATHER_API_KEY` in App Settings → Secrets
  (`.streamlit/secrets.toml` format), never committed.
- **VPS**: set via systemd unit `Environment=` line or an `/etc/<app>.env` file loaded by
  the service, not committed to git.

## Deployment guidance to give the user (after code exists)
1. **GitHub**: both Vercel and Streamlit Community Cloud deploy from a GitHub repo.
   I will `git init`, commit, and walk the user through creating a GitHub repo (via `gh`
   CLI if authenticated, otherwise manual steps) and pushing.
2. **Vercel**: import the GitHub repo, set root directory to `vercel-app`, set the
   `OPENWEATHER_API_KEY` env var, deploy. Vercel auto-detects the Vite frontend and the
   `/api` Python functions.
3. **Streamlit Community Cloud**: connect the GitHub repo, set main file path to
   `streamlit-app/streamlit_app.py`, add the secret, deploy.
4. **VPS** (later, manual/optional): provision Ubuntu VPS, install Python + nginx, copy
   `vps-app`, build the React frontend (`npm run build`), run FastAPI via
   uvicorn+systemd, configure nginx as reverse proxy + static file server, set up a
   domain/SSL (certbot) if desired. This step is exploratory and will be detailed when
   the user is ready to try it.

## Out of scope / explicitly not doing
- No database, no auth, no persistent storage — this is a stateless demo.
- No automated test suite (small demo app); manual verification via running each app
  locally and in the browser is sufficient.
- Not registering any paid API tier or paid hosting plan.
