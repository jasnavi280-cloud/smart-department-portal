from flask import Flask, request, jsonify
from rag_chatbot import get_answer

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({
        "message": "AI Chatbot is Ready!",
        "status": "success"
    })
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Message is required"}), 400

    try:
        answer = get_answer(user_message)
        return jsonify({"reply": answer})

    except Exception as error:
        return jsonify({"error": str(error)}), 500

if __name__ == "__main__":
    app.run(port=5001, debug=True)