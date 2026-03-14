import streamlit as st
import pandas as pd
import pickle
import plotly.graph_objects as go


# ---------------------------------------------------
# LOAD MODEL
# ---------------------------------------------------

def load_model():
    with open("../models/energy_model.pkl", "rb") as f:
        model = pickle.load(f)
    return model


model = load_model()


# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------

st.set_page_config(page_title="Energy Consumption Forecast", layout="wide")

st.title("⚡ AI Energy Consumption Prediction Dashboard")
st.write("Predict upcoming building energy consumption based on environmental conditions.")




# ---------------------------------------------------
# SIDEBAR INPUTS
# ---------------------------------------------------

st.sidebar.header("Input Parameters")

mode = st.sidebar.radio(
    "Prediction Mode",
    ["Hourly Prediction", "Daily Forecast"]
)

T_out = st.sidebar.slider("Outdoor Temperature (°C)", 0, 40, 25)
RH_out = st.sidebar.slider("Outdoor Humidity (%)", 0, 100, 50)
Windspeed = st.sidebar.slider("Wind Speed (m/s)", 0, 20, 5)
Visibility = st.sidebar.slider("Visibility (km)", 0, 100, 40)

building_size = st.sidebar.slider("Building Size (sq ft)", 500, 5000, 2000)
scaled_energy = st.sidebar.slider("Base Energy Scaling (Wh)", 50, 500, 200)

if mode == "Hourly Prediction":
    hour = st.sidebar.slider("Hour of Day", 0, 23, 12)
else:
    hour = 0

day = st.sidebar.slider("Day of Month", 1, 31, 15)
month = st.sidebar.slider("Month", 1, 12, 6)

st.sidebar.write("Adjust values to simulate energy demand")

st.divider()


# ---------------------------------------------------
# SYSTEM METRICS
# ---------------------------------------------------

col1, col2, col3 = st.columns(3)

col1.metric("System Type", "Smart Building")
col2.metric("Model", "Random Forest")
col3.metric("Prediction Mode", mode)

st.divider()


# ---------------------------------------------------
# CREATE INPUT DATAFRAME
# ---------------------------------------------------

def create_input_dataframe():

    return pd.DataFrame({
        "lights":[20],
        "T1":[25], "RH_1":[50],
        "T2":[25], "RH_2":[50],
        "T3":[25], "RH_3":[50],
        "T4":[25], "RH_4":[50],
        "T5":[25], "RH_5":[50],
        "T6":[25], "RH_6":[50],
        "T7":[25], "RH_7":[50],
        "T8":[25], "RH_8":[50],
        "T9":[25], "RH_9":[50],
        "T_out":[T_out],
        "Press_mm_hg":[760],
        "RH_out":[RH_out],
        "Windspeed":[Windspeed],
        "Visibility":[Visibility],
        "Tdewpoint":[15],
        "hour":[hour],
        "day":[day],
        "month":[month],
        "building_size":[building_size],
        "scaled_energy":[scaled_energy]
    })


input_data = create_input_dataframe()


# ---------------------------------------------------
# ENERGY GAUGE
# ---------------------------------------------------

def show_energy_gauge(value):

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={'text': "Predicted Energy Demand (Wh)"},
        gauge={
            'axis': {'range': [0, 600]},
            'bar': {'color': "orange"},
            'steps': [
                {'range': [0, 200], 'color': "green"},
                {'range': [200, 400], 'color': "yellow"},
                {'range': [400, 600], 'color': "red"}
            ]
        }
    ))

    st.plotly_chart(fig, use_container_width=True)


# ---------------------------------------------------
# HOURLY PREDICTION
# ---------------------------------------------------

