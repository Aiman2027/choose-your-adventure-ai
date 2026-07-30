# 📖 Gemini Visual Novel Engine

A "Choose Your Own Adventure" AI visual novel built with **Streamlit**, **Google Gemini**, **Pollinations AI**, and **gTTS**. The story, artwork, and narration are all generated live by AI — including the choices you get to pick from.

> Capstone Mini-Project — MirAI School of Technology, AI Builder Track (Virtual Summer Internship 2026)

## ✨ Features

- **Stateful storytelling** — Gemini remembers the full conversation via `client.chats.create()`, so the plot stays consistent scene to scene.
- **Structured JSON output** — Gemini is prompted to return `story_text`, `image_prompt`, and `options` as strict JSON, parsed with Python's `json` library.
- **Dynamic UI** — the choice buttons aren't hardcoded. They're generated on the fly from whatever `options` the AI returns for that scene.
- **AI-generated artwork** — each scene's `image_prompt` is sent to the [Pollinations](https://pollinations.ai) image API to render matching art in your chosen style.
- **Text-to-speech narration** — every scene's text is converted to spoken narration with `gTTS` and played back with `st.audio()`.
- **Graceful failure handling** — if the image or narration API is slow/unavailable, the app shows a toast warning and continues the story instead of crashing.

## 🛠️ Tech Stack

| Layer | Tool |
|---|---|
| UI / App framework | [Streamlit](https://streamlit.io) |
| Language model | [Google Gemini](https://ai.google.dev) (`google-genai` SDK) |
| Image generation | [Pollinations AI](https://pollinations.ai) |
| Text-to-speech | [gTTS](https://pypi.org/project/gTTS/) |

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/<your-username>/choose-your-adventure-ai.git
cd choose-your-adventure-ai
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Add your Gemini API key
Get a free key from [Google AI Studio](https://aistudio.google.com/apikey), then create a `.env` file in the project root:
```
GEMINI_API_KEY=your_key_here
```
(You can also just paste it directly into the sidebar in the app.)

### 4. Run the app
```bash
streamlit run app.py
```

## 🎮 How to Use

1. Pick a **Story Genre** and **Art Style** from the sidebar.
2. Enter your Gemini API key.
3. Click **Begin New Story** to generate the opening scene.
4. Read the story, look at the AI-generated artwork, and listen to the narration.
5. Click one of the dynamically generated choice buttons (or type your own action) to continue the adventure.

## 📁 Project Structure
```
.
├── app.py              # Main Streamlit application
├── requirements.txt     # Python dependencies
├── .env                 # Your API key (not committed — see .gitignore)
└── README.md
```

## ⚠️ Notes

- `.env` is excluded via `.gitignore` — never commit your API key.
- The Pollinations API and gTTS are both free/keyless, but can occasionally be slow or rate-limited; the app is built to degrade gracefully (skips the visual/audio and continues the story) if that happens.

## 📄 License

Built for educational purposes as part of the MirAI School of Technology AI Builder Track.
