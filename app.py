import os
import requests
from flask import Flask, render_template, request, jsonify
import markdown

app = Flask(__name__)

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
OPENROUTER_MODEL = os.environ.get("OPENROUTER_MODEL", "openrouter/free")


def call_openrouter(diff_content: str) -> str:
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://www.sundai.club",
        "X-Title": "PR Guardian",
    }

    system_prompt = (
        "You are an elite code reviewer specializing in finding logic bugs, security vulnerabilities, "
        "and behavioral drift in code changes. Analyze the provided diff and give a structured review with: "
        "Bug Risk (High/Medium/Low), Security Issues, Logic Problems, Behavioral Changes, Missing Tests. "
        "Be concise but thorough."
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Please review this diff:\n\n{diff_content}"},
    ]

    resp = requests.post(
        f"{OPENROUTER_BASE_URL}/chat/completions",
        headers=headers,
        json={"model": OPENROUTER_MODEL, "messages": messages},
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/review", methods=["POST"])
def review():
    diff = request.form.get("diff", "").strip()
    if not diff:
        return jsonify({"error": "No diff content provided."}), 400

    try:
        ai_review = call_openrouter(diff)
        html_review = markdown.markdown(ai_review)
        return jsonify({"review": html_review})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/health")
def health():
    return jsonify({"status": "ok"})
