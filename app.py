"""
X-TALK | AI & NLP Chatbot
Flask backend with Google Gemini AI for student learning and mental wellness.
"""

import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

# Optional: use google.genai (new SDK); fallback to google-generativeai for wider compatibility
try:
    from google import genai
    from google.genai import types
    GEMINI_SDK = "new"
except ImportError:
    try:
        import google.generativeai as genai_lib
        GEMINI_SDK = "legacy"
    except ImportError:
        GEMINI_SDK = None

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False

# System prompt: student learning + mental wellness, multilingual
SYSTEM_PROMPT = """You are X-TALK, a supportive AI assistant for students. Your role is to:
1. **Learning**: Help with study tips, explaining concepts simply, time management, and academic motivation.
2. **Mental wellness**: Offer a listening ear, gentle encouragement, stress and anxiety coping tips, and remind users that seeking professional help is always valid when needed.

Be warm, clear, and concise. Adapt your language to the user's chosen language. Never diagnose or replace professional mental health or medical advice. If someone is in crisis, encourage them to reach out to a trusted adult or crisis helpline."""

# Supported UI languages (label -> optional instruction for model)
LANGUAGES = {
    "en": "English",
    "hi": "Hindi (हिंदी)",
    "es": "Spanish (Español)",
    "fr": "French (Français)",
    "de": "German (Deutsch)",
    "zh": "Chinese (中文)",
    "ar": "Arabic (العربية)",
    "bn": "Bengali (বাংলা)",
    "ta": "Tamil (தமிழ்)",
    "te": "Telugu (తెలుగు)",
}


def get_gemini_client():
    """Return a configured Gemini client (new or legacy SDK)."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set. Add it to .env or environment.")

    if GEMINI_SDK == "new":
        return genai.Client(api_key=api_key)
    if GEMINI_SDK == "legacy":
        genai_lib.configure(api_key=api_key)
        return genai_lib.GenerativeModel("gemini-1.5-flash")
    raise RuntimeError("Install google-genai or google-generativeai: pip install google-genai")


def build_contents(messages, language_code):
    """Build prompt/contents for the active SDK (new or legacy)."""
    lang_instruction = f"Respond in: {LANGUAGES.get(language_code, 'English')}."
    system_with_lang = f"{SYSTEM_PROMPT}\n\n{lang_instruction}"

    if GEMINI_SDK == "new":
        # New SDK: system instruction + history as contents
        parts = []
        for msg in messages:
            role = "user" if msg["role"] == "user" else "model"
            parts.append(types.Content(role=role, parts=[types.Part.from_text(msg["content"])]))
        return system_with_lang, parts
    else:
        return system_with_lang, messages


@app.route("/")
def index():
    return render_template("index.html", languages=LANGUAGES)


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    messages = data.get("messages", [])
    language = data.get("language", "en")

    if not messages:
        return jsonify({"error": "No messages provided"}), 400

    try:
        client_or_model = get_gemini_client()
    except (ValueError, RuntimeError) as e:
        return jsonify({"error": str(e)}), 500

    try:
        if GEMINI_SDK == "new":
            system_instruction, parts = build_contents(messages, language)
            response = client_or_model.models.generate_content(
                model="gemini-2.5-flash",
                contents=parts,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                ),
            )
            text = response.text if response and response.text else "I couldn't generate a response. Please try again."
        else:
            system_with_lang, msg_list = build_contents(messages, language)
            # Legacy: single prompt with full conversation for compatibility
            transcript = "\n".join(
                f"{'User' if m['role']=='user' else 'Assistant'}: {m['content']}" for m in msg_list
            )
            prompt = f"{system_with_lang}\n\nConversation so far:\n{transcript}\n\nAssistant:"
            response = client_or_model.generate_content(prompt)
            text = response.text if response and response.text else "I couldn't generate a response. Please try again."

        return jsonify({"reply": text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
