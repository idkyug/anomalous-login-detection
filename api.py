from fastapi import FastAPI
import sqlite3
import pandas as pd
import joblib

# ------------------------------
# Load trained model
# ------------------------------
model = joblib.load("model.pkl")

# ------------------------------
# Create FastAPI app
# ------------------------------
app = FastAPI()

# ------------------------------
# Preprocessing function
# ------------------------------
def preprocess(df):
    # Map categorical fields to numeric (same mapping used in training)
    country_map = {"India": 0, "USA": 1, "Russia": 2, "Germany": 3, "Brazil": 4}
    device_map = {"Windows": 0, "iPhone": 1, "Android": 2, "Mac": 3}

    df["country_code"] = df["country"].map(country_map)
    df["device_code"] = df["device"].map(device_map)

    # Select only numeric features
    features = df[[
        "hour_of_day", "country_code", "device_code",
        "vpn_used", "session_duration", "login_result", "ip_change"
    ]]
    return features

# ------------------------------
# API Route
# ------------------------------
@app.get("/stream_logins")
def stream_logins():
    # Connect to SQLite DB
    conn = sqlite3.connect("logins.db")
    df = pd.read_sql_query("SELECT * FROM logins", conn)
    conn.close()

    # Only add id if missing
    if "id" not in df.columns:
        df.reset_index(inplace=True)
        df.rename(columns={"index": "id"}, inplace=True)

    # ✅ Preprocess all rows at once
    features = preprocess(df)

    # ✅ Predict all at once
    predictions = model.predict(features)

    # ✅ Build results faster (no row-by-row model calls)
    results = []
    for i, row in df.iterrows():
        result = {
            "id": int(row["id"]),
            "username": row["username"],
            "country": row["country"],
            "device": row["device"],
            "prediction": "Normal" if predictions[i] == 1 else "Suspicious"
        }
        results.append(result)

    return results

