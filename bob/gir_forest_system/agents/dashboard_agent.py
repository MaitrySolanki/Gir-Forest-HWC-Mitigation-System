"""
Agent 5 – Conflict Hotspot Dashboard Agent
==========================================
Aggregates data from all other agents, identifies conflict hotspots,
computes trend analytics, and produces a Granite-powered situational
summary for forest management decision-makers.
"""

import datetime
import random
import math
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import VILLAGES, WILDLIFE_ZONES, RESPONSE_TEAMS
from granite_client import granite


# ---------------------------------------------------------------------------
# Synthetic historical data generator (for demo)
# ---------------------------------------------------------------------------

def _generate_historical_incidents(days: int = 90) -> list[dict]:
    """Generate synthetic incident history for the past `days` days."""
    incidents = []
    now = datetime.datetime.now()
    species_list = ["Asiatic Lion", "Indian Leopard", "Sloth Bear"]
    incident_types = ["Sighting", "Livestock Attack", "Human Approach", "Property Damage"]

    for _ in range(random.randint(40, 80)):
        days_ago    = random.randint(0, days)
        incident_dt = now - datetime.timedelta(days=days_ago)
        village     = random.choice(VILLAGES)
        zone        = random.choice(WILDLIFE_ZONES)
        incidents.append({
            "date":        incident_dt.strftime("%Y-%m-%d"),
            "time":        f"{random.randint(0,23):02d}:{random.randint(0,59):02d}",
            "village_id":  village["id"],
            "village":     village["name"],
            "species":     random.choice(species_list),
            "type":        random.choice(incident_types),
            "zone":        zone["name"],
            "severity":    random.choices(
                               ["LOW", "MEDIUM", "HIGH", "CRITICAL"],
                               weights=[40, 30, 20, 10]
                           )[0],
            "resolved":    random.random() > 0.2,
            "livestock_lost": random.randint(0, 3) if "Attack" in incident_types[1] else 0,
        })
    return sorted(incidents, key=lambda x: x["date"], reverse=True)


# ---------------------------------------------------------------------------
# Agent class
# ---------------------------------------------------------------------------

