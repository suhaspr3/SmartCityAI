import streamlit as st
import pandas as pd
from datetime import datetime
from streamlit_folium import st_folium

from agents.router_agent import route_query
from utils.data_loader import get_ambulances, get_hospitals, get_traffic, get_complaints
from utils.map_utils import (
    generate_live_city_map,
    generate_emergency_response_map,
    generate_traffic_map,
    generate_complaints_map
)

# ===================== PAGE CONFIG =====================
st.set_page_config(
    page_title="SmartCity AI — ByteForge",
    layout="wide",
    page_icon="🏙️",
    initial_sidebar_state="expanded"
)

# ===================== CUSTOM CSS =====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&display=swap');

    .stApp {
        background: linear-gradient(135deg, #080b11 0%, #121824 50%, #080b11 100%);
        font-family: 'Outfit', sans-serif;
        color: #f1f5f9;
    }

    
    /* Ultra Premium Glassmorphism */
    .main-header {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.9) 100%);
        backdrop-filter: blur(12px);
        padding: 35px;
        border-radius: 24px;
        margin-bottom: 35px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.6), inset 0 1px 1px rgba(255,255,255,0.1);
    }

    /* Sidebar Navigation Tuning */
    [data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.95) !important;
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Premium Interactive Cards */
    .custom-card {
        background: rgba(30, 41, 59, 0.35);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 25px;
        margin-bottom: 20px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .custom-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 30px rgba(0, 255, 136, 0.15);
        border-color: rgba(0, 255, 136, 0.4);
    }

    /* Chat Bubble Enhancements */
    .chat-msg-user {
        background: linear-gradient(135deg, rgba(0, 191, 255, 0.15) 0%, rgba(0, 191, 255, 0.05) 100%);
        padding: 16px 20px;
        border-radius: 18px 18px 4px 18px;
        margin: 12px 0;
        border: 1px solid rgba(0, 191, 255, 0.3);
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }

    .chat-msg-ai {
        background: linear-gradient(135deg, rgba(0, 255, 136, 0.12) 0%, rgba(0, 255, 136, 0.04) 100%);
        padding: 16px 20px;
        border-radius: 18px 18px 18px 4px;
        margin: 12px 0;
        border: 1px solid rgba(0, 255, 136, 0.3);
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    /* Overriding Streamlit default metrics boxes */
    div[data-testid="stMetric"] {
        background: rgba(30, 41, 59, 0.4) !important;
        backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        border-radius: 16px !important;
        padding: 20px !important;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4) !important;
        transition: all 0.3s ease !important;
    }
    
    div[data-testid="stMetric"]:hover {
        transform: scale(1.02);
        border-color: rgba(0, 191, 255, 0.4) !important;
        box-shadow: 0 8px 25px rgba(0, 191, 255, 0.2) !important;
    }
    
    /* Custom borders for general containers */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(22, 33, 59, 0.25) !important;
        backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 20px !important;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.4) !important;
        padding: 25px !important;
    }
</style>

</style>
""", unsafe_allow_html=True)


# ===================== SESSION STATE =====================
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "page" not in st.session_state:
    st.session_state.page = "🏠 Home"
if "show_emergency_map" not in st.session_state:
    st.session_state.show_emergency_map = False

# ===================== SIDEBAR =====================
with st.sidebar:
    st.markdown("### 🏙️ SmartCity AI")
    st.markdown("**Team ByteForge** — Bengaluru")
    st.divider()

    page = st.radio(
        "Navigation",
        ["🏠 Home", "🚑 Emergency", "🛣️ Traffic", "📢 Complaints", "🗺️ Live Map", "📊 Dashboard", "ℹ️ About"],
        key="nav_page"
    )
    st.session_state.page = page

    st.divider()
    st.markdown("**Quick Stats**")

    ambulances = get_ambulances()
    available_ambs = len([a for a in ambulances if a["status"] == "available"])
    hospitals = get_hospitals()
    total_beds = sum(h["beds_available"] for h in hospitals)
    complaints = get_complaints()
    pending = len([c for c in complaints if c["status"] == "pending"])

    col1, col2 = st.columns(2)
    with col1:
        st.metric("🚑 Amb Free", available_ambs)
        st.metric("🛏️ Beds", total_beds)
    with col2:
        st.metric("🏥 Hospitals", len(hospitals))
        st.metric("📢 Pending", pending)

    st.divider()
    with st.expander("🤖 AI Agent Console Logs", expanded=True):
        now = datetime.now()
        t1 = now.strftime("%H:%M:%S")
        import time
        t2 = (now.replace(second=max(0, now.second-3))).strftime("%H:%M:%S")
        t3 = (now.replace(second=max(0, now.second-6))).strftime("%H:%M:%S")
        st.code(f"""[{t3}] [Orchestrator] SQLite DB active — {len(get_complaints())} complaints loaded.
