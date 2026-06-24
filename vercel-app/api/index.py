import random

import requests
from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI()

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


@app.get("/api/weather")
def get_weather(city: str):
    geo_response = requests.get(
        GEOCODING_URL, params={"name": city, "count": 1}, timeout=10
    )
    if geo_response.status_code != 200:
        return JSONResponse(
            status_code=502,
            content={"error": "Geocoding provider error.", "details": geo_response.text},
        )

    geo_results = geo_response.json().get("results")
    if not geo_results:
        return JSONResponse(status_code=404, content={"error": f"City '{city}' not found."})

    location = geo_results[0]

    forecast_response = requests.get(
        FORECAST_URL,
        params={
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current_weather": "true",
        },
        timeout=10,
    )
    if forecast_response.status_code != 200:
        return JSONResponse(
            status_code=502,
            content={"error": "Weather provider error.", "details": forecast_response.text},
        )

    current_weather = forecast_response.json()["current_weather"]
    return {
        "city": location["name"],
        "temperature_c": current_weather["temperature"],
    }


@app.get("/api/roll")
def roll_dice():
    return {"dice": [random.randint(1, 6), random.randint(1, 6)]}
