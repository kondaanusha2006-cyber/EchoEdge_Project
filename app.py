from flask import Flask, render_template, request, jsonify
import os
import uuid
import subprocess
import numpy as np

app = Flask(__name__)
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

def save_upload(file_storage):
    # save incoming file to uploads and return path
    filename = f"{uuid.uuid4().hex}.wav"
    path = os.path.join(UPLOAD_DIR, filename)
    file_storage.save(path)
    return path

@app.route("/api/transcribe", methods=["POST"])
def api_transcribe():
    """
    Accepts 'file' WAV upload, runs your transcribe function (e.g., whisper),
    and returns the text.
    """
    if 'file' not in request.files:
        return jsonify({"ok": False, "error": "no file"}), 400
    wav = request.files['file']
    path = save_upload(wav)

    # Option A: call your whisper wrapper script that returns text (preferred)
    # Example: python transcribe_whisper.py path  -> prints text to stdout
    try:
        # adjust command to match your transcribe script entrypoint
        proc = subprocess.run(["python", "voice_to_text_script.py", path], capture_output=True, text=True, timeout=60)
        if proc.returncode != 0:
            return jsonify({"ok": False, "error": proc.stderr}), 500
        text = proc.stdout.strip()
        return jsonify({"ok": True, "text": text})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route("/api/voice-control", methods=["POST"])
def api_voice_control():
    """
    Accepts uploaded WAV, runs verification, if owner -> run command mapping.
    We'll call your verify function and command executor.
    """
    if 'file' not in request.files:
        return jsonify({"ok": False, "error": "no file"}), 400
    wav = request.files['file']
    path = save_upload(wav)

    # 1) Verify speaker using your existing verify function/script
    try:
        proc = subprocess.run(["python", "verify_owner_wrapper.py", path], capture_output=True, text=True, timeout=30)
        # verify script should print something like "SIM:0.82" or "ACCESS:GRANTED"
        out = proc.stdout.strip()
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

    # Example parsing: adapt to match your verify script output
    if "GRANTED" in out.upper() or "ACCESS" in out.upper() or "SIM" in out.upper():
        # 2) If verified, transcribe to get command
        try:
            tproc = subprocess.run(["python", "voice_to_text_script.py", path], capture_output=True, text=True, timeout=60)
            command_text = tproc.stdout.strip()
        except Exception as e:
            return jsonify({"ok": False, "error": "transcribe failed: "+str(e)}), 500

        # 3) map text to action (example)
        action = None
        txt = command_text.lower()
        if "calculator" in txt:
            # on server you cannot open user's local calculator — but you can return instruction,
            # or perform server-side actions. If you want to trigger the user's local PC, the web can't do that.
            action = "open_calculator"
        elif "notepad" in txt:
            action = "open_notepad"

        return jsonify({"ok": True, "verified": True, "sim_out": out, "command_text": command_text, "action": action})
    else:
        return jsonify({"ok": False, "verified": False, "sim_out": out})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
