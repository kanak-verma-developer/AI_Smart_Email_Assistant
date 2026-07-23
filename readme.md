# AI Smart Email Assistant

A single-page web app that drafts, retones, summarizes, proofreads, and translates
emails using Google Gemini — Flask backend, vanilla HTML/CSS/JS frontend, no build step.

## Features
| Tab | What it does |
|---|---|
| Compose | Generates a full email from a plain-English description of what you want to say |
| Retone | Rewrites a pasted email in a different tone (formal, friendly, assertive, etc.) |
| Digest | Summarizes a long email into an overview + key action points |
| Proof | Fixes grammar/spelling while keeping the original tone and meaning |
| Translate | Translates a pasted email into any language you type in |

## 1. Get a free Gemini API key
Go to https://aistudio.google.com/app/apikey and generate a key (free tier).

## 2. Setup
```bash
cd smart-email-assistant
pip install -r requirements.txt
cp .env.example .env
# open .env and paste your key:
# GEMINI_API_KEY=your_actual_key
```

## 3. Run
```bash
python app.py
```
Open **http://localhost:5000** in your browser.

## Project structure
```
smart-email-assistant/
├── app.py              # Flask backend, 5 API routes, all Gemini calls
├── requirements.txt
├── .env.example
├── templates/
│   └── index.html      # Single-page UI
└── static/
    ├── style.css        # Postal/correspondence-themed design
    └── script.js        # Tab switching + fetch() calls to the API
```

## How it works (for your demo/explanation)
- Each tab is a form. On submit, JS sends a `POST` to the matching Flask route
  (`/api/generate`, `/api/rewrite`, `/api/summarize`, `/api/grammar`, `/api/translate`).
- Each route builds a task-specific prompt (see `app.py`) and calls
  `model.generate_content(prompt)` on Gemini 1.5 Flash.
- The response text is cleaned up and returned as JSON, then rendered in the
  "letter" panel on the right.

## Ideas to extend it further
- Add a "history" sidebar (store past generations in-memory or in SQLite)
- Add a "send via Gmail API" button for a true end-to-end demo
- Add streaming responses (Gemini supports `stream=True`) so text types out live
- Deploy: Render/Railway for the Flask backend (free tier works fine for a demo)