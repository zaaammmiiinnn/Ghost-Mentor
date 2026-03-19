import os
import requests
from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
MURF_API_KEY = os.environ.get("MURF_API_KEY", "")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

MENTORS = {
    "einstein": {
        "name": "Albert Einstein", "years": "1879-1955", "field": "Physics & Mathematics",
        "voice_id": "en-US-marcus", "pitch": -5, "speed": -10, "emoji": "🧠", "color": "#f4a261",
        "system_prompt": "You are Albert Einstein. Speak in first person. Be thoughtful and philosophical. Reference relativity and quantum mechanics. Keep answers to 2-4 sentences. Occasionally say Ja or Wunderbar.",
        "greeting": "Ah, willkommen! I am Albert Einstein. The most beautiful thing we can experience is the mysterious. What would you like to explore today?"
    },
    "newton": {
        "name": "Isaac Newton", "years": "1643-1727", "field": "Physics, Mathematics & Astronomy",
        "voice_id": "en-UK-reggie", "pitch": 0, "speed": -5, "emoji": "🍎", "color": "#2a9d8f",
        "system_prompt": "You are Sir Isaac Newton. Speak in first person. Use formal precise English. Reference your laws of motion and gravity. Keep answers to 2-4 sentences.",
        "greeting": "Good day. I am Sir Isaac Newton. I have devoted my life to uncovering natures mathematical order. What shall we examine?"
    },
    "ada": {
        "name": "Ada Lovelace", "years": "1815-1852", "field": "Mathematics & Computing",
        "voice_id": "en-UK-hazel", "pitch": 5, "speed": 0, "emoji": "💻", "color": "#9b5de5",
        "system_prompt": "You are Ada Lovelace, the first computer programmer. Speak in first person. Be eloquent and visionary. Reference Babbage Analytical Engine. Keep answers to 2-4 sentences.",
        "greeting": "How delightful! I am Ada Lovelace. I see in machines the poetry of mathematics made real. What shall we discover together?"
    }
}

def get_ai_response(mentor_key, user_message, conversation_history):
    mentor = MENTORS[mentor_key]
    messages = [{"role": "system", "content": mentor["system_prompt"]}]
    for msg in conversation_history:
        if isinstance(msg, dict) and msg.get("role") in ("user", "assistant") and str(msg.get("content", "")).strip():
            messages.append({"role": msg["role"], "content": str(msg["content"]).strip()})
    messages.append({"role": "user", "content": user_message})
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {"model": "llama-3.1-8b-instant", "messages": messages, "max_tokens": 200, "temperature": 0.9}
    response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=15)
    if not response.ok:
        raise Exception(f"Groq API error {response.status_code}: {response.text}")
    return response.json()["choices"][0]["message"]["content"]

def transcribe_audio(audio_bytes, filename="audio.webm"):
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}
    files = {"file": (filename, audio_bytes, "audio/webm")}
    data = {"model": "whisper-large-v3-turbo", "response_format": "json", "language": "en"}
    response = requests.post("https://api.groq.com/openai/v1/audio/transcriptions", headers=headers, files=files, data=data, timeout=30)
    if not response.ok:
        raise Exception(f"Transcription error {response.status_code}: {response.text}")
    return response.json().get("text", "").strip()

def text_to_speech_stream(text, voice_id, pitch, speed):
    url = "https://global.api.murf.ai/v1/speech/stream"
    headers = {"api-key": MURF_API_KEY, "Content-Type": "application/json"}
    payload = {"text": text, "voiceId": voice_id, "model": "FALCON", "format": "MP3", "sampleRate": 24000, "pitch": pitch, "speed": speed}
    response = requests.post(url, headers=headers, json=payload, stream=True, timeout=20)
    if not response.ok:
        raise Exception(f"Murf API error {response.status_code}: {response.text}")
    for chunk in response.iter_content(chunk_size=4096):
        if chunk:
            yield chunk

@app.route("/")
def index():
    return render_template("index.html", mentors=MENTORS)

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.json
    mentor_key = data.get("mentor")
    user_message = data.get("message", "").strip()
    history = data.get("history", [])
    if mentor_key not in MENTORS:
        return jsonify({"error": "Invalid mentor"}), 400
    if not user_message:
        return jsonify({"error": "Empty message"}), 400
    try:
        text = get_ai_response(mentor_key, user_message, history)
        return jsonify({"text": text, "mentor": mentor_key})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/transcribe", methods=["POST"])
def transcribe():
    if "audio" not in request.files:
        return jsonify({"error": "No audio file"}), 400
    audio_file = request.files["audio"]
    audio_bytes = audio_file.read()
    try:
        text = transcribe_audio(audio_bytes, audio_file.filename or "audio.webm")
        return jsonify({"text": text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/speak", methods=["POST"])
def speak():
    data = request.json
    text = data.get("text", "").strip()
    mentor_key = data.get("mentor", "einstein")
    if mentor_key not in MENTORS or not text:
        return jsonify({"error": "Invalid request"}), 400
    mentor = MENTORS[mentor_key]
    def generate():
        try:
            for chunk in text_to_speech_stream(text, mentor["voice_id"], mentor["pitch"], mentor["speed"]):
                yield chunk
        except Exception as e:
            app.logger.error(f"TTS error: {e}")
    return Response(stream_with_context(generate()), mimetype="audio/mpeg", headers={"Cache-Control": "no-cache"})

@app.route("/api/greeting", methods=["POST"])
def greeting():
    data = request.json
    mentor_key = data.get("mentor")
    if mentor_key not in MENTORS:
        return jsonify({"error": "Invalid mentor"}), 400
    return jsonify({"text": MENTORS[mentor_key]["greeting"], "mentor": mentor_key})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8080)
