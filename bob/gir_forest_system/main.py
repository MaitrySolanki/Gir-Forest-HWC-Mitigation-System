"""
Gir Forest Human-Wildlife Conflict Mitigation System
=====================================================
Main Orchestrator — wires all five agents together into a single
pipeline and exposes a Flask REST API for the frontend dashboard.
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import datetime
import json
from flask import Flask, request, jsonify
from flask_cors import CORS

from config import FLASK_PORT, VILLAGES, WILDLIFE_ZONES, RESPONSE_TEAMS, COMPENSATION_RATES
from agents.wildlife_movement_agent    import WildlifeMovementPredictionAgent
from agents.village_alert_agent        import VillageAlertAgent
from agents.response_coordination_agent import ResponseCoordinationAgent
from agents.compensation_agent         import CompensationAssistantAgent
from agents.dashboard_agent            import DashboardAgent


# ---------------------------------------------------------------------------
# Agent instances (singletons)
# ---------------------------------------------------------------------------
movement_agent    = WildlifeMovementPredictionAgent()
alert_agent       = VillageAlertAgent()
response_agent    = ResponseCoordinationAgent()
compensation_agent = CompensationAssistantAgent()
dashboard_agent   = DashboardAgent()

# In-memory state
_last_run: dict = {}

app = Flask(__name__)
CORS(app)


# ---------------------------------------------------------------------------
# Orchestrator pipeline
# ---------------------------------------------------------------------------

def run_full_pipeline(sighting: dict | None = None) -> dict:
    """
    Execute the full agentic pipeline in sequence:
      1. Predict movement
      2. Issue village alerts
      3. Coordinate forest department response
      4. Process any pending compensation claims
      5. Build dashboard summary
    """
    print("\n" + "█"*60)
    print("  GIR FOREST CONFLICT MITIGATION SYSTEM — PIPELINE START")
    print("█"*60)

    mv_result   = movement_agent.run(sighting)
    al_result   = alert_agent.run(mv_result)
    resp_result = response_agent.run(mv_result, al_result)
    comp_results = compensation_agent.run(n_claims=2)
    dash_result  = dashboard_agent.run(mv_result, al_result, resp_result, comp_results)

    pipeline_output = {
        "pipeline_run_at":    datetime.datetime.now().isoformat(),
        "movement_prediction": mv_result,
        "village_alerts":      al_result,
        "response_coordination": resp_result,
        "compensation":        comp_results,
        "dashboard":           dash_result,
    }

    global _last_run
    _last_run = pipeline_output

    print("\n" + "█"*60)
    print("  PIPELINE COMPLETE")
    print("█"*60 + "\n")
    return pipeline_output


# ---------------------------------------------------------------------------
# Flask REST API
# ---------------------------------------------------------------------------

@app.route("/api/status", methods=["GET"])
def api_status():
    """Health-check endpoint."""
    return jsonify({
        "status": "online",
        "system": "Gir Forest HWC Mitigation System",
        "agents": [
            movement_agent.name,
            alert_agent.name,
            response_agent.name,
            compensation_agent.name,
            dashboard_agent.name,
        ],
        "timestamp": datetime.datetime.now().isoformat(),
    })


@app.route("/api/run-pipeline", methods=["POST"])
def api_run_pipeline():
    """Trigger the full agentic pipeline. Optionally supply a sighting JSON body."""
    sighting = request.get_json(silent=True)
    result   = run_full_pipeline(sighting if sighting else None)
    return jsonify(_serialize(result))


@app.route("/api/predict", methods=["POST"])
def api_predict():
    """Run only the Wildlife Movement Prediction Agent."""
    sighting = request.get_json(silent=True)
    result   = movement_agent.run(sighting)
    return jsonify(_serialize(result))


@app.route("/api/alert", methods=["POST"])
def api_alert():
    """Run only the Village Alert Agent (requires movement result in body)."""
    body   = request.get_json(force=True)
    result = alert_agent.run(body)
    return jsonify(_serialize(result))


@app.route("/api/respond", methods=["POST"])
def api_respond():
    """Run only the Response Coordination Agent."""
    body   = request.get_json(force=True)
    result = response_agent.run(body.get("movement"), body.get("alert"))
    return jsonify(_serialize(result))


@app.route("/api/compensation", methods=["POST"])
def api_compensation():
    """Submit a livestock loss compensation claim."""
    claim  = request.get_json(force=True)
    result = compensation_agent.process_claim(claim)
    return jsonify(_serialize(result))


@app.route("/api/dashboard", methods=["GET"])
def api_dashboard():
    """Return latest dashboard data (runs pipeline if no prior run)."""
    if not _last_run:
        run_full_pipeline()
    return jsonify(_serialize(_last_run.get("dashboard", {})))


@app.route("/api/config/villages", methods=["GET"])
def api_villages():
    return jsonify(VILLAGES)


@app.route("/api/config/zones", methods=["GET"])
def api_zones():
    return jsonify(WILDLIFE_ZONES)


@app.route("/api/config/teams", methods=["GET"])
def api_teams():
    return jsonify(RESPONSE_TEAMS)


@app.route("/api/config/compensation-rates", methods=["GET"])
def api_compensation_rates():
    return jsonify(COMPENSATION_RATES)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _serialize(obj):
    """Make output JSON-safe (handle custom types)."""
    if isinstance(obj, dict):
        return {k: _serialize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_serialize(i) for i in obj]
    if isinstance(obj, float):
        return round(obj, 4)
    return obj


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("\n" + "█"*60)
    print("  GIR FOREST HUMAN-WILDLIFE CONFLICT MITIGATION SYSTEM")
    print("  Powered by IBM Granite LLM + IBM Cloud")
    print("█"*60)
    print(f"\n  Starting pipeline demo...\n")

    # Run a demo pipeline on startup
    run_full_pipeline()

    print(f"\n  Starting Flask API on http://localhost:{FLASK_PORT}")
    print("  Endpoints:")
    print("    GET  /api/status")
    print("    POST /api/run-pipeline")
    print("    POST /api/predict")
    print("    POST /api/alert")
    print("    POST /api/respond")
    print("    POST /api/compensation")
    print("    GET  /api/dashboard\n")

    app.run(host="0.0.0.0", port=FLASK_PORT, debug=False)
