"""
Agent 2 – Village Alert & Early Warning Agent
==============================================
Consumes risk predictions from the Wildlife Movement Prediction Agent
and issues targeted, tiered alerts to villages via SMS simulation,
public-address scripts, and Granite-generated local-language advisories.
"""

import datetime
import random
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import VILLAGES, ALERT_THRESHOLDS
from granite_client import granite


# ---------------------------------------------------------------------------
# Alert channel simulators
# ---------------------------------------------------------------------------

def _send_sms(village: dict, message: str, level: str) -> dict:
    """Simulate SMS dispatch to village contact numbers."""
    return {
        "channel":   "SMS",
        "recipient": village["name"],
        "level":     level,
        "status":    "SENT",
        "message":   message[:160],   # GSM 160-char limit
        "timestamp": datetime.datetime.now().isoformat(),
    }


def _public_address(village: dict, message: str, level: str) -> dict:
    """Simulate public-address / siren activation."""
    siren_type = {"low": "None", "medium": "Slow pulse", "high": "Rapid pulse", "critical": "Continuous"}
    return {
        "channel":    "Public Address System",
        "recipient":  village["name"],
        "siren":      siren_type.get(level, "Slow pulse"),
        "status":     "ACTIVATED",
        "broadcast":  message,
        "timestamp":  datetime.datetime.now().isoformat(),
    }


def _push_notification(village: dict, message: str, level: str) -> dict:
    """Simulate mobile push notification to GirAlert app users."""
    return {
        "channel":    "GirAlert App Push",
        "recipient":  village["name"],
        "level":      level,
        "status":     "PUSHED",
        "message":    message,
        "timestamp":  datetime.datetime.now().isoformat(),
    }


# ---------------------------------------------------------------------------
# Agent class
# ---------------------------------------------------------------------------

class VillageAlertAgent:
    """
    Generates and dispatches tiered early-warning alerts to villages
    based on wildlife movement risk predictions.
    """

    name = "Village Alert & Early Warning Agent"

    # Minimum risk score to trigger an alert
    MIN_SCORE_TO_ALERT = 30.0

    def _build_alert_message(self, village: dict, prediction: dict, species: str) -> str:
        threshold = ALERT_THRESHOLDS.get(prediction["severity"].lower(), ALERT_THRESHOLDS["medium"])
        action    = threshold["action"]
        return (
            f"⚠ GIR FOREST ALERT [{prediction['severity']}] ⚠ "
            f"A {species} detected {prediction['distance_km']:.1f} km from {village['name']}. "
            f"ETA: {prediction['tta_label']}. ACTION: {action}. "
            f"Helpline: 1800-233-0918"
        )

    def _build_granite_advisory(self, village: dict, prediction: dict, species: str) -> str:
        prompt = (
            f"You are the Gir Forest early-warning officer.\n"
            f"A {species} is moving toward {village['name']} village (population {village['population']}, "
            f"livestock: {village['livestock']}).\n"
            f"Distance: {prediction['distance_km']:.1f} km | Risk level: {prediction['severity']} | "
            f"ETA: {prediction['tta_label']}.\n\n"
            f"Draft a clear, calm, actionable public advisory in simple English (also note it should be "
            f"translatable to Gujarati) for villagers. Include: what to do with livestock, personal safety, "
            f"and who to contact. Max 100 words."
        )
        return granite.generate(prompt, max_tokens=200, temperature=0.35)

    def run(self, movement_result: dict) -> dict:
        """
        Parameters
        ----------
        movement_result : dict
            Output from WildlifeMovementPredictionAgent.run()

        Returns
        -------
        dict with full alert log
        """
        now       = datetime.datetime.now()
        species   = movement_result["sighting"]["species"]
        preds_map = {p["village_id"]: p for p in movement_result["predictions"]}
        alerts_issued: list[dict] = []
        skipped:       list[str]  = []

        for village in VILLAGES:
            pred = preds_map.get(village["id"])
            if pred is None or pred["risk_score"] < self.MIN_SCORE_TO_ALERT:
                skipped.append(village["name"])
                continue

            level   = pred["severity"].lower()
            message = self._build_alert_message(village, pred, species)
            advisory = self._build_granite_advisory(village, pred, species)

            dispatches = []
            # Always send SMS
            dispatches.append(_send_sms(village, message, level))
            # High/Critical → also activate PA system
            if level in ("high", "critical"):
                dispatches.append(_public_address(village, advisory, level))
            # All levels → push notification
            dispatches.append(_push_notification(village, message, level))

            alerts_issued.append({
                "village":       village["name"],
                "risk_score":    pred["risk_score"],
                "severity":      pred["severity"],
                "distance_km":   pred["distance_km"],
                "tta":           pred["tta_label"],
                "advisory":      advisory,
                "dispatches":    dispatches,
                "channels_used": len(dispatches),
            })

        result = {
            "agent":          self.name,
            "species":        species,
            "alerts_issued":  len(alerts_issued),
            "villages_alerted": alerts_issued,
            "skipped_villages": skipped,
            "timestamp":      now.isoformat(),
        }

        self._print_report(result)
        return result

    # ------------------------------------------------------------------
    def _print_report(self, result: dict) -> None:
        print(f"\n{'='*60}")
        print(f"  {self.name}")
        print(f"{'='*60}")
        print(f"  Species : {result['species']}")
        print(f"  Alerts issued to {result['alerts_issued']} village(s):\n")
        for a in result["villages_alerted"]:
            icon = "🔴" if a["severity"] == "CRITICAL" else "🟠" if a["severity"] == "HIGH" else "🟡"
            print(f"  {icon} {a['village']:15s} | {a['severity']:8s} | {a['distance_km']:.1f} km | {a['tta']}")
            print(f"     Advisory: {a['advisory'][:100]}...")
            print(f"     Channels: {', '.join(d['channel'] for d in a['dispatches'])}\n")
        print(f"  Not alerted (low risk): {', '.join(result['skipped_villages'])}")
        print(f"{'='*60}\n")


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    from agents.wildlife_movement_agent import WildlifeMovementPredictionAgent
    mv = WildlifeMovementPredictionAgent().run()
    VillageAlertAgent().run(mv)
