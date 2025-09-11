import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

# ------------------------------
# Page Config
# ------------------------------
st.set_page_config(page_title="Anomalous Login Detection", layout="wide")
st.title("🔐 AI for Detecting Anomalous Logins in Cloud Environments")

# ------------------------------
# Load Data
# ------------------------------
@st.cache_data
def load_data():
    # Replace with real data or API later
    return pd.DataFrame({
        "User": ["Alice", "Bob", "Charlie", "Alice", "Eve", "John"],
        "Location": ["India", "USA", "Germany", "India", "Russia", "Brazil"],
        "Device": ["Windows", "iPhone", "Linux", "Mac", "Unknown", "Android"],
        "Time": ["10:10", "02:30", "11:00", "23:45", "03:15", "14:22"],
        "Risk Score": [0.2, 0.8, 0.1, 0.3, 0.95, 0.6]
    })

data = load_data()

# ------------------------------
# Sidebar Navigation
# ------------------------------
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Alerts", "Analytics"])

# ------------------------------
# Dashboard Page
# ------------------------------
if page == "Dashboard":
    st.subheader("🌍 Recent Login Attempts")

    m = folium.Map(location=[20, 0], zoom_start=2)
    coords = {
        "India": [20.59, 78.96],
        "USA": [37.09, -95.71],
        "Germany": [51.16, 10.45],
        "Russia": [61.52, 105.31],
        "Brazil": [-14.23, -51.92]
    }

    for i, row in data.iterrows():
        folium.CircleMarker(
            location=coords.get(row["Location"], [0, 0]),
            radius=8,
            popup=f"👤 {row['User']} | Device: {row['Device']} | Risk: {row['Risk Score']}",
            color="red" if row["Risk Score"] > 0.7 else "green",
            fill=True,
        ).add_to(m)

    st_folium(m, width=700, height=500)

    st.write("✅ Green = Safe, 🔴 Red = Suspicious")

# ------------------------------
# Alerts Page
# ------------------------------
elif page == "Alerts":
    st.subheader("🚨 Suspicious Logins (Risk > 0.7)")

    threshold = st.slider("Risk Threshold", 0.0, 1.0, 0.7, 0.05)
    flagged = data[data["Risk Score"] > threshold]

    st.dataframe(flagged)

    for i, row in flagged.iterrows():
        st.warning(
            f"⚠️ Suspicious login: {row['User']} from {row['Location']} "
            f"on {row['Device']} (Risk: {row['Risk Score']})"
        )

    if st.button("Simulate User Feedback"):
        st.radio("Was this you?", ["✅ Yes, it was me", "❌ No, not me"])
        st.success("Feedback recorded!")

# ------------------------------
# Analytics Page
# ------------------------------
elif page == "Analytics":
    st.subheader("📊 Login Risk Distribution")

    st.bar_chart(data.set_index("User")["Risk Score"])

    st.subheader("📈 Risk Score Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Average Risk", round(data["Risk Score"].mean(), 2))
    col2.metric("Highest Risk", round(data["Risk Score"].max(), 2))
    col3.metric("Lowest Risk", round(data["Risk Score"].min(), 2))

    st.line_chart(data["Risk Score"])
