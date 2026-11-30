import os
import tempfile
import threading

try:
    import numpy as np
    import sounddevice as sd
    from scipy.io import wavfile
    from faster_whisper import WhisperModel
except Exception:
    np = None
    sd = None
    wavfile = None
    WhisperModel = None

SAMPLE_RATE = 16000
MODEL_SIZE = "base"
_MODEL = None
_MODEL_LOCK = threading.Lock()


def _get_model():
    global _MODEL
    if WhisperModel is None:
        raise RuntimeError("Voice recognition dependencies are missing. Install the requirements.")
    if _MODEL is None:
        with _MODEL_LOCK:
            if _MODEL is None:
                _MODEL = WhisperModel(
                    MODEL_SIZE,
                    device="cpu",
                    compute_type="int8"
                )
    return _MODEL


def listen():
    if sd is None or np is None or wavfile is None:
        print("[Voice] Speech recognition dependencies are not installed.")
        return ""

    audio_chunks = []
    stop_event = threading.Event()



    def wait_for_enter():
        try:
            input("Press Enter again to stop recording...")
        except EOFError:
            pass
        finally:
            stop_event.set()



    def callback(indata, frames, time_info, status):
        if status:
            print(f"[Audio input] {status}")
        audio_chunks.append(indata.copy())



    print("\nSpeak now...")
    stopper = threading.Thread(target=wait_for_enter, daemon=True)
    stopper.start()

    try:
        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="int16",
            callback=callback
        ):
            while not stop_event.wait(0.05):
                pass
    except Exception as error:
        print(f"[Voice] Recording error: {error}")
        stop_event.set()
        return ""

    if not audio_chunks:
        return ""

    audio = np.concatenate(audio_chunks, axis=0)
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            temp_path = tmp.name

        wavfile.write(temp_path, SAMPLE_RATE, audio)
        model = _get_model()
        segments, _ = model.transcribe(
            temp_path,
            language="en",
            beam_size=1,
            vad_filter=True
        )

        text_parts = []
        for segment in segments:
            part = segment.text.strip()
            if part:
                text_parts.append(part)
        return " ".join(text_parts).strip()

    except Exception as error:
        print(f"[Voice] Transcription error: {error}")
        return ""

    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
