"""
VAD Buffer — acumula áudio e corta nos momentos de silêncio natural.
Usa detecção de energia (RMS) — sem dependências nativas, funciona em qualquer macOS.
"""

import collections
import time
import numpy as np
import config

FRAME_SAMPLES = int(config.SAMPLE_RATE * 0.03)  # frames de 30ms


class VADBuffer:
    def __init__(self, on_chunk_ready):
        self.on_chunk_ready = on_chunk_ready

        # Threshold de energia: ajuste em config.VAD_ENERGY_THRESHOLD se necessário
        self.threshold = getattr(config, "VAD_ENERGY_THRESHOLD", 0.01)

        # Buffer deslizante para suavizar decisão (evita cortes por ruído curto)
        self.ring = collections.deque(maxlen=10)
        self.voiced_frames = []
        self.raw_buffer = np.array([], dtype=np.float32)
        self.last_voice_time = time.time()
        self.in_speech = False

    def feed(self, audio_float32: np.ndarray):
        """Recebe array float32 mono normalizado [-1, 1]."""
        self.raw_buffer = np.concatenate([self.raw_buffer, audio_float32])

        while len(self.raw_buffer) >= FRAME_SAMPLES:
            frame = self.raw_buffer[:FRAME_SAMPLES]
            self.raw_buffer = self.raw_buffer[FRAME_SAMPLES:]
            self._process_frame(frame)

    def _process_frame(self, frame: np.ndarray):
        rms = float(np.sqrt(np.mean(frame ** 2)))
        is_speech = rms > self.threshold

        self.ring.append(1 if is_speech else 0)
        triggered = sum(self.ring) > len(self.ring) * 0.4

        if triggered:
            self.voiced_frames.append(frame.copy())
            self.last_voice_time = time.time()
            self.in_speech = True
        elif self.in_speech:
            silence_duration = time.time() - self.last_voice_time
            chunk_duration = len(self.voiced_frames) * FRAME_SAMPLES / config.SAMPLE_RATE

            if (silence_duration >= config.SILENCE_THRESHOLD and chunk_duration >= config.MIN_CHUNK_DURATION) \
                    or chunk_duration >= config.MAX_CHUNK_DURATION:
                self._emit_chunk()

    def _emit_chunk(self):
        if not self.voiced_frames:
            return
        audio_np = np.concatenate(self.voiced_frames)
        self.voiced_frames = []
        self.in_speech = False
        self.on_chunk_ready(audio_np)
