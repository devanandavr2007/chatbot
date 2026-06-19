# 🤖 Interactive Voice & Text Chatbot

An interactive AI chatbot built with **Streamlit** that accepts both **text and voice input**, processes requests using a large language model (OpenAI or Anthropic Claude), and responds through **both text and speech**.

## ✨ Features

### Core
- 💬 **Text input** via chat box
- 🎙️ **Voice input** — record from your microphone, automatically transcribed to text
- 📝 **Text responses** shown in a chat interface
- 🔊 **Spoken responses** — every bot reply is read aloud
- 🧠 **LLM-powered** — works with Google Gemini (recommended, free, no card needed), OpenAI, or Anthropic Claude

### Additional Features
1. **Conversation memory** — the bot remembers the full conversation within a session for contextual replies
2. **Persona selector** — switch between General Assistant, Tutor, and Creative Companion modes
3. **Voice/accent selector** — choose between multiple English accents for the spoken replies
4. **Chat history export** — download the full conversation as a `.txt` file
5. **Dark/Light theme toggle**

## 🛠️ Tech Stack
- **Frontend/App framework:** Streamlit
- **LLM:** Google Gemini (recommended — free tier, no card needed), OpenAI, or Anthropic Claude — selectable in-app
- **Speech-to-Text:** Google Gemini (audio understanding)
- **Text-to-Speech:** gTTS (Google Text-to-Speech)

## 📁 Project Structure
```
voicebot/
├── app.py              # Main Streamlit application
├── llm_client.py        # LLM provider abstraction (OpenAI / Anthropic) + transcription
├── tts.py                # Text-to-speech helper (gTTS)
├── requirements.txt      # Python dependencies
├── .env.example          # Template for API key configuration
├── .gitignore
└── README.md
```

## 🚀 Setup & Installation

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd voicebot
```

### 2. Create a virtual environment (recommended)
```bash
python3 -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add your API key(s)
Copy the example env file:
```bash
cp .env.example .env
```
Open `.env` and paste in your key:
- **Recommended:** Get a **free Gemini key** (no credit card required): https://aistudio.google.com/apikey
- Optional alternatives (require billing): OpenAI — https://platform.openai.com/api-keys, Anthropic — https://console.anthropic.com/settings/keys

> Gemini is the easiest option since it's genuinely free with no payment method needed, and it powers both chat and voice transcription. You can also just paste keys directly into the app's sidebar instead of using `.env`.

### 5. Run the app
```bash
streamlit run app.py
```
The app will open in your browser at `http://localhost:8501`.

## 🎮 How to Use
1. Open the sidebar and enter your API key(s), pick your provider, model, persona, and voice.
2. Type a message in the chat box **or** click the microphone recorder to speak.
3. The bot replies in the chat window and (if enabled) speaks the reply aloud.
4. Use the sidebar to switch persona, change the bot's voice/accent, toggle dark mode, or download your chat history.

## 📌 Notes
- Gemini's free tier requires no credit card — just sign in with a Google account at aistudio.google.com.
- Voice transcription uses Gemini regardless of which provider powers chat.
- `gTTS` requires an internet connection to generate speech audio.
- No data is stored permanently — conversation history exists only for the current browser session.

## 📄 License
This project was built for academic/educational purposes.
