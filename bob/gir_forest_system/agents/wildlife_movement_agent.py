"""
Agent 1 – Wildlife Movement Prediction Agent
=============================================
Predicts wildlife (lion / leopard) movement toward human settlements
using time-of-day patterns, weather proxies, historical sighting data,
and Granite LLM reasoning.
"""

import math
import random
import datetime
from typing import Any
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import VILLAGES, WILDLIFE_ZONES, GIR_FOREST_CENTER
from granite_client import granite


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance between two coordinates in kilometres."""
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi  = math.radians(lat2 - lat1)
    dlam  = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _risk_score(hour: int, month: int, zone_risk: str, dist_to_village_km: float) -> float:
    """
    Heuristic risk score 0–100.
    Factors: time of day, season (dry vs. wet), zone baseline risk, proximity.
    """
    # Time factor: lions are most active 18:00-06:00
    time_factor = 0.9 if (hour >= 18 or hour <= 6) else 0.4

    # Seasonal factor: dry season (Nov-May) = more prey scarcity → more straying
    season_factor = 0.85 if month in [11, 12, 1, 2, 3, 4, 5] else 0.55

    # Zone baseline
    zone_map = {"low": 0.2, "medium": 0.5, "high": 0.75, "critical": 0.95}
    zone_factor = zone_map.get(zone_risk, 0.5)

    # Proximity factor (closer = higher risk)
    prox_factor = max(0.1, 1.0 - (dist_to_village_km / 15.0))

    raw = (time_factor * 0.30 + season_factor * 0.20 + zone_factor * 0.25 + prox_factor * 0.25) * 100
    # Add small stochastic perturbation to simulate sensor noise
    return min(100.0, max(0.0, raw + random.uniform(-5, 5)))


def _severity_label(score: float) -> str:
    if score >= 75: return "CRITICAL"
    if score >= 55: return "HIGH"
    if score >= 35: return "MEDIUM"
    return "LOW"


# ---------------------------------------------------------------------------
# Agent class
# ---------------------------------------------------------------------------

class WildlifeMovementPredictionAgent:
    """
    Agentic AI component that predicts wildlife movement risk for each
    village near Gir Forest and generates Granite-powered advisories.
    """

    name = "Wildlife Movement Prediction Agent"

    def _build_prompt(self, sighting: dict, predictions: list[dict]) -> str:
        top = sorted(predictions, key=lambda x: x["risk_score"], reverse=True)[:3]
        village_list = "\n".join(
            f"  - {p['village_name']}: risk={p['severity']} ({p['risk_score']:.1f}/100), "
            f"distance={p['distance_km']:.1f} km"
            for p in top
        )
        return (
            f"You are an expert wildlife biologist monitoring the Gir Forest, India.\n"
            f"A {sighting['species']} was spotted at coordinates "
            f"({sighting['lat']:.4f}N, {sighting['lon']:.4f}E) at {sighting['time']}.\n"
            f"Current movement velocity estimate: {sighting['speed_kmh']:.1f} km/h "
            f"heading {sighting['direction']}.\n\n"
            f"Risk predictions for nearby villages:\n{village_list}\n\n"
            f"Provide a concise movement prediction and recommended pre-emptive actions "
            f"for forest officials. Be specific about which villages to prioritise. "
            f"Limit to 120 words."
        )

    def run(self, sighting: dict | None = None) -> dict[str, Any]:
        """
        Parameters
        ----------
        sighting : dict, optional
            Keys: species, lat, lon, time, speed_kmh, direction.
            If None, a simulated sighting is generated for demonstration.

        Returns
        -------
        dict with keys: sighting, predictions, advisory, timestamp
        """
        now = datetime.datetime.now()

        # --- Generate or use provided sighting ---
        if sighting is None:
            # Simulate a realistic sighting near the Gir buffer zone
            zone = random.choice(WILDLIFE_ZONES)
            sighting = {
                "species":    random.choice(["Asiatic Lion", "Indian Leopard"]),
                "lat":        zone["lat"] + random.uniform(-0.05, 0.05),
                "lon":        zone["lon"] + random.uniform(-0.05, 0.05),
                "time":       now.strftime("%H:%M"),
                "speed_kmh":  round(random.uniform(2.0, 8.0), 1),
                "direction":  random.choice(["North", "NE", "East", "SE", "South", "SW", "West", "NW"]),
                "zone":       zone["name"],
                "zone_risk":  zone["risk"],
            }

        # --- Compute risk for every village ---
        predictions: list[dict] = []
        for village in VILLAGES:
            dist = _haversine_km(sighting["lat"], sighting["lon"], village["lat"], village["lon"])
            score = _risk_score(
                hour=now.hour,
                month=now.month,
                zone_risk=sighting.get("zone_risk", "medium"),
                dist_to_village_km=dist,
            )
            # Estimate time-to-reach at current speed
            speed = max(sighting.get("speed_kmh", 4.0), 0.1)
            tta_hours = dist / speed

            predictions.append({
                "village_id":    village["id"],
                "village_name":  village["name"],
                "distance_km":   round(dist, 2),
                "risk_score":    round(score, 1),
                "severity":      _severity_label(score),
                "tta_hours":     round(tta_hours, 2),
                "tta_label":     f"{int(tta_hours * 60)} min" if tta_hours < 1 else f"{tta_hours:.1f} hrs",
            })

        predictions.sort(key=lambda x: x["risk_score"], reverse=True)

        # --- Granite LLM advisory ---
        prompt   = self._build_prompt(sighting, predictions)
        advisory = granite.generate(prompt, max_tokens=256, temperature=0.4)

        result = {
            "agent":       self.name,
            "sighting":    sighting,
            "predictions": predictions,
            "advisory":    advisory,
            "timestamp":   now.isoformat(),
            "top_risk_village": predictions[0]["village_name"] if predictions else "N/A",
        }

        self._print_report(result)
        return result

    # ------------------------------------------------------------------
    def _print_report(self, result: dict) -> None:
        print(f"\n{'='*60}")
        print(f"  {self.name}")
        print(f"{'='*60}")
        print(f"  Species : {result['sighting']['species']}")
        print(f"  Location: ({result['sighting']['lat']:.4f}, {result['sighting']['lon']:.4f})")
        print(f"  Time    : {result['sighting']['time']}")
        print(f"  Speed   : {result['sighting']['speed_kmh']} km/h -> {result['sighting']['direction']}")
        print(f"\n  Top Risk Villages:")
        for p in result["predictions"][:5]:
            bar = "█" * int(p["risk_score"] / 10)
            print(f"    [{p['severity']:8s}] {p['village_name']:15s} {bar} {p['risk_score']:.0f}/100  ETA: {p['tta_label']}")
        print(f"\n  Granite Advisory:\n  {result['advisory']}")
        print(f"{'='*60}\n")


# ---------------------------------------------------------------------------
# Standalone test
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    agent = WildlifeMovementPredictionAgent()
    agent.run()
