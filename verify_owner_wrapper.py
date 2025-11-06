# verify_owner_wrapper.py
import sys
from resemblyzer import VoiceEncoder, preprocess_wav
import numpy as np
from scipy.spatial.distance import cosine

EMBED = "owner_embedding.npy"
THRESH = 0.65

def get_emb(wav_path):
    enc = VoiceEncoder()
    wav = preprocess_wav(wav_path)
    return enc.embed_utterance(wav)

def main(wav_path):
    owner = np.load(EMBED)
    emb = get_emb(wav_path)
    sim = 1 - cosine(emb, owner)
    if sim >= THRESH:
        print(f"ACCESS:GRANTED SIM:{sim:.3f}")
    else:
        print(f"ACCESS:DENIED SIM:{sim:.3f}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("ERROR: need wav path")
        sys.exit(1)
    main(sys.argv[1])
