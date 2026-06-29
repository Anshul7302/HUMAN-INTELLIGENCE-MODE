from flask import Flask, request, jsonify, render_template, redirect, session
from database import create_table, save_memory, get_memory, create_user, check_user
import requests

app = Flask(__name__)
app.secret_key = "secret123"

#API key here
API_KEY = "sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxx"


create_table()


# ─── AI FUNCTION ─────────────────────────
def think(user_input):
    history = get_memory(5)

    memory_text = ""
    for h in history:
        memory_text += f"User: {h[0]}\nAI: {h[1]}\n"

    prompt = f"""
You are HIM — a human-like AI.

Previous Conversation:
{memory_text}

User: {user_input}

Reply naturally:
"""

    try:
        # If no API key
        if not API_KEY:
            return "⚠️ Please add your OpenRouter API key."

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "HTTP-Referer": "http://localhost:5000",
                "X-OpenRouter-Title": "Human AI",
                "Content-Type": "application/json"
            },
            json={
                # ✅ Free model (safe)
                 "model": "meta-llama/llama-3-8b-instruct",

                "messages": [
                    {"role": "system", "content": "You are a helpful human-like AI."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 300
            },
            timeout=30
        )

        data = response.json()
        print("DEBUG:", data)

        # Safe response handling
        if "choices" in data:
            result = data["choices"][0]["message"]["content"]
        elif "error" in data:
            # fallback for viva/demo
            result = "⚠️ AI temporarily unavailable. Demo response: Hello, I am Human AI!"
        else:
            result = "⚠️ Unexpected API response"

    except Exception as e:
        result = "⚠️ System Error: " + str(e)

    save_memory(user_input, result)
    return result


# ─── PAGE ROUTES ─────────────────────────
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/signup")
def signup():
    return render_template("signup.html")


@app.route("/chat")
def chat_page():
    if "user" not in session:
        return redirect("/login")
    return render_template("chat.html")


# ─── LOGIN CHECK (FOR INDEX PAGE) ─────────────────
@app.route("/check_login")
def check_login():
    return jsonify({"logged_in": "user" in session})


# ─── SIGNUP API ─────────────────────────
@app.route("/signup_api", methods=["POST"])
def signup_api():
    data = request.get_json()

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({"success": False, "message": "All fields required"})

    success = create_user(name, email, password)

    if success:
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "message": "Email already exists"})


# ─── LOGIN API ─────────────────────────
@app.route("/login_api", methods=["POST"])
def login_api():
    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    user = check_user(email, password)

    if user:
        session["user"] = email
        return jsonify({"success": True})
    else:
        return jsonify({"success": False, "message": "Invalid credentials"})


# ─── CHAT API ─────────────────────────
@app.route("/chat_api", methods=["POST"])
def chat_api():
    if "user" not in session:
        return jsonify({"reply": "⚠️ Please login first"})

    data = request.get_json()
    user_input = data.get("message")

    reply = think(user_input)

    return jsonify({"reply": reply})


# ─── LOGOUT ─────────────────────────
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


# ─── RUN ─────────────────────────
if __name__ == "__main__":
    app.run(debug=True)