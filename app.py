"""
app.py — Flask API Backend
===========================
Serves the NLP pipeline as a REST API for the React frontend.

Endpoint:
    POST /process   — Process a ticket through the NLP pipeline
    GET  /tickets   — Get all submitted tickets (for admin)
"""

import sys
import os
import json
import uuid
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify
from flask_cors import CORS

from src.cleaning import clean_ticket
from src.preprocessing import preprocess
from src.ner import run_ner
from src.annotator import annotate_ticket

app = Flask(__name__)
CORS(app)  # Allow React dev server (localhost:5173)

# In-memory store for submitted tickets (persists while server runs)
# In production, replace with a database
TICKETS_STORE = []


@app.route("/process", methods=["POST"])
def process_ticket():
    """
    Process a support ticket through the NLP pipeline.

    Request JSON:
        {
            "subject": "order not received",
            "body": "heyy!! my ordr didnt arriv...",
            "user_email": "user@example.com"
        }

    Response JSON:
        {
            "ticket_id": "T-abc123",
            "subject": "...",
            "raw_text": "...",
            "cleaned_text": "...",
            "tokens": "...",
            "lemmas": "...",
            "entities": "...",
            "category": "billing",
            "priority": "high",
            "sentiment": "negative",
            "intent": "complaint",
            "polarity_score": -0.35,
            "submitted_at": "2024-01-15 10:30:00",
            "user_email": "user@example.com"
        }
    """
    data = request.get_json()

    if not data:
        return jsonify({"error": "No JSON data provided"}), 400

    subject = data.get("subject", "").strip()
    body = data.get("body", "").strip()
    user_email = data.get("user_email", "anonymous")

    if not body:
        return jsonify({"error": "Ticket body is required"}), 400

    # Generate unique ticket ID
    ticket_id = "T-" + str(uuid.uuid4())[:8].upper()
    raw_text = f"{subject}. {body}" if subject else body

    try:
        # ── NLP Pipeline ──────────────────────────────────
        cleaned = clean_ticket(raw_text, apply_spell_check=False)
        nlp_result = preprocess(cleaned)
        ner_result = run_ner(cleaned)
        annotations = annotate_ticket(cleaned)

        result = {
            "ticket_id": ticket_id,
            "subject": subject,
            "raw_text": body,
            "cleaned_text": cleaned,
            "sentence_count": len(nlp_result["sentences"]),
            "token_count": len(nlp_result["tokens"]),
            "tokens": " ".join(nlp_result["tokens_no_stop"][:20]),
            "lemmas": " ".join(nlp_result["lemmas"][:20]),
            "entities": ner_result["entities_str"],
            "category": annotations["category"],
            "priority": annotations["priority"],
            "sentiment": annotations["sentiment"],
            "intent": annotations["intent"],
            "polarity_score": annotations["polarity_score"],
            "submitted_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "user_email": user_email
        }

        # Save to in-memory store
        TICKETS_STORE.append(result)
        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/tickets", methods=["GET"])
def get_all_tickets():
    """Return all submitted tickets (admin endpoint)."""
    return jsonify(TICKETS_STORE), 200


@app.route("/tickets/<user_email>", methods=["GET"])
def get_user_tickets(user_email):
    """Return tickets submitted by a specific user."""
    user_tickets = [t for t in TICKETS_STORE if t["user_email"] == user_email]
    return jsonify(user_tickets), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "tickets_count": len(TICKETS_STORE)}), 200


if __name__ == "__main__":
    print("\n" + "="*55)
    print("  NLP Feedback System — Flask API")
    print("  Running at: http://localhost:5000")
    print("="*55 + "\n")
    app.run(debug=True, port=5000)
