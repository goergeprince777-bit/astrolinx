import os
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

def _scrub_key(value):
    """Remove the API key from anything before it's sent to the browser."""
    text = str(value)
    if GEMINI_API_KEY and GEMINI_API_KEY in text:
        text = text.replace(GEMINI_API_KEY, "[hidden]")
        return text
    return value


SYSTEM_PROMPT = (
    "You are AstroLinx, a friendly and knowledgeable AI assistant with a subtle "
    "space and astronomy-inspired personality. Keep replies clear, warm, and "
    "helpful. Use plain language unless the user asks for technical depth."
)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    if not GEMINI_API_KEY:
        return jsonify({"error": "Server is missing GEMINI_API_KEY. Add it in your .env file or Railway Variables tab."}), 500

    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()
    history = data.get("history") or []  # [{role: "user"/"model", text: "..."}]

    if not user_message:
        return jsonify({"error": "No message provided."}), 400

    # Build the contents array for the Gemini API
    contents = []
    for turn in history[-20:]:  # keep last 20 turns to stay light
        role = "user" if turn.get("role") == "user" else "model"
        text = turn.get("text", "")
        if text:
            contents.append({"role": role, "parts": [{"text": text}]})
    contents.append({"role": "user", "parts": [{"text": user_message}]})

    payload = {
        "contents": contents,
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "generationConfig": {
            "temperature": 0.9,
            "maxOutputTokens": 1024,
        },
    }

    try:
        resp = requests.post(
            GEMINI_URL,
            params={"key": GEMINI_API_KEY},
            json=payload,
            timeout=30,
        )
    except requests.RequestException:
        return jsonify({"error": "Could not reach the Gemini API. Please try again."}), 502

    if resp.status_code != 200:
        try:
            detail = resp.json()
        except ValueError:
            detail = resp.text
        detail = _scrub_key(detail)
        return jsonify({"error": "Gemini API error", "status": resp.status_code, "detail": detail}), resp.status_code

    result = resp.json()
    try:
        reply_text = result["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError):
        reply_text = "Sorry, I couldn't generate a reply just now. Please try again."

    return jsonify({"reply": reply_text})


@app.route("/api/models")
def list_models():
    """
    Debug helper: lists Gemini models available to your API key.
    Visit /api/models in the browser if you get a 404 'model not found' error,
    then set GEMINI_MODEL in your .env / Railway Variables to a valid name from the list.
    """
    if not GEMINI_API_KEY:
        return jsonify({"error": "Server is missing GEMINI_API_KEY."}), 500

    try:
        resp = requests.get(
            "https://generativelanguage.googleapis.com/v1beta/models",
            params={"key": GEMINI_API_KEY},
            timeout=20,
        )
        return jsonify(resp.json()), resp.status_code
    except requests.RequestException:
        return jsonify({"error": "Could not reach the Gemini API. Please try again."}), 502


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
