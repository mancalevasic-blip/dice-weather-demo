import random
import time

import requests
import streamlit as st

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Cube rotation (degrees, normalized to [0, 360)) that brings each value's
# face to the front. Mirrors the React/Vercel version's dice geometry.
FACE_ANGLES = {
    1: (0, 0),
    2: (0, 90),
    3: (90, 0),
    4: (270, 0),
    5: (0, 270),
    6: (0, 180),
}

DOT_LAYOUTS = {
    1: ["g"],
    2: ["a", "b"],
    3: ["a", "g", "b"],
    4: ["a", "c", "d", "b"],
    5: ["a", "c", "d", "b", "g"],
    6: ["a", "c", "d", "b", "e", "f"],
}

DIE_CSS = """
<style>
.die-scene { width: 64px; height: 64px; perspective: 320px; display: inline-block; }
.die-cube { position: relative; width: 100%; height: 100%; transform-style: preserve-3d; }
.die-face {
  position: absolute; width: 64px; height: 64px; box-sizing: border-box; padding: 9px;
  display: grid; grid-template-columns: 1fr 1fr 1fr; grid-template-rows: 1fr 1fr 1fr;
  grid-template-areas: "a . c" "e g f" "d . b";
  background: linear-gradient(145deg, #fcfcfc, #c9ced6); border-radius: 12px;
  box-shadow: inset 0 2px 3px rgba(255,255,255,.8), inset 0 -4px 6px rgba(0,0,0,.18), 0 6px 10px rgba(0,0,0,.35);
}
.face-front { transform: translateZ(32px); }
.face-back { transform: rotateY(180deg) translateZ(32px); }
.face-right { transform: rotateY(270deg) translateZ(32px); }
.face-left { transform: rotateY(90deg) translateZ(32px); }
.face-top { transform: rotateX(270deg) translateZ(32px); }
.face-bottom { transform: rotateX(90deg) translateZ(32px); }
.pip {
  width: 10px; height: 10px; border-radius: 50%; align-self: center; justify-self: center;
  background: radial-gradient(circle at 35% 35%, #4b5563, #0f172a 70%);
}
</style>
"""


def die_face_html(value, face_class):
    pips = "".join(f'<span class="pip" style="grid-area:{a}"></span>' for a in DOT_LAYOUTS[value])
    return f'<div class="die-face {face_class}">{pips}</div>'


def die_html(rotation_x, rotation_y):
    faces = (
        die_face_html(1, "face-front")
        + die_face_html(6, "face-back")
        + die_face_html(2, "face-right")
        + die_face_html(5, "face-left")
        + die_face_html(3, "face-top")
        + die_face_html(4, "face-bottom")
    )
    return (
        '<div class="die-scene"><div class="die-cube" '
        f'style="transform: rotateX({rotation_x}deg) rotateY({rotation_y}deg)">{faces}</div></div>'
    )


st.set_page_config(page_title="Dice & Weather Demo", page_icon="🎲")
st.markdown(DIE_CSS, unsafe_allow_html=True)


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


def render_dice(d1, d2, rot1=None, rot2=None):
    rot1 = rot1 or FACE_ANGLES[d1]
    rot2 = rot2 or FACE_ANGLES[d2]
    sum_value = d1 + d2
    dice_placeholder.markdown(
        f"""
        <div style="display:flex; justify-content:center; gap:2.5rem; margin:1rem 0;">
            {die_html(*rot1)}
            {die_html(*rot2)}
        </div>
        <p style="text-align:center; font-size:1.1rem;">
            Result: <strong>{d1}</strong> + <strong>{d2}</strong> = <strong>{sum_value}</strong>
        </p>
        """,
        unsafe_allow_html=True,
    )


render_dice(*st.session_state.dice)

if st.button("Roll dice"):
    for _ in range(10):
        render_dice(
            *st.session_state.dice,
            rot1=(random.randint(0, 359), random.randint(0, 359)),
            rot2=(random.randint(0, 359), random.randint(0, 359)),
        )
        time.sleep(0.07)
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
