import streamlit as st
import pandas as pd
import requests
import time
import folium
from streamlit_folium import st_folium
from streamlit_autorefresh import st_autorefresh


# ------------------------------
# Page Config
# ------------------------------
st.set_page_config(page_title="Anomalous Login Detection", layout="wide")
st.title("🔐 AI for Detecting Anomalous Logins in Cloud Environments")

# ------------------------------
# API Endpoint (your FastAPI backend)
# ------------------------------
API_URL = "https://web-service-api-7xy7.onrender.com/stream_logins"

def fetch_data():
    try:
        response = requests.get(API_URL)
        if response.status_code == 200:
            return pd.DataFrame(response.json())
        else:
            st.error("❌ API request failed")
            return pd.DataFrame()
    except Exception as e:
        st.error(f"Error fetching API: {e}")
        return pd.DataFrame()

# ------------------------------
# Sidebar Navigation (read-only)
# ------------------------------
st.sidebar.title("📌 Navigation")
st.sidebar.markdown("Select a page to explore:")

# Selectbox: read-only by default
page = st.sidebar.selectbox(
    label="Go to",
    options=["Live Feed", "Dashboard", "Alerts", "Analytics", "About"],
    index=0  # Live Feed as default
)



# ------------------------------
# Dashboard Page
# ------------------------------
if page == "Dashboard":
    st.subheader("🌍 Login Dashboard Overview")

    df = fetch_data()
    if not df.empty:
        # ------------------------------
        # Metrics Row
        # ------------------------------
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Logins", len(df))
        col2.metric("Suspicious", len(df[df["prediction"] == "Suspicious"]))
        col3.metric("Normal", len(df[df["prediction"] == "Normal"]))
        col4.metric("Unique Users", df["username"].nunique())

        st.markdown("---")

        # ------------------------------
        # Top Suspicious Users & Countries
        # ------------------------------
        st.markdown("### 🔝 Top Suspicious Users & Countries")
        col1, col2 = st.columns(2)

        # Top 5 suspicious users
        top_users = df[df["prediction"]=="Suspicious"]["username"].value_counts().head(5)
        col1.bar_chart(top_users)

        # Top 5 risky countries
        top_countries = df[df["prediction"]=="Suspicious"]["country"].value_counts().head(5)
        col2.bar_chart(top_countries)

        st.markdown("---")

        # ------------------------------
        # Recent Suspicious Login Timeline
        # ------------------------------
        if "timestamp" in df.columns:
            st.markdown("### ⏱️ Suspicious Login Timeline (Hourly)")
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            timeline = df.groupby(df["timestamp"].dt.hour)["prediction"].apply(lambda x: (x=="Suspicious").sum())
            st.line_chart(timeline)

        # ------------------------------
        # Device Risk Breakdown
        # ------------------------------
        st.markdown("### 📱 Suspicious Logins by Device")
        import plotly.express as px
        device_risk = df[df["prediction"]=="Suspicious"]["device"].value_counts().reset_index()
        device_risk.columns = ["device","count"]
        fig = px.pie(device_risk, names="device", values="count", title="Suspicious Logins by Device")
        st.plotly_chart(fig)

        st.markdown("---")

        # ------------------------------
        # Suspicious Logins by Country Table (instead of map)
        # ------------------------------
        st.markdown("### 🌍 Suspicious Logins by Country")
        country_counts = df.groupby("country")["prediction"].apply(lambda x: (x=="Suspicious").sum()).sort_values(ascending=False)
        st.dataframe(country_counts.reset_index().rename(columns={"country":"Country","prediction":"Suspicious Logins"}), use_container_width=True)

        st.markdown("---")

        # ------------------------------
        # Quick Alerts
        # ------------------------------
        st.markdown("### 🚨 Quick Alerts")
        recent_suspicious = df[df["prediction"]=="Suspicious"].head(3)
        for _, row in recent_suspicious.iterrows():
            st.warning(f"{row['username']} | {row['country']} | {row['device']} | {row.get('timestamp','N/A')}")

        st.success("✅ Green = Safe, 🔴 Red = Suspicious")

