"""
API Gateway for the Autonomous Affiliate Blog Agent System.
Maps LLM endpoint selection to the orchestrator service.
"""
import os
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

ORCHESTRATOR_URL = os.getenv("ORCHESTRATOR_URL", "http://localhost:8001")
MODEL_CONFIGS = {
    "ollama:llama3:8b": {"default": True},
    "ollama:phi3:mini": {"default": True, "context_window": 128000},
    "groq:llama3-8b-8192": {"latency": "~250ms"},
    "ollama:llama3.2:3b": {"fastest": True},
}


@app.route("/api/v1/orchestrator/run", methods=["POST", "PUT"])
def run_orchestrator():
    """
    Main orchestration endpoint.
    Routes requests to the Python orchestrator via HTTP.
    """
    try:
        response = requests.post(ORCHESTRATOR_URL, json=request.json)
        response.raise_for_status()
        return jsonify(response.json())
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/v1/orchestrator/status", methods=["GET"])
def get_status():
    response = requests.get(ORCHESTRATOR_URL)
    return jsonify(response.json())


if __name__ == "__main__":
    app.run(port=5000, debug=True)