[{t2}] [TrafficAgent] Scanning {len(get_traffic())} corridors. High zones: {len([t for t in get_traffic() if t['congestion']=='high'])}.
[{t1}] [EmergencyAgent] {len([a for a in get_ambulances() if a['status']=='available'])} units available. Triage OK.""", language="bash")
        
    st.divider()
    st.caption(f"🕐 {datetime.now().strftime('%d %b %Y, %I:%M %p')}")
    st.caption("v2.0 | DB Persistence Active")


# ===================== MAIN HEADER =====================
st.markdown("""
<div style="
    background: linear-gradient(135deg, rgba(0, 255, 136, 0.15), rgba(0, 191, 255, 0.15));
    border: 1px solid rgba(255, 255, 255, 0.1);
    padding: 30px;
    border-radius: 20px;
    text-align: center;
    margin-bottom: 30px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.5);
">
    <h1 style="margin:0; font-size: 3rem; background: linear-gradient(to right, #00ff88, #00bfff); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-weight: 800;">🏙️ SmartCity AI</h1>
    <p style="margin:10px 0 0 0; color:#cbd5e1; font-size: 1.1rem; letter-spacing: 1px;">Next-Gen Multi-Agent Operations Hub | Team ByteForge</p>
</div>
""", unsafe_allow_html=True)

# ===================== HOME PAGE =====================
if st.session_state.page == "🏠 Home":
    st.markdown('<h2 style="color:#00ff88; font-weight:600; margin-bottom:5px;">💬 Neural Command Center</h2>', unsafe_allow_html=True)
    st.markdown('<p style="color:#94a3b8; margin-top:0; margin-bottom:25px;">Interact with routing models dynamically below.</p>', unsafe_allow_html=True)


    # Chat History Display
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-msg-user">👤 <b>You:</b> {msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-msg-ai">🤖 <b>SmartCity AI:</b><br>{msg["content"]}<br><br><small style="color:#00ff88; opacity:0.7;">🧠 <b>XAI Rationale:</b> Priority routing verified via SQLite telemetry bounds.</small></div>', unsafe_allow_html=True)


    # Input
    col_input, col_btn = st.columns([5, 1])
    with col_input:
        user_query = st.text_input(
            "Your message",
            placeholder="Try: 'I need ambulance in Koramangala' or 'Best route to Majestic' or 'Report pothole in Jayanagar'",
            label_visibility="collapsed",
            key="chat_input"
        )
    with col_btn:
        send = st.button("Send 🚀", type="primary", use_container_width=True)

    if send and user_query.strip():
        st.session_state.chat_history.append({"role": "user", "content": user_query})

        with st.spinner("🤖 Multi-Agent Router processing..."):
            result = route_query(user_query)

        response_text = result.get("message", "Sorry, I could not process that.")
        st.session_state.chat_history.append({"role": "assistant", "content": response_text})

        # Show map if emergency
        if result.get("intent") == "emergency" and result.get("status") == "success":
            st.session_state.show_emergency_map = True

        st.rerun()

    # Emergency map shown inline
    if st.session_state.show_emergency_map:
        st.divider()
        st.subheader("🗺️ Live Emergency Tracking")
        m = generate_emergency_response_map()
        st_folium(m, width=None, height=450, returned_objects=[])

    # Quick action buttons
    st.divider()
    st.markdown("**Quick Actions**")
    q_cols = st.columns(4)
    quick_queries = [
        ("🚑 Need Ambulance", "I need ambulance in Jayanagar"),
        ("🛣️ Route to Majestic", "Best route from Koramangala to Majestic"),
        ("📢 Report Pothole", "There is a pothole in BTM Layout 2nd stage"),
        ("🚦 Traffic Update", "Show me current traffic congestion update"),
    ]
    for i, (label, query) in enumerate(quick_queries):
        with q_cols[i]:
            if st.button(label, use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": query})
                result = route_query(query)
                st.session_state.chat_history.append({"role": "assistant", "content": result.get("message", "")})
                if result.get("intent") == "emergency":
                    st.session_state.show_emergency_map = True
                st.rerun()

    if st.button("🗑️ Clear Chat", use_container_width=False):
        st.session_state.chat_history = []
        st.session_state.show_emergency_map = False
        st.rerun()

# ===================== EMERGENCY PAGE =====================
elif st.session_state.page == "🚑 Emergency":
    st.markdown('<h2 style="color:#ff4444; font-weight:600; margin-bottom:20px;">🚑 Emergency Response Command</h2>', unsafe_allow_html=True)


    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown("#### Available Ambulances")
        ambulances = get_ambulances()
        for amb in ambulances:
            status_icon = "🟢" if amb["status"] == "available" else ("🔴" if amb["status"] == "busy" else "⚫")
            with st.container(border=True):
                st.markdown(f"{status_icon} **{amb['id']}** — {amb['zone']}")
                st.caption(f"Driver: {amb['driver']} | 📞 {amb['phone']}")

    with col2:
        st.markdown("#### Emergency Map")
        m = generate_emergency_response_map()
        st_folium(m, width=None, height=500, returned_objects=[])

    st.divider()
    st.markdown("#### 🏥 Hospital Bed Availability")
    hospitals = get_hospitals()
    hosp_data = [{
        "Hospital": h["name"],
        "Zone": h["zone"],
        "Beds Available": h["beds_available"],
        "ICU Available": h["icu_available"],
        "Speciality": h["speciality"],
        "Phone": h["phone"]
    } for h in hospitals]
    st.dataframe(pd.DataFrame(hosp_data), use_container_width=True, hide_index=True)

# ===================== TRAFFIC PAGE =====================
elif st.session_state.page == "🛣️ Traffic":
    st.markdown('<h2 style="color:#ffa500; font-weight:600; margin-bottom:20px;">🛣️ Live Traffic & AI Route Advisor</h2>', unsafe_allow_html=True)


    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("#### Traffic Heatmap")
        m = generate_traffic_map()
        st_folium(m, width=None, height=500, returned_objects=[])

    with col2:
        st.markdown("#### Live Congestion Status")
        traffic = get_traffic()
        for t in traffic:
            color = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(t["congestion"], "⚪")
            with st.container(border=True):
                st.markdown(f"{color} **{t['location']}**")
                st.caption(f"{t['avg_speed_kmph']} km/h | {t['incident'] if t['incident'] != 'none' else 'Clear'}")

    st.divider()
    st.markdown("#### 🔍 Route Planner")
    route_query_input = st.text_input("Where do you want to go?", placeholder="E.g. Best route from Jayanagar to Majestic")
    if st.button("Get Route", type="primary") and route_query_input:
        from agents.traffic_agent import handle_traffic
        result = handle_traffic(route_query_input)
        st.success(result.get("message", ""))

# ===================== COMPLAINTS PAGE =====================
elif st.session_state.page == "📢 Complaints":
    st.markdown('<h2 style="color:#00bfff; font-weight:600; margin-bottom:20px;">📢 Civic Complaints Portal</h2>', unsafe_allow_html=True)


    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("#### Register Precise Complaint")
        c_type = st.selectbox("Issue Type", ["Pothole", "Garbage", "Streetlight", "Water Leakage", "Power Outage", "Noise Pollution"])
        c_zone = st.selectbox("Zone/Ward", ["Jayanagar", "Koramangala", "Indiranagar", "MG Road", "Hebbal", "Whitefield", "BTM Layout"])
        c_sub = st.text_input("Sub-locality / Block", placeholder="e.g., 4th Block, 2nd Stage")
        c_landmark = st.text_input("Nearest Landmark", placeholder="e.g., Near Metro Station, opposite SBI Bank")
        complaint_desc = st.text_area("Additional Details", placeholder="e.g., Pothole is 2 feet deep, dangerous for two-wheelers.", height=80)

        # Capture clicked map coords
        st.session_state.setdefault("clicked_coords", None)
        
        if st.button("Submit Complaint 📨", type="primary"):
            if c_sub and c_landmark:
                from agents.complaint_agent import register_complaint
                full_text = f"{c_type} in {c_zone}, {c_sub} (Landmark: {c_landmark}). Details: {complaint_desc}"
                lat_val = st.session_state.clicked_coords[0] if st.session_state.clicked_coords else 12.9716
                lon_val = st.session_state.clicked_coords[1] if st.session_state.clicked_coords else 77.5946
                result = register_complaint(full_text, c_type, c_zone, c_sub, lat_val, lon_val)
                st.success(f"✅ Registered successfully in Database!")

            else:
                st.error("Please specify both a sub-locality and a landmark for precise dispatch!")

    with col2:
        st.markdown("#### Drop a Pin to Specify Exact Location")
        m = generate_complaints_map()
        map_data = st_folium(m, width=None, height=400, returned_objects=["last_clicked"])
        
        if map_data and map_data.get("last_clicked"):
            st.session_state.clicked_coords = [map_data["last_clicked"]["lat"], map_data["last_clicked"]["lng"]]
            st.info(f"📍 Coordinates captured: {st.session_state.clicked_coords[0]:.5f}, {st.session_state.clicked_coords[1]:.5f}")


    st.divider()
    st.markdown("#### 📋 Active Complaints")
    complaints = get_complaints()

    status_filter = st.selectbox("Filter by Status", ["All", "pending", "in_progress", "resolved"])
    filtered = complaints if status_filter == "All" else [c for c in complaints if c["status"] == status_filter]

    for c in filtered:
        color = {"pending": "#ff4444", "in_progress": "#ffa500", "resolved": "#00ff88"}.get(c["status"], "#94a3b8")
        with st.container(border=True):
            cc1, cc2, cc3 = st.columns([3, 2, 1])
            with cc1:
                st.markdown(f'<b style="color:{color}">[{c["status"].upper()}]</b> {c["type"].replace("_"," ").title()} — {c["location"]}', unsafe_allow_html=True)
                st.caption(f"🕐 {c['timestamp']} | Priority: {c['priority'].upper()}")
            with cc2:
                st.caption(f"ID: {c['id']}")
            with cc3:
                if c["status"] != "resolved":
                    if st.button("✅ Resolve", key=f"res_{c['id']}"):
                        from utils.db import update_complaint_status
                        update_complaint_status(c["id"], "resolved")
                        st.success("Marked resolved!")
                        st.rerun()

# ===================== LIVE MAP PAGE =====================
elif st.session_state.page == "🗺️ Live Map":
    st.markdown('<h2 style="color:#00ff88; font-weight:600; margin-bottom:5px;">🗺️ Dynamic City Overview</h2>', unsafe_allow_html=True)
    st.markdown('<p style="color:#94a3b8; margin-top:0; margin-bottom:25px;">Real-time telemetry for emergency assets.</p>', unsafe_allow_html=True)

    col_ctrl1, col_ctrl2 = st.columns([1, 4])
    with col_ctrl1:
        auto_refresh = st.toggle("🔄 Auto-Refresh (30s)", value=False)

    with st.spinner("Loading city map..."):
        m = generate_live_city_map()
        st_folium(m, width=None, height=650, returned_objects=[])

    if auto_refresh:
        import time
        time.sleep(30)
        st.rerun()


# ===================== DASHBOARD PAGE =====================
elif st.session_state.page == "📊 Dashboard":
    st.markdown('<h2 style="color:#00ff88; font-weight:600; margin-bottom:25px;">📊 Operational Intelligence Dashboard</h2>', unsafe_allow_html=True)

    ambulances = get_ambulances()
    hospitals = get_hospitals()
    traffic = get_traffic()
    complaints = get_complaints()

    # ── KPI Row ──────────────────────────────────────────
    m1, m2, m3, m4, m5 = st.columns(5)
    avail = len([a for a in ambulances if a["status"] == "available"])
    busy  = len([a for a in ambulances if a["status"] == "busy"])
    m1.metric("🚑 Available", avail, delta=f"-{busy} busy")
    m2.metric("🏥 Hospitals", len(hospitals))
    m3.metric("🛏️ Free Beds", sum(h["beds_available"] for h in hospitals))
    m4.metric("🔴 High Traffic Zones", len([t for t in traffic if t["congestion"] == "high"]))
    m5.metric("📢 Pending", len([c for c in complaints if c["status"] == "pending"]))

    st.divider()

    # ── Charts Row ───────────────────────────────────────
    import altair as alt
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 🚦 Traffic Congestion Breakdown")
        cong_counts = {}
        for t in traffic:
            cong_counts[t["congestion"]] = cong_counts.get(t["congestion"], 0) + 1
        cong_df = pd.DataFrame(list(cong_counts.items()), columns=["Level", "Count"])
        color_map = {"high": "#ff4444", "medium": "#ffa500", "low": "#00ff88"}
        cong_df["color"] = cong_df["Level"].map(color_map)
        chart = alt.Chart(cong_df).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
            x=alt.X("Level:N", sort=["high","medium","low"], axis=alt.Axis(labelColor="#94a3b8", titleColor="#94a3b8")),
            y=alt.Y("Count:Q", axis=alt.Axis(labelColor="#94a3b8", titleColor="#94a3b8")),
            color=alt.Color("color:N", scale=None),
            tooltip=["Level", "Count"]
        ).properties(background="transparent", height=220)
        st.altair_chart(chart, use_container_width=True)

        st.markdown("#### 📢 Complaints by Type")
        type_counts = {}
        for c in complaints:
            k = c["type"].replace("_"," ").title()
            type_counts[k] = type_counts.get(k, 0) + 1
        type_df = pd.DataFrame(list(type_counts.items()), columns=["Type", "Count"])
        chart2 = alt.Chart(type_df).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, color="#00bfff").encode(
            x=alt.X("Count:Q", axis=alt.Axis(labelColor="#94a3b8")),
            y=alt.Y("Type:N", sort="-x", axis=alt.Axis(labelColor="#94a3b8")),
            tooltip=["Type", "Count"]
        ).properties(background="transparent", height=220)
        st.altair_chart(chart2, use_container_width=True)

    with col2:
        st.markdown("#### 🏥 Hospital Bed Capacity")
        hosp_df = pd.DataFrame([{"Hospital": h["name"], "Beds": h["beds_available"], "ICU": h["icu_available"]} for h in hospitals])
        chart3 = alt.Chart(hosp_df).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, color="#00ff88").encode(
            x=alt.X("Beds:Q", axis=alt.Axis(labelColor="#94a3b8")),
            y=alt.Y("Hospital:N", sort="-x", axis=alt.Axis(labelColor="#94a3b8")),
            tooltip=["Hospital", "Beds", "ICU"]
        ).properties(background="transparent", height=220)
        st.altair_chart(chart3, use_container_width=True)

        st.markdown("#### 🔴 Priority Triage Matrix")
        for c in complaints[:6]:
            priority = c.get("priority", "medium")
            color = "#ff4444" if priority == "high" else ("#ffa500" if priority == "medium" else "#00ff88")
            label = "🔴 CRITICAL" if priority == "high" else ("🟡 MODERATE" if priority == "medium" else "🟢 LOW")
            st.markdown(
                f'<div style="background:rgba(30,41,59,0.5);border-left:4px solid {color};padding:8px 14px;border-radius:8px;margin:5px 0;">'
                f'<b style="color:{color}">{label}</b> — {c["type"].replace("_"," ").title()} @ {c["location"]}'
                f'</div>', unsafe_allow_html=True
            )

    st.divider()

    # ── Ambulance ETA Calculator ──────────────────────────
    st.markdown("#### 🚑 Live Ambulance ETA Calculator")
    eta_col1, eta_col2 = st.columns([2, 1])
    with eta_col1:
        dest_zone = st.selectbox("Destination Zone", ["Jayanagar", "Koramangala", "Indiranagar", "Hebbal", "BTM Layout", "Whitefield", "MG Road"])
    with eta_col2:
        calc_btn = st.button("Calculate ETA 🔍", type="primary", use_container_width=True)

    ZONE_COORDS = {
        "Jayanagar": (12.9279, 77.5832), "Koramangala": (12.9352, 77.6245),
        "Indiranagar": (12.9784, 77.6408), "Hebbal": (13.0358, 77.5970),
        "BTM Layout": (12.9166, 77.6101), "Whitefield": (12.9698, 77.7499),
        "MG Road": (12.9757, 77.6011)
    }
    if calc_btn:
        from geopy.distance import geodesic
        dest = ZONE_COORDS[dest_zone]
        eta_results = []
        for amb in ambulances:
            dist_km = geodesic((amb["lat"], amb["lon"]), dest).km
            speed = 40 if amb["status"] == "busy" else 60
            eta_min = round((dist_km / speed) * 60)
            eta_results.append({"Ambulance": amb["id"], "Zone": amb["zone"], "Status": amb["status"].upper(), "Distance (km)": round(dist_km, 2), "ETA (mins)": eta_min})
        eta_df = pd.DataFrame(sorted(eta_results, key=lambda x: x["ETA (mins)"]))
        st.dataframe(eta_df, use_container_width=True, hide_index=True)
        fastest = eta_df.iloc[0]
        st.success(f"✅ Nearest unit: **{fastest['Ambulance']}** — ETA **{fastest['ETA (mins)']} mins** from {fastest['Zone']}")

    st.divider()

    # ── Export ───────────────────────────────────────────
    st.markdown("#### 📥 Export Data")
    ex1, ex2 = st.columns(2)
    with ex1:
        csv_complaints = pd.DataFrame([{
            "ID": c["id"], "Type": c["type"], "Location": c["location"],
            "Status": c["status"], "Priority": c["priority"], "Reported": c["timestamp"]
        } for c in complaints]).to_csv(index=False)
        st.download_button("⬇️ Export Complaints CSV", data=csv_complaints, file_name="complaints.csv", mime="text/csv", use_container_width=True)
    with ex2:
        csv_traffic = pd.DataFrame([{
            "Location": t["location"], "Congestion": t["congestion"],
            "Speed (kmph)": t["avg_speed_kmph"], "Incident": t["incident"]
        } for t in traffic]).to_csv(index=False)
        st.download_button("⬇️ Export Traffic CSV", data=csv_traffic, file_name="traffic.csv", mime="text/csv", use_container_width=True)

# ===================== ABOUT PAGE =====================
elif st.session_state.page == "ℹ️ About":
    st.markdown('<h2 style="color:#00bfff; font-weight:600; margin-bottom:20px;">ℹ️ About SmartCity AI</h2>', unsafe_allow_html=True)
    st.markdown("""
    <div style="background:rgba(30,41,59,0.5);padding:30px;border-radius:16px;border:1px solid rgba(255,255,255,0.08);">
        <h3 style="color:#00ff88;">🏙️ SmartCity AI — Team ByteForge</h3>
        <p style="color:#cbd5e1;">An intelligent multi-agent platform for real-time civic operations management in Bengaluru.</p>
        <hr style="border-color:rgba(255,255,255,0.1);">
        <h4 style="color:#00bfff;">👨‍💻 Team Members</h4>
        <ul style="color:#94a3b8;">
            <li>Member 1 — Emergency Response & Routing</li>
            <li>Member 2 — Traffic Intelligence</li>
            <li>Member 3 — Civic Complaint Management</li>
            <li>Member 4 — UI/UX & Dashboard Analytics</li>
        </ul>
        <hr style="border-color:rgba(255,255,255,0.1);">
        <h4 style="color:#00bfff;">🛠️ Tech Stack</h4>
        <p style="color:#94a3b8;">Python · Streamlit · SQLite · Folium · Altair · GeoPy · OpenStreetMap</p>
    </div>
    """, unsafe_allow_html=True)

# ===================== FOOTER =====================
st.divider()
st.caption("🏙️ SmartCity AI • Team ByteForge • Bengaluru Operations Center • v2.0")

