import os
import random
import time

import requests
import streamlit as st

DICE_FACES = ["⚀", "⚁", "⚂", "⚃", "⚄", "⚅"]
OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"

st.set_page_config(page_title="Dice & Weather Demo", page_icon="🎲")


def get_api_key():
    # Works locally via .streamlit/secrets.toml and on Streamlit Cloud via App Secrets.
    return st.secrets.get("OPENWEATHER_API_KEY", os.environ.get("OPENWEATHER_API_KEY"))


def fetch_temperature(city: str):
    api_key = get_api_key()
    if not api_key:
        return None, "Server is missing OPENWEATHER_API_KEY."

    try:
        response = requests.get(
            OPENWEATHER_URL,
            params={"q": city, "appid": api_key, "units": "metric"},
            timeout=10,
        )
    except requests.RequestException as exc:
        return None, f"Could not reach the weather service: {exc}"

    if response.status_code == 404:
        return None, f"City '{city}' not found."
    if response.status_code != 200:
        return None, "Weather provider error."

    data = response.json()
    return {"city": data.get("name", city), "temperature_c": data["main"]["temp"]}, None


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
