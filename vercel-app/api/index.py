import os
import random

import requests
from fastapi import FastAPI
from fastapi.responses import JSONResponse

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass  # python-dotenv is a local-dev convenience only; not needed on Vercel.

app = FastAPI()

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"


@app.get("/api/weather")
def get_weather(city: str):
    api_key = os.environ.get("OPENWEATHER_API_KEY")
    if not api_key:
        return JSONResponse(
            status_code=500,
            content={"error": "Server is missing OPENWEATHER_API_KEY."},
        )

    response = requests.get(
        OPENWEATHER_URL,
        params={"q": city, "appid": api_key, "units": "metric"},
        timeout=10,
    )

    if response.status_code == 404:
        return JSONResponse(status_code=404, content={"error": f"City '{city}' not found."})
    if response.status_code != 200:
        return JSONResponse(
            status_code=502,
            content={"error": "Weather provider error.", "details": response.text},
        )

    data = response.json()
    return {
        "city": data.get("name", city),
        "temperature_c": data["main"]["temp"],
    }


@app.get("/api/roll")
def roll_dice():
    return {"dice": [random.randint(1, 6), random.randint(1, 6)]}
