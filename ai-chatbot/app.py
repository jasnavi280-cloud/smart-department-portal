from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({
        "message": "AI Chatbot is Ready!",
        "status": "success"
    })

if __name__ == "__main__":
    app.run(port=5001, debug=True)