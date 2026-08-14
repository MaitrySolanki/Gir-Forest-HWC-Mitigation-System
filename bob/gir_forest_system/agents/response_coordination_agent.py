"""
Agent 3 – Forest Department Response Coordination Agent
=======================================================
Selects the optimal response team(s), generates deployment orders,
and tracks status for wildlife conflict incidents using Granite LLM
for tactical guidance.
"""

import math
import datetime
import random
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import RESPONSE_TEAMS, VILLAGES
from granite_client import granite


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _haversine_km(lat1, lon1, lat2, lon2) -> float:
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((math.radians(lat2 - lat1)) / 2) ** 2
         + math.cos(phi1) * math.cos(phi2)
         * math.sin((math.radians(lon2 - lon1)) / 2) ** 2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


RESPONSE_PROTOCOLS = {
    "CRITICAL": {
        "teams_required": 2,
        "equipment": ["Tranquilizer gun", "Net launcher", "Thermal camera", "Veterinary kit", "Crowd barrier"],
        "standard_ops": [
            "Cordon 500m perimeter immediately",
            "Evacuate all civilians from danger zone",
            "Deploy rapid response unit with tranquilizer",
            "Establish command post with VHF radio",
            "Contact state wildlife rescue team",
            "Alert nearest veterinary hospital",
        ],
    },
    "HIGH": {
        "teams_required": 2,
        "equipment": ["Noise deterrents", "Floodlights", "Radio", "First-aid kit"],
        "standard_ops": [
            "Deploy two teams to flank positions",
            "Secure village entry/exit points",
            "Use noise deterrents to guide animal away",
            "Maintain constant radio communication",
            "Prepare tranquilizer as standby",
        ],
    },
    "MEDIUM": {
        "teams_required": 1,
        "equipment": ["Binoculars", "Radio", "Noise deterrents"],
        "standard_ops": [
            "Patrol boundary between wildlife zone and village",
            "Monitor with camera traps and thermal",
            "Advise villagers to restrict livestock",
            "Report every 30 minutes to control room",
        ],
    },
    "LOW": {
        "teams_required": 1,
        "equipment": ["Binoculars", "Radio"],
        "standard_ops": [
            "Increase patrol frequency in buffer zone",
            "Update track log",
            "Report sighting to range officer",
        ],
    },
}


# ---------------------------------------------------------------------------
# Agent class
# ---------------------------------------------------------------------------

