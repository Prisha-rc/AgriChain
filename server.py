"""
AgriChain — Flask Backend Server
Serves the React frontend and provides API endpoints for
forum, crop recommendation, weather simulation, and AI chatbot.
"""

import csv
import os
import random
import json
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FORUM_CSV = os.path.join(BASE_DIR, "forum.csv")
CROPS_CSV = os.path.join(BASE_DIR, "crops.csv")

app = Flask(__name__, static_folder=".", static_url_path="")
CORS(app)

# ---------------------------------------------------------------------------
# CSV initialization — creates files with sample data on first run
# ---------------------------------------------------------------------------

def init_forum_csv():
    if os.path.exists(FORUM_CSV):
        return
    rows = [
        {"id": "1", "user_role": "Farmer",   "question": "What is the best crop for clay soil in monsoon?",          "timestamp": "2026-03-28 10:15:00"},
        {"id": "2", "user_role": "Retailer", "question": "Where can I source organic rice in bulk?",                 "timestamp": "2026-03-29 14:30:00"},
        {"id": "3", "user_role": "Farmer",   "question": "How to reduce water usage for wheat cultivation?",         "timestamp": "2026-03-30 09:00:00"},
        {"id": "4", "user_role": "Admin",    "question": "Can we get a subsidy tracker added to the platform?",      "timestamp": "2026-04-01 16:45:00"},
    ]
    with open(FORUM_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "user_role", "question", "timestamp"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"[init] Created {FORUM_CSV} with {len(rows)} sample rows")


