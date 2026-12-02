from pathlib import Path
from uuid import uuid4

from flask import Flask, jsonify, render_template, request, session
from groq import Groq

app = Flask(__name__)
app.secret_key = "replace-with-a-random-secret-key"

API_KEY_PATH = Path(
    r"C:\Users\user\Desktop\Shailendra-AI\work\key_vault\groq\api.key"
)
client = Groq(api_key=API_KEY_PATH.read_text(encoding="utf-8").strip())
MODEL_NAME = "openai/gpt-oss-20b"

conversations = {}


def get_conversation():
    conversation_id = session.get("conversation_id")
    if conversation_id is None:
        conversation_id = str(uuid4())
        session["conversation_id"] = conversation_id

    if conversation_id not in conversations:
        conversations[conversation_id] = [
            {
                "role": "system",
                "content": "You are a warm, helpful, and concise AI assistant.",
            }
        ]

    return conversation_id, conversations[conversation_id]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({"error": "Please enter a message."}), 400

    _, conversation = get_conversation()
    conversation.append({"role": "user", "content": message})

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=conversation,
            max_tokens=500,
            temperature=0.3,
        )
        reply = response.choices[0].message.content

        if not reply:
            conversation.pop()
            return jsonify({"error": "The assistant returned no response."}), 502

        conversation.append({"role": "assistant", "content": reply})
        return jsonify({"reply": reply})

    except Exception as error:
        conversation.pop()
        return jsonify({"error": f"Unable to reach the assistant: {error}"}), 502


@app.route("/reset", methods=["POST"])
def reset():
    conversation_id, _ = get_conversation()
    conversations[conversation_id] = [
        {
            "role": "system",
            "content": "You are a warm, helpful, and concise AI assistant.",
        }
    ]
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    app.run(debug=True)