class ResponseCoordinationAgent:
    """
    Coordinates forest department teams for rapid incident response.
    """

    name = "Forest Department Response Coordination Agent"

    def _nearest_teams(self, lat: float, lon: float, n: int) -> list[dict]:
        """Return the n closest teams to a given coordinate."""
        ranked = sorted(
            RESPONSE_TEAMS,
            key=lambda t: _haversine_km(lat, lon, t["lat"], t["lon"])
        )
        return ranked[:n]

    def _eta_minutes(self, team: dict, target_lat: float, target_lon: float) -> int:
        dist = _haversine_km(team["lat"], team["lon"], target_lat, target_lon)
        # Assume avg road speed 40 km/h in forest terrain
        return max(5, int((dist / 40.0) * 60))

    def _build_tactical_prompt(self, incident: dict, teams: list[dict], protocol: dict) -> str:
        team_str = "\n".join(
            f"  - {t['name']} ({t['members']} members), ETA {t['eta_min']} min"
            for t in teams
        )
        ops_str = "\n".join(f"  {i+1}. {op}" for i, op in enumerate(protocol["standard_ops"]))
        return (
            f"You are the Gir Forest Rapid Response Coordinator.\n"
            f"INCIDENT: {incident['species']} spotted near {incident['target_village']} village.\n"
            f"Severity: {incident['severity']} | Animal location: "
            f"({incident['lat']:.4f}N, {incident['lon']:.4f}E)\n\n"
            f"Deployed Teams:\n{team_str}\n\n"
            f"Standard Operating Procedure:\n{ops_str}\n\n"
            f"Provide a concise tactical briefing for the team leaders, covering: "
            f"approach strategy, communication plan, animal handling priority, and safety warnings. "
            f"Max 130 words."
        )

    def run(self, movement_result: dict, alert_result: dict) -> dict:
        """
        Parameters
        ----------
        movement_result : output from WildlifeMovementPredictionAgent
        alert_result    : output from VillageAlertAgent

        Returns
        -------
        deployment orders dict
        """
        now        = datetime.datetime.now()
        sighting   = movement_result["sighting"]
        species    = sighting["species"]
        severity   = movement_result["predictions"][0]["severity"] if movement_result["predictions"] else "MEDIUM"
        protocol   = RESPONSE_PROTOCOLS.get(severity, RESPONSE_PROTOCOLS["MEDIUM"])
        target_v   = movement_result["top_risk_village"]

        # Find target village coordinates
        v_data = next((v for v in VILLAGES if v["name"] == target_v), VILLAGES[0])
        # Midpoint between sighting and village as deployment target
        deploy_lat = (sighting["lat"] + v_data["lat"]) / 2
        deploy_lon = (sighting["lon"] + v_data["lon"]) / 2

        # Select teams
        teams_needed = protocol["teams_required"]
        selected = self._nearest_teams(deploy_lat, deploy_lon, teams_needed)
        for t in selected:
            t["eta_min"] = self._eta_minutes(t, deploy_lat, deploy_lon)
            t["status"]  = "DISPATCHED"

        incident = {
            "species":         species,
            "severity":        severity,
            "lat":             sighting["lat"],
            "lon":             sighting["lon"],
            "target_village":  target_v,
            "deploy_lat":      deploy_lat,
            "deploy_lon":      deploy_lon,
        }

        # Granite tactical briefing
        prompt   = self._build_tactical_prompt(incident, selected, protocol)
        briefing = granite.generate(prompt, max_tokens=256, temperature=0.3)

        # Build deployment order
        order_id = f"DO-{now.strftime('%Y%m%d%H%M%S')}-{random.randint(100,999)}"

        result = {
            "agent":            self.name,
            "deployment_order": order_id,
            "incident":         incident,
            "teams_deployed":   selected,
            "equipment_needed": protocol["equipment"],
            "sop_steps":        protocol["standard_ops"],
            "tactical_briefing": briefing,
            "alerts_linked":    alert_result["alerts_issued"],
            "timestamp":        now.isoformat(),
        }

        self._print_report(result)
        return result

    # ------------------------------------------------------------------
    def _print_report(self, result: dict) -> None:
        print(f"\n{'='*60}")
        print(f"  {self.name}")
        print(f"{'='*60}")
        print(f"  Order ID  : {result['deployment_order']}")
        print(f"  Species   : {result['incident']['species']}")
        print(f"  Severity  : {result['incident']['severity']}")
        print(f"  Target    : {result['incident']['target_village']}")
        print(f"\n  Teams Dispatched:")
        for t in result["teams_deployed"]:
            print(f"    ✓ {t['name']:25s} | {t['members']} members | ETA: {t['eta_min']} min | {t['contact']}")
        print(f"\n  Equipment: {', '.join(result['equipment_needed'])}")
        print(f"\n  SOP Steps:")
        for i, s in enumerate(result["sop_steps"], 1):
            print(f"    {i}. {s}")
        print(f"\n  Tactical Briefing:\n  {result['tactical_briefing']}")
        print(f"{'='*60}\n")


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    from agents.wildlife_movement_agent import WildlifeMovementPredictionAgent
    from agents.village_alert_agent import VillageAlertAgent
    mv = WildlifeMovementPredictionAgent().run()
    al = VillageAlertAgent().run(mv)
    ResponseCoordinationAgent().run(mv, al)
