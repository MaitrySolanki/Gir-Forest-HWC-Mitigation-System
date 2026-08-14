# Gir Forest Human-Wildlife Conflict Mitigation System

> **AI-powered multi-agent platform for real-time human-wildlife conflict detection,
> alerting, and response coordination in Gir Forest, Gujarat, India.**
>
> Built on **IBM Granite LLM + IBM Watsonx.ai + IBM Cloud**

---

## 🦁 Overview

Communities around Gir Forest face recurring human-wildlife conflicts involving
Asiatic lions and leopards straying into villages. This system deploys **5 Agentic
AI agents** to predict wildlife movement, issue real-time alerts, coordinate rapid
forest department response, and assist livestock loss compensation claims.

---

## 🤖 Agents

| # | Agent | Role |
|---|-------|------|
| 1 | **Wildlife Movement Prediction Agent** | Predicts animal movement toward villages using time, season, zone-risk & proximity scores; powered by IBM Granite |
| 2 | **Village Alert & Early Warning Agent** | Issues tiered SMS / PA / push alerts to villages with Granite-generated Gujarati-ready advisories |
| 3 | **Forest Department Response Coordination Agent** | Selects nearest teams, generates deployment orders, SOP steps & tactical briefings via Granite |
| 4 | **Livestock Loss Compensation Assistant Agent** | Processes claims, verifies eligibility, calculates INR compensation, guides farmers |
| 5 | **Conflict Hotspot Dashboard Agent** | Aggregates 90-day trends, hotspot maps, and generates executive summaries |

---

## 🛠️ Tech Stack

- **IBM Granite 13B Instruct v2** — LLM backbone for all AI reasoning
- **IBM Watsonx.ai** — Model hosting & API
- **IBM Cloud** — Infrastructure
- **Python 3.11 + Flask** — REST API backend
- **Vanilla JS dashboard** — Real-time interactive frontend

---

## 📁 Project Structure

```
gir_forest_system/
├── main.py                          # Orchestrator + Flask API
├── config.py                        # Config, geo data, compensation rates
├── granite_client.py                # IBM Granite LLM wrapper
├── dashboard.html                   # Interactive web dashboard
├── requirements.txt
├── .env.example
└── agents/
    ├── wildlife_movement_agent.py   # Agent 1
    ├── village_alert_agent.py       # Agent 2
    ├── response_coordination_agent.py  # Agent 3
    ├── compensation_agent.py        # Agent 4
    └── dashboard_agent.py           # Agent 5
```

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
cd gir_forest_system
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env and set WATSONX_PROJECT_ID
```

### 3. Run the system
```bash
python main.py
```

This will:
- Run a full demo pipeline (all 5 agents in sequence)
- Start the Flask REST API on `http://localhost:5000`

### 4. Open the dashboard
Open `dashboard.html` in a browser and click **▶ Run Full Pipeline**.

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | `/api/status` | Health check |
| POST   | `/api/run-pipeline` | Run full AI pipeline |
| POST   | `/api/predict` | Movement prediction only |
| POST   | `/api/alert` | Village alert dispatch |
| POST   | `/api/respond` | Response coordination |
| POST   | `/api/compensation` | Submit claim |
| GET    | `/api/dashboard` | Dashboard data |
| GET    | `/api/config/villages` | Village reference data |
| GET    | `/api/config/teams` | Response teams |

---

## 🗺️ Coverage Area

8 villages monitored in the Gir buffer zone:
Sasan Gir, Dhari, Talala, Una, Visavadar, Mendarda, Sutrapada, Kodinar

5 wildlife zones tracked (with risk levels):
Gir NP Core, Pania Buffer, Mitiyala, Girnar, Coastal Corridor

5 response teams (8–12 members each) on standby

---

## 💰 Compensation Rates (Gujarat Forest Dept. Norms)

| Animal | Compensation (INR) |
|--------|-------------------|
| Buffalo | ₹35,000 |
| Camel | ₹50,000 |
| Horse | ₹40,000 |
| Cow / Bull | ₹25,000–₹30,000 |
| Goat / Sheep | ₹4,500–₹5,000 |

---

## 📄 License

Educational / Hackathon Project — Gir Forest HWC Mitigation System
IBM Bob + IBM Granite LLM + IBM Cloud
