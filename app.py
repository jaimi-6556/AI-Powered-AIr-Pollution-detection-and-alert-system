# streamlit_model_comparison.py
import streamlit as st
import pandas as pd
import numpy as np
import joblib
from math import sqrt
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from statsmodels.tsa.arima.model import ARIMA
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
import matplotlib.pyplot as plt

# ==========================
# Load Dataset & Model
# ==========================
st.title("🤖 AQI Model Comparison & Forecasting")

df = pd.read_csv("my_data.csv")
df["Timestamp"] = pd.to_datetime(df["Timestamp"])
df = df.sort_values(by="Timestamp")

# Features
features = ["PM2.5 (µg/m³)", "PM10 (µg/m³)", "NO2 (µg/m³)", "CO (mg/m³)", "Ozone (µg/m³)"]
X = df[features]

# Check if AQI column exists
if "AQI" not in df.columns:
    st.error("CSV must contain an 'AQI' column for model comparison.")
    st.stop()
y = df["AQI"]

# Split
split_index = int(len(df) * 0.8)
X_train, X_test = X.iloc[:split_index], X.iloc[split_index:]
y_train, y_test = y.iloc[:split_index], y.iloc[split_index:]

# ==========================
# Random Forest
# ==========================
rf_model = joblib.load("aqi_prediction_model.pkl")
y_pred_rf = rf_model.predict(X_test)

rf_mae = mean_absolute_error(y_test, y_pred_rf)
rf_rmse = sqrt(mean_squared_error(y_test, y_pred_rf))
rf_r2 = r2_score(y_test, y_pred_rf)

# ==========================
# ARIMA
# ==========================
train_arima, test_arima = y.iloc[:split_index], y.iloc[split_index:]
arima_model = ARIMA(train_arima, order=(5,1,0))
arima_fit = arima_model.fit()
y_pred_arima = arima_fit.forecast(steps=len(test_arima))

arima_mae = mean_absolute_error(test_arima, y_pred_arima)
arima_rmse = sqrt(mean_squared_error(test_arima, y_pred_arima))
arima_r2 = r2_score(test_arima, y_pred_arima)

# Forecast future AQI for next 7 days
future_arima = arima_fit.forecast(steps=7)

# ==========================
# LSTM
# ==========================
scaler = MinMaxScaler(feature_range=(0, 1))
scaled_aqi = scaler.fit_transform(y.values.reshape(-1,1))

def create_sequences(data, seq_length):
    X_seq, y_seq = [], []
    for i in range(len(data) - seq_length):
        X_seq.append(data[i:i+seq_length])
        y_seq.append(data[i+seq_length])
    return np.array(X_seq), np.array(y_seq)

seq_len = 30
X_lstm, y_lstm = create_sequences(scaled_aqi, seq_len)
train_size = int(len(X_lstm)*0.8)
X_train_lstm, X_test_lstm = X_lstm[:train_size], X_lstm[train_size:]
y_train_lstm, y_test_lstm = y_lstm[:train_size], y_lstm[train_size:]

lstm_model = Sequential()
lstm_model.add(LSTM(50, return_sequences=True, input_shape=(seq_len, 1)))
lstm_model.add(LSTM(50))
lstm_model.add(Dense(1))
lstm_model.compile(optimizer="adam", loss="mean_squared_error")
lstm_model.fit(X_train_lstm, y_train_lstm, epochs=10, batch_size=32, verbose=0)

y_pred_lstm = lstm_model.predict(X_test_lstm, verbose=0)
y_pred_lstm_rescaled = scaler.inverse_transform(y_pred_lstm)
y_test_rescaled = scaler.inverse_transform(y_test_lstm)

lstm_mae = mean_absolute_error(y_test_rescaled, y_pred_lstm_rescaled)
lstm_rmse = sqrt(mean_squared_error(y_test_rescaled, y_pred_lstm_rescaled))
lstm_r2 = r2_score(y_test_rescaled, y_pred_lstm_rescaled)

# ==========================
# Future LSTM Forecast (FIXED)
# ==========================
last_seq = scaled_aqi[-seq_len:].reshape(1, seq_len, 1)
future_lstm = []

for _ in range(7):
    pred = lstm_model.predict(last_seq, verbose=0)   # shape (1,1)
    future_lstm.append(pred[0,0])

    # reshape pred -> (1,1,1)
    pred_reshaped = pred.reshape(1,1,1)

    # slide the window
    last_seq = np.concatenate([last_seq[:,1:,:], pred_reshaped], axis=1)

future_lstm_rescaled = scaler.inverse_transform(np.array(future_lstm).reshape(-1,1))

# ==========================
# Results Table
# ==========================
results = pd.DataFrame({
    "Model": ["Random Forest", "ARIMA", "LSTM"],
    "MAE": [rf_mae, arima_mae, lstm_mae],
    "RMSE": [rf_rmse, arima_rmse, lstm_rmse],
    "R² Score": [rf_r2, arima_r2, lstm_r2]
})

st.subheader("📋 Model Performance Comparison")
st.dataframe(results.style.highlight_min(color="lightgreen", subset=["MAE","RMSE"])
                            .highlight_max(color="lightblue", subset=["R² Score"]))

# ==========================
# Actual vs Predicted Plot
# ==========================
st.subheader("📊 Actual vs Predicted AQI")
fig, ax = plt.subplots(figsize=(10,5))
ax.plot(df["Timestamp"].iloc[split_index:], y_test, label="Actual AQI", color="black")
ax.plot(df["Timestamp"].iloc[split_index:], y_pred_rf, label="RF Predicted", color="blue")
ax.plot(df["Timestamp"].iloc[split_index:], y_pred_arima, label="ARIMA Predicted", color="red")
ax.plot(df["Timestamp"].iloc[-len(y_pred_lstm_rescaled):], y_pred_lstm_rescaled, label="LSTM Predicted", color="green")
ax.set_xlabel("Date")
ax.set_ylabel("AQI")
ax.legend()
st.pyplot(fig)

# ==========================
# Future Forecast Plot
# ==========================
st.subheader("🔮 7-Day AQI Forecast")
future_dates = pd.date_range(df["Timestamp"].max()+pd.Timedelta(days=1), periods=7)
fig2, ax2 = plt.subplots(figsize=(10,5))
ax2.plot(future_dates, future_arima, label="ARIMA Forecast", marker='o', color="red")
ax2.plot(future_dates, future_lstm_rescaled, label="LSTM Forecast", marker='o', color="green")
ax2.set_xlabel("Date")
ax2.set_ylabel("AQI")
ax2.legend()
st.pyplot(fig2)

st.success("✅ Model comparison and 7-day forecast complete!")