def init_crops_csv():
    if os.path.exists(CROPS_CSV):
        return
    rows = [
        {"soil_type": "Clay",    "crop_name": "Rice",        "expected_profit": "₹25,000/acre", "risk_level": "Low"},
        {"soil_type": "Clay",    "crop_name": "Wheat",       "expected_profit": "₹18,000/acre", "risk_level": "Medium"},
        {"soil_type": "Sandy",   "crop_name": "Groundnut",   "expected_profit": "₹22,000/acre", "risk_level": "Medium"},
        {"soil_type": "Sandy",   "crop_name": "Watermelon",  "expected_profit": "₹30,000/acre", "risk_level": "High"},
        {"soil_type": "Loamy",   "crop_name": "Sugarcane",   "expected_profit": "₹35,000/acre", "risk_level": "Low"},
        {"soil_type": "Loamy",   "crop_name": "Maize",       "expected_profit": "₹20,000/acre", "risk_level": "Low"},
        {"soil_type": "Red",     "crop_name": "Millet",      "expected_profit": "₹15,000/acre", "risk_level": "Low"},
        {"soil_type": "Red",     "crop_name": "Cotton",      "expected_profit": "₹28,000/acre", "risk_level": "High"},
        {"soil_type": "Black",   "crop_name": "Soybean",     "expected_profit": "₹24,000/acre", "risk_level": "Medium"},
        {"soil_type": "Black",   "crop_name": "Cotton",      "expected_profit": "₹32,000/acre", "risk_level": "Medium"},
        {"soil_type": "Alluvial","crop_name": "Rice",        "expected_profit": "₹27,000/acre", "risk_level": "Low"},
        {"soil_type": "Alluvial","crop_name": "Jute",        "expected_profit": "₹19,000/acre", "risk_level": "Medium"},
    ]
    with open(CROPS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["soil_type", "crop_name", "expected_profit", "risk_level"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"[init] Created {CROPS_CSV} with {len(rows)} sample rows")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def read_csv(path):
    """Read a CSV and return a list of dicts."""
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def next_forum_id():
    rows = read_csv(FORUM_CSV)
    if not rows:
        return 1
    return max(int(r["id"]) for r in rows) + 1


# ---------------------------------------------------------------------------
# Routes — Static Frontend
# ---------------------------------------------------------------------------

@app.route("/")
def serve_index():
    return send_from_directory(BASE_DIR, "index.html")


# ---------------------------------------------------------------------------
# API — Forum
# ---------------------------------------------------------------------------

@app.route("/api/forum", methods=["GET"])
def get_forum():
    rows = read_csv(FORUM_CSV)
    return jsonify(rows)


@app.route("/api/forum", methods=["POST"])
def post_forum():
    data = request.get_json(force=True)
    question = data.get("question", "").strip()
    user_role = data.get("user_role", "Farmer")
    if not question:
        return jsonify({"error": "Question cannot be empty"}), 400

    new_row = {
        "id": str(next_forum_id()),
        "user_role": user_role,
        "question": question,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(FORUM_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "user_role", "question", "timestamp"])
        writer.writerow(new_row)

    return jsonify(new_row), 201


# ---------------------------------------------------------------------------
# API — Crop Recommendation
# ---------------------------------------------------------------------------

@app.route("/api/recommend", methods=["POST"])
def recommend_crops():
    data = request.get_json(force=True)
    soil_type = data.get("soil_type", "").strip()
    location = data.get("location", "").strip()

    if not soil_type:
        return jsonify({"error": "soil_type is required"}), 400

    all_crops = read_csv(CROPS_CSV)
    matches = [c for c in all_crops if c["soil_type"].lower() == soil_type.lower()]

    return jsonify({
        "soil_type": soil_type,
        "location": location,
        "recommendations": matches,
    })


# ---------------------------------------------------------------------------
# API — Weather (simulated)
# ---------------------------------------------------------------------------

@app.route("/api/weather", methods=["GET"])
def weather():
    return jsonify({
        "rainfall_mm": round(random.uniform(50, 350), 1),
        "yield_prediction_pct": round(random.uniform(55, 98), 1),
        "temperature_c": round(random.uniform(22, 42), 1),
        "humidity_pct": round(random.uniform(40, 95), 1),
        "season": random.choice(["Kharif", "Rabi", "Zaid"]),
    })


# ---------------------------------------------------------------------------
# API — AI Chatbot (Gemini with fallback)
# ---------------------------------------------------------------------------

EXPERT_RESPONSES = [
    "Based on traditional farming wisdom, rotating crops between legumes and cereals improves soil nitrogen levels significantly. Consider planting moong dal after your wheat harvest.",
    "For your soil type, I recommend using vermicompost instead of chemical fertilizers. It improves water retention by up to 30% and costs less in the long run.",
    "The ideal time for sowing Rabi crops in your region is mid-October to November. Make sure to prepare the land with adequate irrigation channels.",
    "Drip irrigation can reduce your water usage by 40-60% compared to flood irrigation. Government subsidies under PMKSY can cover up to 55% of installation costs.",
    "Neem-based organic pesticide is very effective against aphids and whiteflies. Mix 5ml neem oil per litre of water and spray early morning for best results.",
    "To protect crops from unseasonal rain, consider raised-bed farming. It improves drainage and reduces root rot risk substantially.",
]


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    message = data.get("message", "").strip()
    api_key = data.get("api_key", "").strip()

    if not message:
        return jsonify({"error": "Message cannot be empty"}), 400

    # Try Gemini if key is provided
    if api_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-2.0-flash")
            prompt = (
                "You are AgriChain AI, an expert agricultural advisor for Indian farmers. "
                "Provide practical, concise advice. Answer in the same language the user asks in.\n\n"
                f"User: {message}"
            )
            response = model.generate_content(prompt)
            return jsonify({"reply": response.text, "source": "gemini"})
        except Exception as e:
            return jsonify({
                "reply": f"Gemini API error: {str(e)}. Falling back to expert advice.\n\n{random.choice(EXPERT_RESPONSES)}",
                "source": "fallback",
            })

    # Fallback — hardcoded expert advice
    return jsonify({
        "reply": random.choice(EXPERT_RESPONSES),
        "source": "expert",
    })


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    init_forum_csv()
    init_crops_csv()
    print("\n🌾  AgriChain server running at http://localhost:5000\n")
    app.run(debug=True, port=5000)
