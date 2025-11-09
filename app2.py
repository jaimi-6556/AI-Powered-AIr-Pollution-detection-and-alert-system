import streamlit as st
import pandas as pd
import joblib
import matplotlib.pyplot as plt
from datetime import timedelta

# ==========================
# Load Model & Data
# ==========================
st.title("AI-Powered Air Pollution Detection & Alert System 🌫️🚨")

# Load saved Random Forest model
model = joblib.load("aqi_prediction_model.pkl")

# Load dataset
df = pd.read_csv("delhi2024.csv")
df["Timestamp"] = pd.to_datetime(df["Timestamp"])
df = df.sort_values(by="Timestamp")

# ==========================
# Sidebar Filters
# ==========================
st.sidebar.header("Filter Options")
pollutant = st.sidebar.selectbox(
    "Select Pollutant",
    ["PM2.5 (µg/m³)", "PM10 (µg/m³)", "NO2 (µg/m³)", "CO (mg/m³)", "Ozone (µg/m³)"]
)
start_date = st.sidebar.date_input("Start Date", df["Timestamp"].min().date())
end_date = st.sidebar.date_input("End Date", df["Timestamp"].max().date())

# Filter dataset
mask = (df["Timestamp"].dt.date >= start_date) & (df["Timestamp"].dt.date <= end_date)
filtered_df = df[mask].copy()

# ==========================
# Predict AQI for Selected Range
# ==========================
X_filtered = filtered_df[
    ["PM2.5 (µg/m³)", "PM10 (µg/m³)", "NO2 (µg/m³)", "CO (mg/m³)", "Ozone (µg/m³)"]
]
filtered_df["Predicted_AQI"] = model.predict(X_filtered)

# ==========================
# AQI Classification
# ==========================
def classify_aqi(aqi):
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Moderate"
    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups"
    elif aqi <= 200:
        return "Unhealthy"
    elif aqi <= 300:
        return "Very Unhealthy"
    else:
        return "Hazardous"

filtered_df["AQI_Level"] = filtered_df["Predicted_AQI"].apply(classify_aqi)

# ==========================
# Pollutant Trend Chart
# ==========================
st.subheader(f"{pollutant} Levels Over Time")
plt.figure(figsize=(10, 5))
plt.plot(filtered_df["Timestamp"], filtered_df[pollutant], color="blue", label=pollutant)
plt.xlabel("Date")
plt.ylabel(pollutant)
plt.legend()
st.pyplot(plt)

# ==========================
# Predicted AQI Trend Chart
# ==========================
st.subheader("Predicted AQI Over Time")
plt.figure(figsize=(10, 5))
plt.plot(filtered_df["Timestamp"], filtered_df["Predicted_AQI"], color="red", label="Predicted AQI")
plt.xlabel("Date")
plt.ylabel("AQI")
plt.legend()
st.pyplot(plt)

# ==========================
# Data Table
# ==========================
st.subheader("Data & Predictions")
st.dataframe(filtered_df[["Timestamp", pollutant, "Predicted_AQI", "AQI_Level"]])

# ==========================
# Current Alerts
# ==========================
st.subheader("🚨 Current Alerts (Selected Range)")
alerts = filtered_df[filtered_df["AQI_Level"].isin(["Unhealthy", "Very Unhealthy", "Hazardous"])]

if not alerts.empty:
    for _, row in alerts.iterrows():
        st.error(f"{row['Timestamp'].date()} - {row['AQI_Level']} AQI ({row['Predicted_AQI']:.1f})")
else:
    st.success("No severe alerts in this range ✅")

# ==========================
# 7-Day Future Forecast
# ==========================
st.subheader("🔮 7-Day Future AQI Forecast")

# Use the last available feature row for forecasting
last_features = df[
    ["PM2.5 (µg/m³)", "PM10 (µg/m³)", "NO2 (µg/m³)", "CO (mg/m³)", "Ozone (µg/m³)"]
].iloc[-1:].copy()

future_dates = pd.date_range(df["Timestamp"].max() + timedelta(days=1), periods=7)
future_preds = [model.predict(last_features)[0] for _ in range(7)]

future_df = pd.DataFrame({
    "Date": future_dates,
    "Predicted_AQI": future_preds
})
future_df["AQI_Level"] = future_df["Predicted_AQI"].apply(classify_aqi)

# Plot forecast
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(future_df["Date"], future_df["Predicted_AQI"], marker="o", color="green", linewidth=2)
ax.set_xlabel("Date")
ax.set_ylabel("Predicted AQI")
ax.set_title("7-Day Forecasted AQI")
st.pyplot(fig)

# ==========================
# Future Alerts
# ==========================
st.subheader("🚨 Forecast Alerts (Next 7 Days)")
future_alerts = future_df[future_df["AQI_Level"].isin(["Unhealthy", "Very Unhealthy", "Hazardous"])]

if not future_alerts.empty:
    for _, row in future_alerts.iterrows():
        st.warning(f"{row['Date'].date()} - {row['AQI_Level']} AQI ({row['Predicted_AQI']:.1f})")
else:
    st.success("No severe AQI expected in the next 7 days ✅")
