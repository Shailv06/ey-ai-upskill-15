from __future__ import annotations

from flask import Flask, jsonify, render_template, request, session

from cyber_assistant import CyberAssistant


app = Flask(__name__)
app.secret_key = "cyber-assistant-local-session"
assistant = CyberAssistant()


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message:
        return jsonify({"error": "Please enter a message."}), 400
    if len(message) > 2000:
        return jsonify({"error": "Message must be 2000 characters or fewer."}), 400

    history = session.setdefault("history", [])
    history.append({"role": "user", "content": message})

    result = assistant.process(message)
    history.append({"role": "assistant", "content": result["final"]})
    session["history"] = history[-20:]

    return jsonify(
        {
            "answer": result["final"],
            "use_rag": result["use_rag"],
            "use_cve": result["use_cve"],
            "mcp_status": result["mcp_status"],
            "agent_status": result["agent_status"],
            "mcp_tools": result.get("mcp_tools", []),
        }
    )


@app.post("/api/reset")
def reset():
    session["history"] = []
    return jsonify({"status": "reset"})


@app.get("/api/history")
def history():
    return jsonify({"history": session.get("history", [])})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
