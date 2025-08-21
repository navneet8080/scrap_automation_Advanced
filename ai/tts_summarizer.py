# from google.cloud import texttospeech_v1 as tts
# import os, time
# from dotenv import load_dotenv
# from uuid import uuid4
# from datetime import datetime
# from pathlib import Path
# import json

# # === LOAD SECRETS ===
# load_dotenv()

# # === CONFIGURATION ===
# SUMMARY_PATH = Path("output/summary_07_Jul_2025_1558.txt")
# ASSETS_DIR = Path("obs_screen/assets")
# DATA_DIR = Path("obs_screen/data")
# MANIFESTS_DIR = Path("obs_screen/manifests")

# timestamp = datetime.now().strftime("%d_%b_%Y_%H%M")
# manifest_name = f"manifest_{timestamp}.json"
# AUDIO_SUBFOLDER = f"audio_{timestamp}"

# ASSETS_DIR.mkdir(parents=True, exist_ok=True)
# DATA_DIR.mkdir(parents=True, exist_ok=True)
# MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)


# # === GOOGLE TTS ===
# def synthesize_speech(text: str, index: int):
#     client = tts.TextToSpeechClient()
#     synthesis_input = tts.SynthesisInput(text=text)
#     voice = tts.VoiceSelectionParams(
#         language_code="hi-IN",
#         name="hi-IN-Standard-D",
#         ssml_gender=tts.SsmlVoiceGender.NEUTRAL
#     )
#     audio_config = tts.AudioConfig(
#         audio_encoding=tts.AudioEncoding.MP3,
#         speaking_rate=0.95,
#         pitch=-2.0
#     )

#     # ✅ CORRECT POSITION: define `response` here
#     response = client.synthesize_speech(
#         input=synthesis_input, voice=voice, audio_config=audio_config
#     )

#     # ✅ Save to timestamped audio folder
#     full_audio_dir = ASSETS_DIR / AUDIO_SUBFOLDER
#     full_audio_dir.mkdir(parents=True, exist_ok=True)

#     audio_path = full_audio_dir / f"audio_{index}.mp3"
#     with open(audio_path, "wb") as out:
#         out.write(response.audio_content)

#     return f"assets/{AUDIO_SUBFOLDER}/audio_{index}.mp3"




# # === PROCESS SUMMARY ===
# def split_summary_and_generate_audio():
#     text = SUMMARY_PATH.read_text(encoding="utf-8")
#     categories = text.split("\n\n")
#     manifest = []

#     index = 1
#     for cat in categories:
#         lines = [line.strip() for line in cat.strip().split("\n") if line.strip()]
#         for line in lines[1:]:
#             audio_path = synthesize_speech(line, index)
#             manifest.append({
#                 "id": index,
#                 "text": line,
#                 "audio": audio_path
#             })
#             print(f"✅ Generated audio for: {line}")
#             index += 1
#             time.sleep(0.5)

#     save_manifest(manifest)


# # === SAVE MANIFEST ===
# def save_manifest(manifest):
#     # Save full manifest with ID + audio + text
#     manifest_path = MANIFESTS_DIR / manifest_name
#     with open(manifest_path, "w", encoding="utf-8") as f:
#         json.dump(manifest, f, ensure_ascii=False, indent=2)

#     # Save headlines only for OBS use (just id/text/audio)
#     with open(DATA_DIR / "headlines.json", "w", encoding="utf-8") as f:
#         json.dump(manifest, f, ensure_ascii=False, indent=2)

#     print(f"✅ Manifest saved to {manifest_path}")
#     print(f"✅ OBS headlines saved to obs_screen/data/headlines.json")


# # === MAIN ===
# if __name__ == "__main__":
#     split_summary_and_generate_audio()

# --- START OF MODIFIED FILE tts_summarizer.py ---
# --- START OF CORRECTED FILE tts_summarizer.py ---

from google.cloud import texttospeech_v1 as tts
import os, time
from dotenv import load_dotenv
from uuid import uuid4
from datetime import datetime
from pathlib import Path
import json
import html