if mode == "Hourly Prediction":

    st.subheader("🔮 Hourly Energy Prediction")

    if st.button("Predict Energy Consumption"):

        prediction = model.predict(input_data)[0]

        st.success(f"Predicted Energy Consumption: {prediction:.2f} Wh")

        show_energy_gauge(prediction)

        st.divider()

        st.subheader("⚡ Energy Insight")

        if prediction > 400:
            st.warning("High energy demand expected. Reduce heavy appliance usage.")
        elif prediction > 200:
            st.info("Moderate energy consumption predicted.")
        else:
            st.success("Low energy consumption predicted. System running efficiently.")


# ---------------------------------------------------
# DAILY FORECAST
# ---------------------------------------------------

if mode == "Daily Forecast":

    st.subheader("📅 Daily Energy Forecast")

    if st.button("Forecast Full Day Energy"):

        predictions = []

        for h in range(24):
            temp_df = input_data.copy()
            temp_df["hour"] = h
            pred = model.predict(temp_df)[0]
            predictions.append(pred)

        total_energy = sum(predictions)

        st.success(f"Total Predicted Energy for Today: {total_energy:.2f} Wh")

        daily_df = pd.DataFrame({
            "Hour": list(range(24)),
            "Energy": predictions
        })

        st.subheader("Hourly Energy Forecast")

        daily_df["Hour_Label"] = daily_df["Hour"].apply(
            lambda x: f"{12 if x % 12 == 0 else x % 12} {'AM' if x < 12 else 'PM'}"
        )

        forecast_df = daily_df.set_index("Hour_Label")
        st.line_chart(forecast_df["Energy"])

        peak_hour = daily_df.loc[daily_df["Energy"].idxmax(), "Hour"]

        hour_display = peak_hour % 12
        hour_display = 12 if hour_display == 0 else hour_display
        period = "AM" if peak_hour < 12 else "PM"

        st.warning(f"⚡ Peak Energy Demand Expected at {hour_display} {period}")


        # ---------------------------------------------------
        # OPTIMIZATION SUGGESTIONS
        # ---------------------------------------------------

        st.divider()
        st.subheader("⚙️ Energy Optimization Suggestions")

        cost_per_kwh = 0.12
        estimated_cost = (total_energy / 1000) * cost_per_kwh

        st.metric("Estimated Energy Cost for Today ($)", f"{estimated_cost:.2f}")

        if total_energy > 8000:
            st.warning("High energy consumption predicted today.")
            st.write("- Reduce HVAC usage during peak hours")
            st.write("- Turn off unnecessary lighting")
            st.write("- Delay heavy appliances to off‑peak hours")

        elif total_energy > 4000:
            st.info("Moderate energy consumption expected.")
            st.write("- Optimize thermostat settings")
            st.write("- Use automated lighting schedules")

        else:
            st.success("Energy consumption is efficient today.")
            st.write("- Maintain current energy usage patterns")

        st.subheader("Peak Hour Load Shifting")

        st.write(f"Peak demand occurs around **{hour_display} {period}**.")
        st.write("- Avoid running heavy appliances during peak hour")
        st.write("- Schedule washing machines or EV charging later")
        st.write("- Pre‑cool or pre‑heat buildings before peak time")

        st.subheader("Best Time for Heavy Appliance Usage")

        lowest_hour = daily_df.loc[daily_df["Energy"].idxmin(), "Hour"]

        best_hour = lowest_hour % 12
        best_hour = 12 if best_hour == 0 else best_hour
        best_period = "AM" if lowest_hour < 12 else "PM"

        st.success(f"Best time to run heavy appliances: **{best_hour} {best_period}**")


# ---------------------------------------------------
# HISTORICAL GRAPH
# ---------------------------------------------------

st.divider()

st.subheader("📊 Daily Energy Consumption Trend (Jan–May 2016)")

df = pd.read_csv("../data/processed_energy_data.csv")

df["date"] = pd.to_datetime(df["date"])

daily_energy = df.groupby(df["date"].dt.date)["Appliances"].sum()

st.line_chart(daily_energy.rename("Daily Energy Consumption (Wh)"))