# ------------------------------
# Alerts Page
# ------------------------------
elif page == "Alerts":
    st.subheader("🚨 Suspicious Login Alerts")

    df = fetch_data()
    if not df.empty:
        flagged = df[df["prediction"] == "Suspicious"]

        # ------------------------------
        # Summary Metrics
        # ------------------------------
        st.markdown("### 📊 Summary")
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Suspicious Logins", len(flagged))
        col2.metric("Affected Users", flagged["username"].nunique())
        col3.metric("Affected Countries", flagged["country"].nunique())

        st.markdown("---")

        # ------------------------------
        # Top Suspicious Users / Countries / Devices
        # ------------------------------
        st.markdown("### 🔝 Top Risk Factors")
        col1, col2, col3 = st.columns(3)
        top_users = flagged["username"].value_counts().head(5)
        top_countries = flagged["country"].value_counts().head(5)
        top_devices = flagged["device"].value_counts().head(5)

        col1.bar_chart(top_users)
        col2.bar_chart(top_countries)
        col3.bar_chart(top_devices)

        st.markdown("---")

        # ------------------------------
        # Most Critical Alerts
        # ------------------------------
        st.markdown("### ⚠️ Most Critical Alerts")
        for _, row in flagged.head(5).iterrows():
            st.warning(
                f"👤 **{row['username']}** from **{row['country']}** "
                f"on **{row['device']}** at **{row.get('timestamp','N/A')}**"
            )

        st.markdown("---")

        # ------------------------------
        # Detailed Table
        # ------------------------------
        with st.expander("📋 View All Suspicious Logins"):
            st.dataframe(flagged, use_container_width=True)

        # ------------------------------
        # Optional Map Visualization
        # ------------------------------
        st.markdown("### 🌐 Suspicious Logins Map")
        m = folium.Map(location=[20, 0], zoom_start=2)
        coords = {
            "India": [20.59, 78.96],
            "USA": [37.09, -95.71],
            "Germany": [51.16, 10.45],
            "Russia": [61.52, 105.31],
            "Brazil": [-14.23, -51.92]
        }

        for _, row in flagged.iterrows():
            folium.CircleMarker(
                location=coords.get(row["country"], [0, 0]),
                radius=8,
                popup=f"👤 {row['username']} | Device: {row['device']}",
                color="red",
                fill=True,
            ).add_to(m)

        st_folium(m, width=900, height=500)

# ------------------------------
# Analytics Page (Balanced & Attractive)
# ------------------------------
elif page == "Analytics":
    st.subheader("📊 Login Analytics & Trends")

    df = fetch_data()
    if not df.empty:
        import plotly.express as px
        import plotly.graph_objects as go

        # ------------------------------
        # Summary Metrics
        # ------------------------------
        st.markdown("### ⚡ Quick Metrics")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Logins", len(df), delta=None)
        col2.metric("Suspicious Logins", len(df[df["prediction"]=="Suspicious"]), delta=None)
        col3.metric("Normal Logins", len(df[df["prediction"]=="Normal"]), delta=None)
        col4.metric("Unique Users", df["username"].nunique(), delta=None)

        st.markdown("---")

        # ------------------------------
        # Login Trends Over Time
        # ------------------------------
        if "timestamp" in df.columns:
            st.markdown("### ⏱️ Login Trends Over Time")
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            total_trend = df.groupby(df["timestamp"].dt.hour).size()
            suspicious_trend = df[df["prediction"]=="Suspicious"].groupby(df["timestamp"].dt.hour).size()
            normal_trend = df[df["prediction"]=="Normal"].groupby(df["timestamp"].dt.hour).size()

            fig = go.Figure()
            fig.add_trace(go.Scatter(x=total_trend.index, y=total_trend.values, mode="lines+markers",
                                     name="Total Logins", line=dict(color="blue")))
            fig.add_trace(go.Scatter(x=suspicious_trend.index, y=suspicious_trend.values, mode="lines+markers",
                                     name="Suspicious Logins", line=dict(color="red")))
            fig.add_trace(go.Scatter(x=normal_trend.index, y=normal_trend.values, mode="lines+markers",
                                     name="Normal Logins", line=dict(color="green")))
            fig.update_layout(title="Hourly Login Trends", xaxis_title="Hour", yaxis_title="Number of Logins",
                              template="plotly_white", legend=dict(orientation="h"))
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # ------------------------------
        # Logins by Country
        # ------------------------------
        st.markdown("### 🌍 Logins by Country")
        country_counts = df["country"].value_counts().reset_index()
        country_counts.columns = ["Country", "Total Logins"]
        fig = px.bar(country_counts, x="Country", y="Total Logins", text="Total Logins",
                     color="Total Logins", color_continuous_scale=px.colors.sequential.Blues)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # ------------------------------
        # Logins by Device
        # ------------------------------
        st.markdown("### 📱 Logins by Device Type")
        device_counts = df["device"].value_counts().reset_index()
        device_counts.columns = ["Device", "Total Logins"]
        fig = px.bar(device_counts, x="Device", y="Total Logins", text="Total Logins",
                     color="Total Logins", color_continuous_scale=px.colors.sequential.Teal)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # ------------------------------
        # Suspicious vs Normal Pie Chart
        # ------------------------------
        st.markdown("### ⚖️ Login Status Distribution")
        status_counts = df["prediction"].value_counts().reset_index()
        status_counts.columns = ["Status","Count"]
        fig = px.pie(status_counts, names="Status", values="Count",
                     color="Status", color_discrete_map={"Suspicious":"red","Normal":"green"},
                     hole=0.4, title="Normal vs Suspicious Logins")
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # ------------------------------
        # Country + Device Table
        # ------------------------------
        st.markdown("### 📋 Logins by Country & Device")
        table = df.groupby(["country","device"]).size().reset_index(name="Count")
        st.dataframe(table.sort_values(by="Count", ascending=False), use_container_width=True)

