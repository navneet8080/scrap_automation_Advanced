import requests
import pandas as pd
from datetime import datetime
from pathlib import Path
import os
import json
from dotenv import load_dotenv

# Load from .env
load_dotenv()

# Try to get from .env first
API_KEY = os.getenv("GEMINI_API_KEY")

# If not found, fallback to config.json
if not API_KEY:
    try:
        with open("ai/config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
            API_KEY = config.get("gemini", {}).get("api_key")
    except Exception as e:
        raise RuntimeError("❌ Could not load API key from .env or config.json") from e

if not API_KEY:
    raise ValueError("❌ API Key is missing. Please set it in .env or ai/config.json.")



# ==== CONFIGURATION ====
# API_KEY = "AIzaSyCDLW5oGmEziI1J9HdHqkH_jGR0pgJAtMY"  #old api
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={API_KEY}"
COMBINED_DIR = Path("combined")
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)


# ==== FUNCTIONS ====
def load_latest_news_file():
    files = sorted(COMBINED_DIR.glob("*.xlsx"), key=lambda x: x.stat().st_mtime, reverse=True)
    if not files:
        raise FileNotFoundError("❌ No combined Excel file found.")
    return pd.read_excel(files[0])

def prepare_news_block(news_list):
    return "\n".join([f"{i+1}. {title}" for i, title in enumerate(news_list)])


def build_prompt(news_block: str) -> str:
    return f"""
📰 आपके पास विभिन्न समाचार स्रोतों से प्राप्त 300 समाचार शीर्षकों की एक सूची है। कृपया नीचे दिए गए निर्देशों का पालन करके 50 अत्यंत महत्वपूर्ण, अनोखे और ताज़ा समाचारों को वर्गीकृत रूप में चुनें।

🎯 निर्देश:

1. निम्नलिखित श्रेणियों में 50 ब्रेकिंग न्यूज़ हेडलाइन्स तैयार करें:
   - 🏛️ राष्ट्रीय
   - 🌍 अंतरराष्ट्रीय
   - 📍 उत्तर प्रदेश
   - 🗳️ राजनीति
   - 🏏 खेल
   - 💼 तकनीक / व्यापार / अन्य

2. हर हेडलाइन केवल 30 शब्दों तक** होनी चाहिए — सटीक और प्रभावशाली।

3. हेडलाइन्स पूरी तरह **हिंदी में** होनी चाहिए, अंग्रेज़ी शब्दों से परहेज़ करें।

4. केवल तथ्य रखें। किसी भी प्रकार का विवरण या विश्लेषण न हो।

5. उत्तर इस फॉर्मेट में दें:
6. please do not include numbering.  

राष्ट्रीय:
 <हेडलाइन>
 <हेडलाइन>
...

🎯 निम्नलिखित समाचार शीर्षकों को ध्यानपूर्वक पढ़ें और उपरोक्त निर्देशों के अनुसार उत्तर तैयार करें:

{news_block}
"""


def call_gemini_api(prompt_text):
    response = requests.post(
        GEMINI_URL, headers={"Content-Type": "application/json"}, json={"contents": [{"parts": [{"text": prompt_text}]}]}
    )
    if response.status_code != 200:
        raise Exception(f"Gemini API Error: {response.status_code} - {response.text}")
    candidates = response.json().get("candidates", [])
    return candidates[0]['content']['parts'][0]['text'] if candidates else "❌ कोई उत्तर नहीं मिला।"


# ==== MAIN ====
def main():
    print("📂 Loading latest news titles...")
    df = load_latest_news_file()
    headlines = df["news"].dropna().astype(str).tolist()[:300]
    news_block = prepare_news_block(headlines)

    print("✍️ Preparing structured prompt for Gemini...")
    prompt = build_prompt(news_block)

    print("🔗 Sending prompt to Gemini API...")
    result = call_gemini_api(prompt)

    timestamp = datetime.now().strftime("%d_%b_%Y_%H%M")
    out_file = OUTPUT_DIR / f"summary_{timestamp}.txt"
    out_file.write_text(result, encoding="utf-8")

    print(f"✅ Summary saved to {out_file}")


if __name__ == "__main__":
    main()


