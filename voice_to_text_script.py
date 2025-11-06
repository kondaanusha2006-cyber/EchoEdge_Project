# voice_to_text_script.py
import sys
import whisper
def transcribe(path):
    model = whisper.load_model("small")
    res = model.transcribe(path)
    print(res.get("text","").strip())

if __name__ == "__main__":
    transcribe(sys.argv[1])
