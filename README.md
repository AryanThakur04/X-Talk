# X-TALK | AI & NLP Chatbot

An AI-driven **multilingual chatbot** for **student learning** and **mental wellness**, built with **Flask** and **Google Gemini** APIs.

## Features

- **Multilingual**: Responds in the language you choose (English, Hindi, Spanish, French, German, Chinese, Arabic, Bengali, Tamil, Telugu).
- **Student learning**: Study tips, concept explanations, time management, and motivation.
- **Mental wellness**: Supportive listening, stress and anxiety coping tips, with clear disclaimers to seek professional help when needed.
- **Full-stack**: Flask backend, simple chat UI, and seamless API integration.

## Setup

1. **Clone or open the project**
   ```bash
   cd X-Talk
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   venv\Scripts\activate   # Windows
   # source venv/bin/activate  # macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API key**
   - Copy `.env.example` to `.env`.
   - Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey).
   - Set in `.env`:
     ```
     GEMINI_API_KEY=your_actual_key_here
     ```

5. **Run the app**
   ```bash
   python app.py
   ```
   Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

## Project structure

```
X-Talk/
├── app.py              # Flask app and Gemini integration
├── requirements.txt
├── .env.example
├── templates/
│   └── index.html      # Chat page
└── static/
    ├── css/style.css
    └── js/chat.js
```

## API

- **`GET /`** — Serves the chat UI.
- **`POST /api/chat`** — Sends messages to the bot.
  - Body: `{ "messages": [ { "role": "user"|"assistant", "content": "..." } ], "language": "en" }`
  - Response: `{ "reply": "..." }` or `{ "error": "..." }`

## Disclaimer

X-TALK is for learning and general support only. It does not replace professional mental health or medical advice. In crisis situations, users should contact a trusted adult or a crisis helpline.

## License

Use and modify as needed for your portfolio or learning.
