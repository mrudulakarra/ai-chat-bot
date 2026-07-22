from flask import Flask, request, jsonify, render_template
import os
import traceback
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Get API key from .env file
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Create a .env file and add your API key."
    )

# Configure Gemini
genai.configure(api_key=API_KEY)

# Initialize Gemini model
model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    system_instruction="""
    You are a helpful, friendly, and knowledgeable AI assistant.
    Answer questions clearly, accurately, and concisely.
    """
)

# Store chat sessions
chat_sessions = {}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "No JSON data received"
            }), 400

        user_message = data.get("message", "").strip()
        session_id = data.get("session_id", "default")

        if not user_message:
            return jsonify({
                "error": "Message cannot be empty"
            }), 400

        print(f"\nUser Message: {user_message}")
        print(f"Session ID: {session_id}")

        # Create chat session if not exists
        if session_id not in chat_sessions:
            chat_sessions[session_id] = model.start_chat(history=[])

        chat_session = chat_sessions[session_id]

        # Send message to Gemini
        response = chat_session.send_message(user_message)

        # Extract text safely
        assistant_message = getattr(
            response,
            "text",
            "Sorry, no response was generated."
        )

        return jsonify({
            "response": assistant_message,
            "session_id": session_id
        })

    except Exception as e:

        traceback.print_exc()

        error_message = str(e)

        print("\n===== GEMINI ERROR =====")
        print(error_message)
        print("========================\n")

        if "API_KEY" in error_message.upper():
            return jsonify({
                "error": "Invalid Gemini API Key"
            }), 401

        elif "429" in error_message:
            return jsonify({
                "error": "Rate limit exceeded or quota exhausted. Try again later."
            }), 429

        elif "quota" in error_message.lower():
            return jsonify({
                "error": "Gemini quota exhausted."
            }), 429

        else:
            return jsonify({
                "error": error_message
            }), 500


@app.route("/clear", methods=["POST"])
def clear_history():

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "No JSON data received"
            }), 400

        session_id = data.get("session_id", "default")

        if session_id in chat_sessions:
            del chat_sessions[session_id]

        return jsonify({
            "status": "success",
            "message": "Chat history cleared"
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


@app.route("/health")
def health():
    return jsonify({
        "service": "AI Chatbot Backend",
        "status": "healthy"
    })


if __name__ == "__main__":

    print("=" * 50)
    print("🤖 Gemini AI Chatbot Started")
    print("🌐 URL: http://127.0.0.1:5000")
    print("=" * 50)

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )