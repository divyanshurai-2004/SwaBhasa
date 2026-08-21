import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

from flask import Flask, request, jsonify, send_from_directory, render_template
from flask_cors import CORS
import sounddevice as sd
from scipy.io.wavfile import write
from faster_whisper import WhisperModel
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from gtts import gTTS
import torch
import uuid

app = Flask(__name__)
CORS(app)

DEVICE = "cpu"
MODEL_NAME = "facebook/nllb-200-distilled-600M"

LANG_CODES = {
    "en": "eng_Latn", "hi": "hin_Deva", "bn": "ben_Beng", "ta": "tam_Taml",
    "te": "tel_Telu", "kn": "kan_Knda", "ml": "mal_Mlym", "mr": "mar_Deva",
    "gu": "guj_Gujr", "pa": "pan_Guru", "or": "ory_Orya", "as": "asm_Beng", "ur": "urd_Arab"
}

print("⏳ Loading models...")
whisper_model = WhisperModel("small", device="cpu", compute_type="int8")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME).to(DEVICE)
model.eval()
print("✅ Models loaded!")

def record_audio():
    fs = 16000
    duration = 4
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype="int16")
    sd.wait()
    write("input.wav", fs, audio)

def speech_to_text():
    segments, info = whisper_model.transcribe("input.wav", beam_size=5, vad_filter=True)
    text = " ".join(seg.text.strip() for seg in segments)
    lang = info.language if info.language in LANG_CODES else "en"
    return text, lang

def translate_text(text, src, tgt):
    if not text.strip():
        return text

    tokenizer.src_lang = LANG_CODES[src]
    encoded = tokenizer(text, return_tensors="pt").to(DEVICE)

    output = model.generate(
        **encoded,
        forced_bos_token_id=tokenizer.convert_tokens_to_ids(LANG_CODES[tgt]),
        max_length=256
    )

    return tokenizer.decode(output[0], skip_special_tokens=True)

def speak(text, lang):
    try:
        file = f"tts_{uuid.uuid4().hex}.mp3"
        safe_lang = lang if lang in ["en", "hi", "ta", "te"] else "en"
        gTTS(text=text, lang=safe_lang).save(file)
        return file
    except:
        return None

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/voice", methods=["POST"])
def voice():
    try:
        target = request.json.get("target", "hi")

        record_audio()
        text, src = speech_to_text()
        translated = translate_text(text, src, target)
        audio = speak(translated, target)

        return jsonify({
            "input": text,
            "detected_lang": src,
            "translated": translated,
            "audio": audio
        })

    except Exception as e:
        print("VOICE ERROR:", e)
        return jsonify({"error": str(e)})

@app.route("/text", methods=["POST"])
def text():
    try:
        data = request.json
        translated = translate_text(data["text"], data["src"], data["tgt"])
        audio = speak(translated, data["tgt"])

        return jsonify({
            "translated": translated,
            "audio": audio
        })

    except Exception as e:
        print("TEXT ERROR:", e)
        return jsonify({"error": str(e)})

@app.route("/audio/<filename>")
def audio(filename):
    return send_from_directory(".", filename)

if __name__ == "__main__":
    app.run(debug=True)