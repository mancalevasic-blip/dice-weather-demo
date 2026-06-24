# VPS deployment (nginx + systemd)

This reuses the React frontend from `../vercel-app` and the same FastAPI logic, run as a
standalone service instead of serverless functions.

## 1. Build the frontend
On your local machine (or directly on the VPS if Node is installed there):
```
cd ../vercel-app
npm install
npm run build      # outputs vercel-app/dist
```
Copy the `dist` folder to the server, e.g. `/var/www/dice-weather/dist`.

## 2. Set up the backend on the VPS
```
sudo mkdir -p /opt/dice-weather/backend
# copy vps-app/backend/* into /opt/dice-weather/backend
cd /opt/dice-weather/backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # then edit .env and set OPENWEATHER_API_KEY
```

## 3. Run the backend as a systemd service
Copy `dice-weather-backend.service` to `/etc/systemd/system/`, adjust paths/user, then:
```
sudo systemctl daemon-reload
sudo systemctl enable --now dice-weather-backend
sudo systemctl status dice-weather-backend
```

## 4. Configure nginx
Copy `nginx/dice-weather.conf` to `/etc/nginx/sites-available/dice-weather`, edit
`server_name` and `root`, then:
```
sudo ln -s /etc/nginx/sites-available/dice-weather /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

## 5. (Optional) HTTPS
Once a domain points at the VPS, use certbot for a free TLS certificate:
```
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain
```

This step is exploratory/manual — work through it interactively with Claude when you're
ready to provision the actual VPS.
