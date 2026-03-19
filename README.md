# 👻 Ghost Mentor
### Talk to History's Greatest Minds — Powered by Murf Falcon TTS

> **MURF AI Hackathon Project**
> Real-time voice conversations with Einstein, Newton, and Ada Lovelace using Murf Falcon TTS + Claude AI.

---

## 🚀 Quick Setup (5 minutes)

### 1. Get Your API Keys

**Murf AI API Key:**
1. Go to → https://murf.ai/api/docs/introduction/quickstart
2. Click **"Create your API Key"**
3. Copy the key

**Anthropic Claude API Key:**
1. Go to → https://console.anthropic.com/
2. Create account → API Keys → Create Key
3. Copy the key

---

### 2. Install & Run

```bash
# Clone / enter project folder
cd ghost_mentor

# Install dependencies
pip install -r requirements.txt

# Set your API keys
cp .env.example .env
# Edit .env and paste your keys

# Run the app
python app.py
```

Then open → **http://localhost:5000**

---

## 🎯 How It Works

```
User speaks / types
       ↓
Flask backend receives message
       ↓
Claude AI generates response (in Einstein/Newton/Ada persona)
       ↓
Murf Falcon TTS converts text → real-time audio stream (~130ms latency)
       ↓
Browser plays the voice response
```

## 🧠 Mentors Available

| Mentor | Specialty | Voice Style |
|--------|-----------|-------------|
| 🧠 Albert Einstein | Physics, Relativity | Deep, thoughtful, German flair |
| 🍎 Isaac Newton | Classical Mechanics | Formal British, 17th century |
| 💻 Ada Lovelace | Mathematics, Computing | Eloquent British, visionary |

## ✨ Features

- **Real-time voice** — Murf Falcon TTS with <130ms latency
- **AI personas** — Each mentor has a distinct personality and speaking style
- **Streaming audio** — Audio streams directly from Murf to browser
- **Voice input** — Microphone button for hands-free questions
- **Conversation history** — Context-aware multi-turn conversations
- **Beautiful UI** — Dark cosmic theme with animated audio visualizer

## 🏗️ Tech Stack

- **Backend:** Python + Flask
- **AI Brain:** Anthropic Claude (claude-sonnet-4-20250514)
- **Voice:** Murf Falcon TTS (Streaming API)
- **Frontend:** Vanilla HTML/CSS/JS

## 📁 Project Structure

```
ghost_mentor/
├── app.py              # Flask backend + API routes
├── requirements.txt    # Python dependencies
├── .env.example        # API key template
└── templates/
    └── index.html      # Full frontend (HTML + CSS + JS)
```

---

*Built for MURF AI Hackathon 🏆*
# Ghost-Mentor
