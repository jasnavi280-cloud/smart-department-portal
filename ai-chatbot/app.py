from flask import Flask, request, jsonify
from rag_chatbot import get_answer
from chat_history import create_table, save_chat, get_history
from flask_cors import CORS
app = Flask(__name__)
CORS(app)

# Create chat history table
create_table()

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

        # Save conversation
        save_chat(user_message, answer)

        return jsonify({"reply": answer})

    except Exception as error:
        return jsonify({"error": str(error)}), 500


@app.route("/history", methods=["GET"])
def history():
    chats = get_history()

    return jsonify([
        {
            "id": chat[0],
            "user_message": chat[1],
            "bot_reply": chat[2],
            "created_at": chat[3]
        }
        for chat in chats
    ])


if __name__ == "__main__":
    app.run(port=5001, debug=True)