# 🏙️ SmartCity AI — ByteForge

Intelligent Multi-Agent System for Bengaluru Civic Operations

## 🚀 Features

- **🤖 Multi-Agent Router** — Classifies user intent and routes to the right agent automatically
- **🚑 Emergency Agent** — Dispatches nearest available ambulance + finds best hospital by bed count and proximity
- **🛣️ Traffic Agent** — Real-time congestion report and smart route suggestions
- **📢 Complaint Agent** — Registers civic complaints with auto ward assignment and estimated resolution time
- **🗺️ Interactive Maps** — Folium-based live maps for ambulances, hospitals, traffic, complaints
- **📊 Dashboard** — City-wide operational overview with metrics

## 📁 Project Structure

```
SmartCityAI/
├── app.py                      # Main Streamlit app
├── requirements.txt
├── .env.example
├── agents/
│   ├── router_agent.py         # Master orchestrator
│   ├── emergency_agent.py      # Ambulance + hospital dispatch
│   ├── traffic_agent.py        # Route advisor + congestion
│   └── complaint_agent.py      # Civic issue registration
├── mock_data/
│   ├── ambulances.json         # 8 ambulances across Bengaluru
│   ├── hospitals.json          # 8 hospitals with bed counts
│   ├── traffic.json            # 10 traffic zones with status
│   └── complaints.json         # Sample complaints
└── utils/
    ├── data_loader.py          # JSON data access helpers
    └── map_utils.py            # Folium map generators
```

## ⚡ Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
streamlit run app.py
```

## 💬 Example Queries

- `I need ambulance in Koramangala`
- `Best route from Jayanagar to Majestic`
- `There is a pothole in BTM Layout`
- `Show traffic congestion update`
- `Power outage in Indiranagar`

## 👥 Team ByteForge

Built for the Smart City Hackathon — Bengaluru, April 2026
