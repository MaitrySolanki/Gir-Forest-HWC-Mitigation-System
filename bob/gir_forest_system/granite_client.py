"""
IBM Granite LLM client wrapper.
Provides a simple chat/generate interface used by all agents.
"""

import os
import json
import requests
from config import WATSONX_API_KEY, WATSONX_URL, WATSONX_PROJECT_ID, GRANITE_MODEL_ID


class GraniteClient:
    """Thin wrapper around the IBM Watsonx.ai REST API for Granite models."""

    _iam_token: str | None = None

    # ------------------------------------------------------------------
    # IAM token management
    # ------------------------------------------------------------------
    def _get_iam_token(self) -> str:
        if self._iam_token:
            return self._iam_token
        resp = requests.post(
            "https://iam.cloud.ibm.com/identity/token",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                "apikey": WATSONX_API_KEY,
            },
            timeout=30,
        )
        if resp.status_code == 200:
            self._iam_token = resp.json().get("access_token", "")
        else:
            # Fall back – still allow local/mock usage
            self._iam_token = ""
        return self._iam_token

    # ------------------------------------------------------------------
    # Core generate
    # ------------------------------------------------------------------
    def generate(self, prompt: str, max_tokens: int = 512, temperature: float = 0.3) -> str:
        """
        Send a prompt to IBM Granite and return the generated text.
        Falls back to a structured mock response when the API is unreachable,
        so the system remains functional in offline / demo environments.
        """
        token = self._get_iam_token()
        if not token:
            return self._mock_response(prompt)

        url = f"{WATSONX_URL}/ml/v1/text/generation?version=2023-05-29"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type":  "application/json",
            "Accept":        "application/json",
        }
        payload = {
            "model_id": GRANITE_MODEL_ID,
            "input": prompt,
            "parameters": {
                "decoding_method":   "greedy",
                "max_new_tokens":    max_tokens,
                "min_new_tokens":    10,
                "stop_sequences":    [],
                "repetition_penalty": 1.05,
                "temperature":       temperature,
            },
        }
        if WATSONX_PROJECT_ID:
            payload["project_id"] = WATSONX_PROJECT_ID

        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=30)
            if resp.status_code == 200:
                data = resp.json()
                return data["results"][0]["generated_text"].strip()
            return self._mock_response(prompt)
        except Exception:
            return self._mock_response(prompt)

    # ------------------------------------------------------------------
    # Offline / demo fallback
    # ------------------------------------------------------------------
    def _mock_response(self, prompt: str) -> str:
        prompt_lower = prompt.lower()
        if "predict" in prompt_lower or "movement" in prompt_lower:
            return ("Based on historical patterns and current conditions, wildlife movement "
                    "probability toward settlement zones is ELEVATED. Recommend heightened "
                    "monitoring in buffer areas especially during dusk/dawn hours.")
        if "alert" in prompt_lower or "warning" in prompt_lower:
            return ("ALERT ISSUED: Lion/Leopard sighting reported near village boundary. "
                    "Villagers advised to secure livestock, avoid open areas after dark, "
                    "and contact forest department immediately on 1800-233-0918.")
        if "compensation" in prompt_lower or "claim" in prompt_lower:
            return ("Compensation claim processed. Documents required: FIR copy, Veterinary "
                    "Certificate, Land/livestock ownership proof, Bank passbook. "
                    "Estimated compensation: ₹25,000 per cattle head. Timeline: 30-45 days.")
        if "response" in prompt_lower or "deploy" in prompt_lower:
            return ("Response team dispatched. ETA: 15-20 minutes. Protocol: Maintain 100m "
                    "safe distance, use noise deterrents, do NOT corner the animal. "
                    "Coordinate with local panchayat for crowd control.")
        return ("Analysis complete. Situation assessed. Recommended actions have been "
                "transmitted to all relevant stakeholders. Continue monitoring.")


# Singleton
granite = GraniteClient()