# === LOAD SECRETS ===
load_dotenv()

# === CONFIGURATION ===
# --- NO CHANGES HERE ---
SUMMARY_PATH = Path("output/summary_21_Aug_2025_1433.txt")
ASSETS_DIR = Path("obs_screen/assets")
DATA_DIR = Path("obs_screen/data")
MANIFESTS_DIR = Path("obs_screen/manifests")

timestamp = datetime.now().strftime("%d_%b_%Y_%H%M")
manifest_name = f"manifest_{timestamp}.json"
AUDIO_SUBFOLDER = f"audio_{timestamp}"

ASSETS_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)
MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)


# === GOOGLE TTS (FIXED AUDIO QUALITY) ===
def synthesize_speech(text: str, index: int):
    """
    Generates high-quality, realistic speech using Wavenet voices and SSML.
    Escapes special XML characters and skips empty/invalid lines.
    """
    client = tts.TextToSpeechClient()

    # Skip empty or whitespace-only lines
    if not text or not text.strip():
        print(f"[WARN] Skipping empty text at index {index}")
        return None

    # Escape special XML characters for SSML safety
    safe_text = html.escape(text)
    ssml_text = f'<speak>{safe_text}<break time="700ms"/></speak>'
    synthesis_input = tts.SynthesisInput(ssml=ssml_text)

    # Use a high-quality Wavenet voice
    voice = tts.VoiceSelectionParams(
        language_code="hi-IN",
        name="hi-IN-Wavenet-A" # High-quality female voice
    )

    # --- FIX IS HERE ---
    # The 'effects_profile_id' was causing the error as it's not compatible
    # with this specific voice. Removing it resolves the 'Invalid Argument' error.
    audio_config = tts.AudioConfig(
        audio_encoding=tts.AudioEncoding.MP3,
        speaking_rate=0.9, # Slower for news-like clarity
        pitch=0.0          # Wavenet voices have natural pitch
    )

    try:
        response = client.synthesize_speech(
            input=synthesis_input, voice=voice, audio_config=audio_config
        )
    except Exception as e:
        print(f"[ERROR] synthesize_speech failed at index {index}")
        print(f"Text: {repr(text)}")
        print(f"SSML: {ssml_text}")
        print(f"Exception: {e}")
        return None

    # Save the audio file
    full_audio_dir = ASSETS_DIR / AUDIO_SUBFOLDER
    full_audio_dir.mkdir(parents=True, exist_ok=True)
    audio_path = full_audio_dir / f"audio_{index}.mp3"
    with open(audio_path, "wb") as out:
        out.write(response.audio_content)

    return f"assets/{AUDIO_SUBFOLDER}/audio_{index}.mp3"


# === PROCESS SUMMARY ===
# --- NO CHANGES HERE ---
def split_summary_and_generate_audio():
    text = SUMMARY_PATH.read_text(encoding="utf-8")
    categories = text.split("\n\n")
    manifest = []

    index = 1
    for cat in categories:
        lines = [line.strip() for line in cat.strip().split("\n") if line.strip()]
        # Process only the headlines, skipping the category title
        for line in lines[1:]:
            audio_path = synthesize_speech(line, index)
            if audio_path: # Only append if audio was successfully generated
                manifest.append({
                    "id": index,
                    "text": line,
                    "audio": audio_path
                })
                print(f"✅ Generated audio for: {line}")
            else:
                print(f"🔴 FAILED to generate audio for: {repr(line)}")
            index += 1
            time.sleep(0.5) # Be kind to the API

    save_manifest(manifest)


# === SAVE MANIFEST ===
# --- NO CHANGES HERE ---
def save_manifest(manifest):
    manifest_path = MANIFESTS_DIR / manifest_name
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    with open(DATA_DIR / "headlines.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"✅ Manifest saved to {manifest_path}")
    print(f"✅ OBS headlines saved to obs_screen/data/headlines.json")


# === MAIN ===
# --- NO CHANGES HERE ---
if __name__ == "__main__":
    split_summary_and_generate_audio()