# ------------------------------
# Live Feed Page
# ------------------------------
elif page == "Live Feed":
    st.subheader("⏱️ Live Streaming Logins (updates every 2 sec)")

    if "displayed_data" not in st.session_state:
        st.session_state.displayed_data = pd.DataFrame()
        st.session_state.counter = 0

    # Auto-refresh every 2 sec
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=2000, key="livefeed_refresh")

    df = fetch_data()
    if not df.empty:
        # Pick the next row
        next_row = df.iloc[[st.session_state.counter % len(df)]]
        st.session_state.displayed_data = pd.concat(
            [st.session_state.displayed_data, next_row], ignore_index=True
        )
        st.session_state.counter += 1

        # ------------------------------
        # Latest Login Metrics
        # ------------------------------
        latest = next_row.iloc[0]
        st.markdown("### 🔔 Latest Login Attempt")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Username", latest["username"])
        col2.metric("Country", latest["country"])
        col3.metric("Device", latest["device"])
        col4.metric("Status", latest["prediction"], delta=None if latest["prediction"]=="Normal" else "⚠️ Suspicious", delta_color="inverse")

        # Color highlight for latest login row
        if latest["prediction"]=="Suspicious":
            st.markdown(f"<div style='color:red; font-weight:bold;'>⚠️ Suspicious Login Detected!</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div style='color:green; font-weight:bold;'>✅ Normal Login</div>", unsafe_allow_html=True)

        st.markdown("---")

        # ------------------------------
        # Full Live Feed Table
        # ------------------------------
        st.markdown("### 📋 All Live Logins")
        table_placeholder = st.empty()
        table_placeholder.dataframe(st.session_state.displayed_data, use_container_width=True)

        # ------------------------------
        # Optional: Realtime Suspicious Login Chart
        # ------------------------------
        import plotly.express as px
        suspicious_count = st.session_state.displayed_data["prediction"].value_counts().to_dict()
        chart_df = pd.DataFrame({
            "Status":["Suspicious","Normal"],
            "Count":[suspicious_count.get("Suspicious",0), suspicious_count.get("Normal",0)]
        })
        st.markdown("### 📊 Login Status Overview")
        fig = px.bar(chart_df, x="Status", y="Count", color="Status",
                     color_discrete_map={"Suspicious":"red","Normal":"green"},
                     text="Count", height=250)
        st.plotly_chart(fig, use_container_width=True)

# ------------------------------
# About Page
# ------------------------------
if page == "About":
    st.title("💡 About This Project")
    
    st.markdown("""
    ### Initiative
    This platform detects **anomalous logins** in cloud environments using AI. 
    By analyzing login patterns, device types, geolocations, and user behavior, 
    it flags suspicious activities automatically.
    
    ### Why It’s Needed
    Cloud environments are increasingly targeted by cyber attacks. 
    Detecting unusual login patterns early helps **prevent breaches** and secure sensitive data.
    
    ### How It Works
    1. Logs are collected in real-time from cloud systems.
    2. AI/ML models analyze these logs and assign a **prediction**: Normal or Suspicious.
    3. Flags are raised for suspicious activity for admin review.
    
    """)
    st.markdown("---")
    
st.markdown("### 👨‍💻 Meet the Developers")

devs = [
    {"name":"Poojan Javaiya", "email":"poojan@gmail.com", "college":"DDIT"},
    {"name":"Esha Dedakiya", "email":"esha@gmail.com", "college":"DDIT"},    
    {"name":"Rishi Kakkad", "email":"rishi@gmail.com", "college":"DDIT"},
    {"name":"Yug Kalariya", "email":"yug@gmail.com", "college":"DDIT"}
]

cols = st.columns(4)  # 4 columns for 4 developers

# Card style with gradient and hover glow
card_style = """
    padding:15px;
    border-radius:12px;
    background: linear-gradient(135deg, #0A3D62, #3C6382);
    color:white;
    text-align:center;
    box-shadow: 2px 2px 10px rgba(0,0,0,0.2);
    display:flex;
    flex-direction:column;
    justify-content:space-around;
    height:180px;
    transition: transform 0.3s, box-shadow 0.3s, background 0.3s;
"""
hover_style = """
    <style>
    .dev-card:hover {
        transform: translateY(-10px);
        box-shadow: 0px 8px 20px rgba(0,0,0,0.4);
        background: linear-gradient(135deg, #3C6382, #0A3D62);
    }
    </style>
"""

st.markdown(hover_style, unsafe_allow_html=True)

name_style = "margin:0; font-size:16px; font-weight:bold;"
info_style = "margin:0; font-size:14px;"

for i, col in enumerate(cols):
    col.markdown(f"""
    <div class="dev-card" style="{card_style}">
        <h4 style="{name_style}">{devs[i]['name']}</h4>
        <p style="{info_style}">📧 {devs[i]['email']}</p>
        <p style="{info_style}">🎓 {devs[i]['college']}</p>
    </div>
    """, unsafe_allow_html=True)
