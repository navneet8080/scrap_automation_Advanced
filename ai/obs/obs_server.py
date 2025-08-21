from flask import Flask, send_file, jsonify
import json

app = Flask(__name__)

@app.route("/manifest")
def get_manifest():
    with open("output/sync_manifest.json", "r", encoding="utf-8") as f:
        return jsonify(json.load(f))

@app.route("/audio/<filename>")
def get_audio(filename):
    return send_file(f"output/audio_segments/{filename}", mimetype="audio/mpeg")

@app.route("/")
def index():
    return send_file("obs/obs_text_overlay.html")

if __name__ == "__main__":
    app.run(port=5050)
