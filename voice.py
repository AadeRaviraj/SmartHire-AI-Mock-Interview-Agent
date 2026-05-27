# =========================================================
# voice.py
# Handles speech-to-text (Whisper) and text-to-speech (pyttsx3).
# Fixed: No ffmpeg needed – uses soundfile to read WAV directly.
# =========================================================

import whisper
import pyttsx3
import tempfile
import soundfile as sf
import numpy as np

# Load Whisper model once (small model = fast + offline)
model = whisper.load_model("base")

# =========================================================
# Function Name : transcribe_audio
# Author        : Raviraj Shankar Aade
# Date          : 22/05/2026
# Description   : Convert microphone audio bytes to text using local Whisper.
#                 Reads WAV file with soundfile, passes numpy array to Whisper.
# Input         : audio_bytes (bytes from st.audio_input)
# Output        : transcribed text (str)
# =========================================================
def transcribe_audio(audio_bytes):

    # Save bytes to a temporary WAV file
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    # Read the WAV file using soundfile (no ffmpeg needed)
    audio_data, sample_rate = sf.read(tmp_path)
    
    # Whisper expects float32 and sample rate 16000
    # If sample_rate is not 16000, we should resample – but st.audio_input gives 16kHz WAV, so safe.
    if sample_rate != 16000:
        # Simple resample (optional, usually not needed)
        import scipy.signal
        audio_data = scipy.signal.resample(audio_data, int(len(audio_data) * 16000 / sample_rate))
    
    # Ensure float32
    audio_data = audio_data.astype(np.float32)
    
    # Transcribe with Whisper using numpy array (bypasses ffmpeg)
    result = model.transcribe(audio_data)
    return result["text"].strip()

# =========================================================
# Function Name : speak_text
# Author        : Raviraj Shankar Aade
# Date          : 22/05/2026
# Description   : Convert text to speech and save as a WAV file.
# Input         : text (str), output_wav_path (str)
# Output        : None (creates a .wav file at output_wav_path)
# =========================================================
def speak_text(text, output_wav_path):

    engine = pyttsx3.init()
    engine.setProperty('rate', 150)   # words per minute
    engine.save_to_file(text, output_wav_path)
    engine.runAndWait()