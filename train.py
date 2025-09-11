import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import IsolationForest
import joblib

# 1. Load CSV
df = pd.read_csv("fake_logins_fixed.csv")

# 2. Encode categorical columns
enc_country = LabelEncoder()
df["country_code"] = enc_country.fit_transform(df["country"])

enc_device = LabelEncoder()
df["device_code"] = enc_device.fit_transform(df["device"])

# 3. Select only numeric features
features = df[[
    "hour_of_day",
    "country_code",
    "device_code",
    "vpn_used",
    "session_duration",
    "login_result",
    "ip_change"
]]

# 4. Train Isolation Forest
model = IsolationForest(contamination=0.07, random_state=42)
model.fit(features)

# 5. Save model
joblib.dump(model, "model.pkl")

print(" Model trained and saved as model.pkl")
