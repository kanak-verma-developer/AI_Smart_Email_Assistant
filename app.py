"""
AI Smart Email Assistant — Backend
-----------------------------------
Flask server exposing 5 endpoints, each backed by Google Gemini:
  1. /api/generate   -> draft a professional email from bullet points/intent
  2. /api/rewrite    -> rewrite an email's tone (formal / friendly / assertive / apologetic)
  3. /api/summarize  -> summarize a long email into key points
  4. /api/grammar    -> fix grammar/spelling while preserving meaning & tone
  5. /api/translate  -> translate an email into another language

Run:
    pip install -r requirements.txt
    set your GEMINI_API_KEY in .env (copy .env.example)
    python app.py
Then open http://localhost:5000
"""

import utils.session
import os
import re
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    print("\n⚠️  WARNING: GEMINI_API_KEY not set. Copy .env.example to .env and add your key.\n")
else:
    genai.configure(api_key=API_KEY)

MODEL_NAME =  "gemini-2.5-flash"  

app = Flask(__name__)


def call_gemini(prompt: str) -> str:
    """Send a prompt to Gemini and return clean text output."""
    if not API_KEY:
        raise RuntimeError("Server is missing GEMINI_API_KEY. Add it to your .env file.")
    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content(prompt)
    text = (response.text or "").strip()
    # Strip stray markdown fences the model sometimes adds
    text = re.sub(r"^```[a-zA-Z]*\n?|```$", "", text).strip()
    return text


def error_response(e, code=500):
    return jsonify({"error": str(e)}), code


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def generate_email():
    data = request.get_json(force=True)
    intent = (data.get("intent") or "").strip()
    tone = data.get("tone", "professional")
    recipient = data.get("recipient", "").strip()

    if not intent:
        return error_response("Please describe what the email should say.", 400)

    prompt = f"""You are an expert email writer. Write a complete, ready-to-send email.

Context / what the email needs to say:
\"\"\"{intent}\"\"\"

Recipient / audience: {recipient or "not specified, keep it general"}
Desired tone: {tone}

Rules:
- Include a suitable subject line as the first line, formatted as "Subject: ..."
- Then a blank line, then the email body.
- Keep it concise, natural, and well-structured (greeting, body, sign-off).
- Do not include placeholder brackets like [Your Name] unless truly necessary; if needed, use minimal generic placeholders.
- Output ONLY the email, nothing else."""

    try:
        result = call_gemini(prompt)
        return jsonify({"result": result})
    except Exception as e:
        return error_response(e)


@app.route("/api/rewrite", methods=["POST"])
def rewrite_tone():
    data = request.get_json(force=True)
    email_text = (data.get("email") or "").strip()
    tone = data.get("tone", "formal")

    if not email_text:
        return error_response("Please paste an email to rewrite.", 400)

    prompt = f"""Rewrite the following email in a {tone} tone.
Preserve the original meaning, facts, and intent exactly — only change wording, tone, and structure as needed.
Keep the subject line if one exists, adapted to match the new tone.

Original email:
\"\"\"{email_text}\"\"\"

Output ONLY the rewritten email."""

    try:
        result = call_gemini(prompt)
        return jsonify({"result": result})
    except Exception as e:
        return error_response(e)


@app.route("/api/summarize", methods=["POST"])
def summarize_email():
    data = request.get_json(force=True)
    email_text = (data.get("email") or "").strip()

    if not email_text:
        return error_response("Please paste an email to summarize.", 400)

    prompt = f"""Summarize the following email for someone who is busy and wants the key points fast.

Email:
\"\"\"{email_text}\"\"\"

Output format:
- A 1-2 sentence overview
- A short bullet list of key points, action items, or deadlines (only if present)
Keep it tight. Output ONLY the summary."""

    try:
        result = call_gemini(prompt)
        return jsonify({"result": result})
    except Exception as e:
        return error_response(e)


@app.route("/api/grammar", methods=["POST"])
def fix_grammar():
    data = request.get_json(force=True)
    email_text = (data.get("email") or "").strip()

    if not email_text:
        return error_response("Please paste an email to correct.", 400)

    prompt = f"""Correct all grammar, spelling, and punctuation mistakes in the following email.
Preserve the original tone, meaning, and structure as closely as possible — do not rewrite style, only fix errors.

Email:
\"\"\"{email_text}\"\"\"

Output ONLY the corrected email."""

    try:
        result = call_gemini(prompt)
        return jsonify({"result": result})
    except Exception as e:
        return error_response(e)


@app.route("/api/translate", methods=["POST"])
def translate_email():
    data = request.get_json(force=True)
    email_text = (data.get("email") or "").strip()
    language = (data.get("language") or "Spanish").strip()

    if not email_text:
        return error_response("Please paste an email to translate.", 400)

    prompt = f"""Translate the following email into {language}.
Keep it natural and professional in the target language, preserving tone and meaning.
Keep the subject line translated too if present.

Email:
\"\"\"{email_text}\"\"\"

Output ONLY the translated email."""

    try:
        result = call_gemini(prompt)
        return jsonify({"result": result})
    except Exception as e:
        return error_response(e)


if __name__ == "__main__":
    app.run(debug=True, port=5000)