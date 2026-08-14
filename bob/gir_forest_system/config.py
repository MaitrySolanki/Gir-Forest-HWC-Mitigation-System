"""
Configuration and shared IBM Granite LLM client for the
Gir Forest Human-Wildlife Conflict Mitigation System.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# IBM Watsonx / Granite configuration
# ---------------------------------------------------------------------------
WATSONX_API_KEY  = os.getenv("WATSONX_API_KEY",  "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")
WATSONX_URL      = os.getenv("WATSONX_URL",       "https://us-south.ml.cloud.ibm.com")
WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID", "")
GRANITE_MODEL_ID = "ibm/granite-13b-instruct-v2"

# ---------------------------------------------------------------------------
# Geographic reference data for Gir Forest region
# ---------------------------------------------------------------------------
GIR_FOREST_CENTER = {"lat": 21.1239, "lon": 70.7965}

# Known villages near the buffer zone
VILLAGES = [
    {"id": "V001", "name": "Sasan Gir",       "lat": 21.1239, "lon": 70.7965, "population": 1200, "livestock": 450},
    {"id": "V002", "name": "Dhari",            "lat": 21.3378, "lon": 71.0186, "population": 8500, "livestock": 1200},
    {"id": "V003", "name": "Talala",           "lat": 20.9620, "lon": 70.4610, "population": 6200, "livestock": 980},
    {"id": "V004", "name": "Una",              "lat": 20.8230, "lon": 71.0450, "population": 5400, "livestock": 760},
    {"id": "V005", "name": "Visavadar",        "lat": 21.3580, "lon": 70.7320, "population": 3100, "livestock": 540},
    {"id": "V006", "name": "Mendarda",         "lat": 21.3200, "lon": 70.4550, "population": 2800, "livestock": 420},
    {"id": "V007", "name": "Sutrapada",        "lat": 20.9040, "lon": 70.5290, "population": 4200, "livestock": 680},
    {"id": "V008", "name": "Kodinar",          "lat": 20.7940, "lon": 70.7030, "population": 7100, "livestock": 1050},
]

# Known wildlife corridors and hotspot zones
WILDLIFE_ZONES = [
    {"id": "Z001", "name": "Gir National Park Core",     "lat": 21.1239, "lon": 70.7965, "risk": "low"},
    {"id": "Z002", "name": "Pania Sanctuary Buffer",     "lat": 21.2500, "lon": 70.6500, "risk": "high"},
    {"id": "Z003", "name": "Mitiyala Wildlife Sanctuary","lat": 21.3900, "lon": 71.1200, "risk": "high"},
    {"id": "Z004", "name": "Girnar Wildlife Sanctuary",  "lat": 21.5100, "lon": 70.4500, "risk": "medium"},
    {"id": "Z005", "name": "Coastal Corridor",           "lat": 20.8500, "lon": 70.6000, "risk": "critical"},
]

# Forest Range Officers / Response Teams
RESPONSE_TEAMS = [
    {"id": "T001", "name": "Sasan Range Team",    "contact": "+91-9876501001", "lat": 21.1239, "lon": 70.7965, "members": 8},
    {"id": "T002", "name": "Dhari Range Team",    "contact": "+91-9876501002", "lat": 21.3378, "lon": 71.0186, "members": 6},
    {"id": "T003", "name": "Talala Range Team",   "contact": "+91-9876501003", "lat": 20.9620, "lon": 70.4610, "members": 7},
    {"id": "T004", "name": "Una Range Team",      "contact": "+91-9876501004", "lat": 20.8230, "lon": 71.0450, "members": 5},
    {"id": "T005", "name": "Rapid Response Unit", "contact": "+91-9876501005", "lat": 21.1000, "lon": 70.7500, "members": 12},
]

# Livestock compensation rates (INR) as per Gujarat Forest Department norms
COMPENSATION_RATES = {
    "cow":       25000,
    "buffalo":   35000,
    "bull":      30000,
    "goat":       5000,
    "sheep":      4500,
    "camel":     50000,
    "horse":     40000,
    "donkey":    15000,
    "pig":        8000,
    "poultry":    1000,
}

# Alert severity thresholds
ALERT_THRESHOLDS = {
    "low":      {"distance_km": 10, "color": "green",  "action": "Monitor"},
    "medium":   {"distance_km": 5,  "color": "yellow", "action": "Prepare"},
    "high":     {"distance_km": 2,  "color": "orange", "action": "Alert villagers"},
    "critical": {"distance_km": 0.5,"color": "red",    "action": "Immediate evacuation protocol"},
}

FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))
