import numpy as np
import whisper
import config


class Transcriber:
    def __init__(self):
        print(f"[Whisper] Carregando modelo '{config.WHISPER_MODEL}'...")
        self.model = whisper.load_model(config.WHISPER_MODEL)
        print("[Whisper] Modelo carregado.")

    def transcribe(self, audio_np: np.ndarray) -> str:
        result = self.model.transcribe(
            audio_np,
            language=config.WHISPER_LANGUAGE,
            fp16=False,
        )
        return result["text"].strip()