class DashboardAgent:
    """
    Builds a real-time conflict hotspot dashboard and situational overview.
    """

    name = "Conflict Hotspot Dashboard Agent"

    # ------------------------------------------------------------------
    def run(self, movement_result: dict, alert_result: dict,
            response_result: dict, compensation_results: list) -> dict:
        """
        Parameters
        ----------
        movement_result     : from WildlifeMovementPredictionAgent
        alert_result        : from VillageAlertAgent
        response_result     : from ResponseCoordinationAgent
        compensation_results: from CompensationAssistantAgent

        Returns
        -------
        Consolidated dashboard dict
        """
        now        = datetime.datetime.now()
        history    = _generate_historical_incidents(90)

        # ── Hotspot analysis ──────────────────────────────────────────
        hotspots   = self._compute_hotspots(history)

        # ── Trend metrics ─────────────────────────────────────────────
        trends     = self._compute_trends(history)

        # ── Active situation ──────────────────────────────────────────
        active     = self._active_situation(movement_result, alert_result, response_result)

        # ── Compensation summary ──────────────────────────────────────
        comp_summary = self._compensation_summary(compensation_results)

        # ── Team availability ─────────────────────────────────────────
        team_status = self._team_status(response_result)

        # ── Granite executive summary ──────────────────────────────────
        exec_summary = self._build_exec_summary(hotspots, trends, active, comp_summary)

        result = {
            "agent":              self.name,
            "dashboard_time":     now.strftime("%Y-%m-%d %H:%M:%S"),
            "active_incident":    active,
            "hotspots":           hotspots,
            "trends_90d":         trends,
            "compensation":       comp_summary,
            "team_status":        team_status,
            "executive_summary":  exec_summary,
            "total_incidents_90d": len(history),
        }

        self._print_report(result)
        return result

    # ------------------------------------------------------------------
    # Private: analysis methods
    # ------------------------------------------------------------------
    def _compute_hotspots(self, history: list[dict]) -> list[dict]:
        village_counts: dict[str, int] = {}
        for inc in history:
            v = inc["village"]
            village_counts[v] = village_counts.get(v, 0) + 1

        hotspots = []
        for village in VILLAGES:
            count     = village_counts.get(village["name"], 0)
            risk_idx  = min(100, count * 2)
            hotspots.append({
                "village":         village["name"],
                "lat":             village["lat"],
                "lon":             village["lon"],
                "incident_count":  count,
                "risk_index":      risk_idx,
                "hotspot_level":   "CRITICAL" if risk_idx >= 70 else
                                   "HIGH"     if risk_idx >= 45 else
                                   "MEDIUM"   if risk_idx >= 25 else "LOW",
            })
        return sorted(hotspots, key=lambda x: x["risk_index"], reverse=True)

    def _compute_trends(self, history: list[dict]) -> dict:
        now = datetime.datetime.now()
        periods = {
            "last_7d":  [i for i in history if (now - datetime.datetime.strptime(i["date"], "%Y-%m-%d")).days <= 7],
            "last_30d": [i for i in history if (now - datetime.datetime.strptime(i["date"], "%Y-%m-%d")).days <= 30],
            "last_90d": history,
        }
        by_species: dict[str, int] = {}
        for inc in history:
            s = inc["species"]
            by_species[s] = by_species.get(s, 0) + 1

        by_type: dict[str, int] = {}
        for inc in history:
            t = inc["type"]
            by_type[t] = by_type.get(t, 0) + 1

        # Night vs day incidents
        night = sum(1 for i in history if int(i["time"].split(":")[0]) >= 18 or int(i["time"].split(":")[0]) <= 6)

        return {
            "count_7d":      len(periods["last_7d"]),
            "count_30d":     len(periods["last_30d"]),
            "count_90d":     len(periods["last_90d"]),
            "by_species":    by_species,
            "by_type":       by_type,
            "night_ratio":   round(night / max(len(history), 1) * 100, 1),
            "resolution_rate": round(
                sum(1 for i in history if i["resolved"]) / max(len(history), 1) * 100, 1
            ),
        }

    def _active_situation(self, mv: dict, al: dict, resp: dict) -> dict:
        return {
            "species":          mv["sighting"]["species"],
            "location":         {"lat": mv["sighting"]["lat"], "lon": mv["sighting"]["lon"]},
            "top_risk_village": mv["top_risk_village"],
            "alerts_sent":      al["alerts_issued"],
            "teams_deployed":   len(resp["teams_deployed"]),
            "deployment_order": resp["deployment_order"],
            "severity":         mv["predictions"][0]["severity"] if mv["predictions"] else "UNKNOWN",
        }

    def _compensation_summary(self, results: list) -> dict:
        if not results:
            return {"total_claims": 0, "total_amount_inr": 0}
        total_amount = sum(r.get("total_compensation_inr", 0) for r in results)
        approved     = sum(1 for r in results if r.get("status") == "APPROVED_FOR_PROCESSING")
        return {
            "total_claims":       len(results),
            "approved":           approved,
            "pending":            len(results) - approved,
            "total_amount_inr":   total_amount,
        }

    def _team_status(self, resp: dict) -> list[dict]:
        dispatched_ids = {t["id"] for t in resp.get("teams_deployed", [])}
        return [
            {
                "team":    t["name"],
                "status":  "DEPLOYED" if t["id"] in dispatched_ids else "STANDBY",
                "members": t["members"],
            }
            for t in RESPONSE_TEAMS
        ]

    def _build_exec_summary(self, hotspots, trends, active, comp) -> str:
        top3 = ", ".join(f"{h['village']} ({h['hotspot_level']})" for h in hotspots[:3])
        prompt = (
            f"You are the Chief Wildlife Warden of Gir Forest, Gujarat.\n"
            f"Current active incident: {active['species']} near {active['top_risk_village']} "
            f"[{active['severity']}]. {active['alerts_sent']} villages alerted. "
            f"{active['teams_deployed']} team(s) deployed.\n\n"
            f"90-day statistics: {trends['count_90d']} incidents, "
            f"{trends['resolution_rate']}% resolved. "
            f"Night incidents: {trends['night_ratio']}%.\n"
            f"Top conflict hotspots: {top3}.\n"
            f"Compensation claims: {comp['total_claims']} filed, "
            f"₹{comp.get('total_amount_inr', 0):,} total.\n\n"
            f"Write a 3-sentence executive summary for a daily briefing report covering: "
            f"current situation, key trends, and one strategic recommendation. "
            f"Professional tone."
        )
        return granite.generate(prompt, max_tokens=200, temperature=0.4)

    # ------------------------------------------------------------------
    def _print_report(self, r: dict) -> None:
        print(f"\n{'='*60}")
        print(f"  {self.name}")
        print(f"  Dashboard Time: {r['dashboard_time']}")
        print(f"{'='*60}")
        print(f"\n  🔴 ACTIVE INCIDENT")
        ai = r["active_incident"]
        print(f"    Species  : {ai['species']}")
        print(f"    Severity : {ai['severity']}")
        print(f"    Village  : {ai['top_risk_village']}")
        print(f"    Alerts   : {ai['alerts_sent']} villages | Teams: {ai['teams_deployed']}")

        print(f"\n  📍 TOP CONFLICT HOTSPOTS (90 days):")
        for h in r["hotspots"][:5]:
            bar = "█" * int(h["risk_index"] / 10)
            print(f"    {h['village']:15s} {bar:10s} {h['risk_index']}/100 [{h['hotspot_level']}]")

        t = r["trends_90d"]
        print(f"\n  📊 TRENDS (90 days = {r['total_incidents_90d']} incidents)")
        print(f"    Last 7d: {t['count_7d']} | Last 30d: {t['count_30d']}")
        print(f"    Night incidents: {t['night_ratio']}% | Resolved: {t['resolution_rate']}%")
        print(f"    By species: { {k: v for k, v in t['by_species'].items()} }")

        print(f"\n  🏥 COMPENSATION: {r['compensation']['total_claims']} claims | "
              f"₹{r['compensation'].get('total_amount_inr', 0):,}")

        print(f"\n  👥 TEAM STATUS:")
        for ts in r["team_status"]:
            icon = "🟢" if ts["status"] == "STANDBY" else "🔴"
            print(f"    {icon} {ts['team']:25s} {ts['status']}")

        print(f"\n  📋 EXECUTIVE SUMMARY:\n  {r['executive_summary']}")
        print(f"{'='*60}\n")


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    from agents.wildlife_movement_agent import WildlifeMovementPredictionAgent
    from agents.village_alert_agent import VillageAlertAgent
    from agents.response_coordination_agent import ResponseCoordinationAgent
    from agents.compensation_agent import CompensationAssistantAgent
    mv   = WildlifeMovementPredictionAgent().run()
    al   = VillageAlertAgent().run(mv)
    resp = ResponseCoordinationAgent().run(mv, al)
    comp = CompensationAssistantAgent().run()
    DashboardAgent().run(mv, al, resp, comp)
