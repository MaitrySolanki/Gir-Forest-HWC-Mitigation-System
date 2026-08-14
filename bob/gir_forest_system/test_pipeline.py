import sys
sys.path.insert(0, '.')
from agents.wildlife_movement_agent import WildlifeMovementPredictionAgent
from agents.village_alert_agent import VillageAlertAgent
from agents.response_coordination_agent import ResponseCoordinationAgent
from agents.compensation_agent import CompensationAssistantAgent
from agents.dashboard_agent import DashboardAgent

mv   = WildlifeMovementPredictionAgent().run()
al   = VillageAlertAgent().run(mv)
resp = ResponseCoordinationAgent().run(mv, al)
comp = CompensationAssistantAgent().run()
dash = DashboardAgent().run(mv, al, resp, comp)

print("PIPELINE COMPLETE")
print("Species detected :", mv["sighting"]["species"])
print("Top risk village :", mv["top_risk_village"])
print("Alerts issued    :", al["alerts_issued"])
print("Teams deployed   :", len(resp["teams_deployed"]))
print("Claims processed :", len(comp))
total_comp = sum(c["total_compensation_inr"] for c in comp)
print("Total comp (INR) : Rs.", "{:,}".format(total_comp))
print("Hotspots found   :", len(dash["hotspots"]))
print("Exec summary     :", dash["executive_summary"][:120])
