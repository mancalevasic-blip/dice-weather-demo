import random
import time

import requests
import streamlit as st

DICE_FACES = ["⚀", "⚁", "⚂", "⚃", "⚄", "⚅"]
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

st.set_page_config(page_title="Dice & Weather Demo", page_icon="🎲")


def fetch_temperature(city: str):
    try:
        geo_response = requests.get(
            GEOCODING_URL, params={"name": city, "count": 1}, timeout=10
        )
    except requests.RequestException as exc:
        return None, f"Could not reach the geocoding service: {exc}"

    if geo_response.status_code != 200:
        return None, "Geocoding provider error."

    geo_results = geo_response.json().get("results")
    if not geo_results:
        return None, f"City '{city}' not found."

    location = geo_results[0]

    try:
        forecast_response = requests.get(
            FORECAST_URL,
            params={
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current_weather": "true",
            },
            timeout=10,
        )
    except requests.RequestException as exc:
        return None, f"Could not reach the weather service: {exc}"

    if forecast_response.status_code != 200:
        return None, "Weather provider error."

    current_weather = forecast_response.json()["current_weather"]
    return {"city": location["name"], "temperature_c": current_weather["temperature"]}, None


st.title("Dice & Weather Demo")
st.caption("Pure-Python Streamlit version of the dice roller + weather lookup demo.")

st.header("🎲 Dice Roller")
dice_placeholder = st.empty()

if "dice" not in st.session_state:
    st.session_state.dice = (1, 1)


def render_dice(d1, d2):
    sum_value = d1 + d2
    dice_placeholder.markdown(
        f"""
        <div style="text-align:center; font-size:4rem; line-height:1;">
            {DICE_FACES[d1 - 1]}&nbsp;&nbsp;{DICE_FACES[d2 - 1]}
        </div>
        <p style="text-align:center; font-size:1.1rem;">
            Result: <strong>{d1}</strong> + <strong>{d2}</strong> = <strong>{sum_value}</strong>
        </p>
        """,
        unsafe_allow_html=True,
    )


render_dice(*st.session_state.dice)

if st.button("Roll dice"):
    for _ in range(8):
        render_dice(random.randint(1, 6), random.randint(1, 6))
        time.sleep(0.08)
    final_roll = (random.randint(1, 6), random.randint(1, 6))
    st.session_state.dice = final_roll
    render_dice(*final_roll)

st.divider()

st.header("🌤️ Weather Lookup")

# st.form submits both on pressing Enter inside the text_input and on clicking
# the submit button, which matches the "Enter OR button" requirement exactly.
with st.form("weather_form"):
    city = st.text_input("Enter a city name")
    submitted = st.form_submit_button("Get temperature")

if submitted and city.strip():
    result, error = fetch_temperature(city.strip())
    if error:
        st.error(error)
    else:
        st.success(f"Current temperature in **{result['city']}**: **{result['temperature_c']}°C**")
