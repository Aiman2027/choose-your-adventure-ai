import io
import json
import os
import re
import urllib.parse

import requests
import streamlit as st
from google import genai
from google.genai import types
from dotenv import load_dotenv
from gtts import gTTS

load_dotenv()



st.set_page_config(page_title="AI Visual Novel Engine", page_icon="📖", layout="wide")
st.title("📖 The Multi-Modal Visual Novel Engine")
st.caption("A Choose-Your-Own-Adventure engine powered by Gemini + Pollinations + TTS")


@st.cache_resource(show_spinner=False)
def get_gemini_client(api_key: str):
    """Securely cache a configured genai Client instance."""
    return genai.Client(api_key=api_key)


with st.sidebar:
    st.header("Story Settings")

    genre = st.selectbox(
        "Story Genre",
        ["Fantasy", "Sci-Fi", "Horror", "Mystery/Noir", "Cyberpunk", "Post-Apocalyptic"],
    )
    art_style = st.selectbox(
        "Art Style",
        ["Studio Ghibli anime", "Dark graphic novel ink", "Watercolor storybook",
         "Retro pixel art", "Cinematic concept art", "Comic book cel-shaded"],
    )

    default_key = os.getenv("GEMINI_API_KEY", "")
    api_key = st.text_input("Gemini API Key", value=default_key, type="password")

    start_clicked = st.button("🎬 Begin New Story", use_container_width=True)



if "chat" not in st.session_state:
    st.session_state.chat = None
if "current" not in st.session_state:
    # Holds the currently-rendered scene: story_text, image_bytes, audio_bytes, options
    st.session_state.current = None
if "history" not in st.session_state:
    st.session_state.history = []  # log of past story_text entries



SYSTEM_PROMPT_TEMPLATE = """You are the narrative engine for an interactive visual novel.
Genre: {genre}
Art style for image prompts: {art_style}

Rules:
1. You must ALWAYS reply with ONLY a single valid JSON object. No markdown fences, no commentary,
   no text outside the JSON.
2. The JSON object must have exactly these keys:
   - "story_text": a vivid narrative paragraph (4-6 sentences) continuing the story.
   - "image_prompt": a heavily detailed, descriptive prompt (art style, lighting, mood, subject,
     composition) suitable for an AI image generator, written in the "{art_style}" style.
   - "options": a JSON array of 2 to 3 short, distinct strings describing what the protagonist
     could do next.
3. Keep continuity with everything that has happened so far in the conversation.
4. Never break character, never explain yourself, never add keys other than the three above.
"""


def extract_json(raw_text: str):
    """Strip code fences / stray text and parse the model's JSON response."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if brace_match:
            cleaned = brace_match.group(0)

    return json.loads(cleaned)  # let caller catch json.JSONDecodeError




def fetch_pollinations_image(prompt: str):
    """Download an image from Pollinations. Returns bytes, or None on failure."""
    try:
        encoded = urllib.parse.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded}?width=768&height=512&nologo=true"
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        return response.content
    except Exception:
        st.toast("🖼️ Image server is busy, skipping visual...", icon="⚠️")
        return None


def generate_narration_audio(text: str):
    """Convert text to speech with gTTS. Returns MP3 bytes, or None on failure."""
    try:
        tts = gTTS(text=text, lang="en")
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        return buf.read()
    except Exception:
        st.toast("🔇 Narration engine is busy, skipping audio...", icon="⚠️")
        return None


def advance_story(user_action: str):
    """Send the player's action to Gemini, parse the reply, and build the new scene."""
    try:
        response = st.session_state.chat.send_message(user_action)
        raw_text = response.text
    except Exception as e:
        st.toast("🤖 Story engine hiccup: couldn't reach Gemini.", icon="⚠️")
        st.error(f"Gemini API error: {e}")
        return

    try:
        data = extract_json(raw_text)
        story_text = data["story_text"]
        image_prompt = data["image_prompt"]
        options = data.get("options", [])
    except (json.JSONDecodeError, KeyError, TypeError):
        st.toast("📄 Couldn't parse the AI's JSON, showing raw text instead.", icon="⚠️")
        story_text = raw_text
        image_prompt = f"{genre} scene, {art_style}"
        options = ["Continue"]

    image_bytes = fetch_pollinations_image(image_prompt)
    audio_bytes = generate_narration_audio(story_text)

    st.session_state.current = {
        "story_text": story_text,
        "image_bytes": image_bytes,
        "audio_bytes": audio_bytes,
        "options": options,
    }
    st.session_state.history.append(story_text)




if start_clicked:
    if not api_key:
        st.error("Please enter your Gemini API key in the sidebar first (or set GEMINI_API_KEY in .env).")
    else:
        try:
            client = get_gemini_client(api_key)
            system_prompt = SYSTEM_PROMPT_TEMPLATE.format(genre=genre, art_style=art_style)

            # Stateful chat object — the SDK keeps conversation history for us
            st.session_state.chat = client.chats.create(
                model="gemini-2.5-flash",
                config=types.GenerateContentConfig(system_instruction=system_prompt),
            )
            st.session_state.history = []
            st.session_state.current = None

            with st.spinner("Writing the opening scene..."):
                advance_story("Begin the story with an opening scene.")
        except Exception as e:
            st.error(f"Could not start a new story: {e}")

if st.session_state.current:
    scene = st.session_state.current

    col1, col2 = st.columns([1, 1])

    with col1:
        if scene["image_bytes"]:
            st.image(scene["image_bytes"], use_container_width=True)
        else:
            st.info("🖼️ No image available for this scene.")

    with col2:
        st.markdown(f"### {genre} — {art_style}")
        st.write(scene["story_text"])

        if scene["audio_bytes"]:
            st.audio(scene["audio_bytes"], format="audio/mp3")
        else:
            st.caption("🔇 Narration unavailable for this scene.")

    st.divider()
    st.markdown("#### What do you do?")

    # Dynamic UI: build one button per AI-generated option
    option_cols = st.columns(len(scene["options"]) or 1)
    for idx, option_text in enumerate(scene["options"]):
        with option_cols[idx % len(option_cols)]:
            if st.button(option_text, key=f"option_{len(st.session_state.history)}_{idx}",
                         use_container_width=True):
                with st.spinner("The story continues..."):
                    advance_story(option_text)
                st.rerun()

    custom_action = st.text_input("...or type your own action")
    if st.button("Submit custom action") and custom_action.strip():
        with st.spinner("The story continues..."):
            advance_story(custom_action)
        st.rerun()

else:
    st.info("Choose your genre and art style in the sidebar, enter your API key, "
            "and click **Begin New Story** to start your adventure.")

with st.expander("📜 Story Log"):
    for i, entry in enumerate(st.session_state.history, start=1):
        st.markdown(f"**Scene {i}:** {entry}")