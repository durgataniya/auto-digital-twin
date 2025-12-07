# dashboard.py

import time
import pandas as pd
import streamlit as st

CSV_PATH = "cardata.csv"

st.set_page_config(page_title="Auto Digital Twin Dashboard", layout="wide")
st.title("Automobile Digital Twin Dashboard")

refresh_sec = st.sidebar.slider("Refresh every (seconds)", 1, 10, 3)

placeholder = st.empty()

while True:
    try:
        df = pd.read_csv(CSV_PATH)
    except FileNotFoundError:
        st.warning("cardata.csv not found. Run simulation.py first.")
        time.sleep(refresh_sec)
        continue

    with placeholder.container():
        latest = df.iloc[-1]

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Speed (km/h)", f"{latest['speed_kmh']:.1f}")
        col2.metric("Fuel (%)", f"{latest['fuel_percent']:.1f}")
        col3.metric("Engine Temp (°C)", f"{latest['engine_temp_c']:.1f}")
        col4.metric("Engine Health", f"{latest['engine_health']:.3f}")

        st.subheader("Time Series")
        c1, c2 = st.columns(2)

        with c1:
            st.line_chart(df[["time_s", "speed_kmh"]].set_index("time_s"))
            st.line_chart(df[["time_s", "fuel_percent"]].set_index("time_s"))

        with c2:
            st.line_chart(df[["time_s", "engine_temp_c"]].set_index("time_s"))
            st.line_chart(df[["time_s", "engine_health"]].set_index("time_s"))

    time.sleep(refresh_sec)
