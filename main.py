"""
main.py — ponto de entrada do tradutor em tempo real.
"""

import queue
import threading
import sys
import numpy as np
import sounddevice as sd

import config
from vad_buffer import VADBuffer
from transcriber import Transcriber
from translator import Translator


audio_queue: queue.Queue = queue.Queue(maxsize=10)


def processing_worker(transcriber: Transcriber, translator: Translator):
    print("[Pipeline] Thread de processamento iniciada.")
    while True:
        audio_np = audio_queue.get()
        if audio_np is None:
            break

        text_queue.put({"type": "processing"})

        try:
            original = transcriber.transcribe(audio_np)
            if not original:
                text_queue.put({"type": "processing"})
                continue

            translated = translator.translate(original)
            print(f"\n{'─'*50}")
            print(f"  EN: {original}")
            print(f"  PT: {translated}")
            print(f"{'─'*50}")

        except Exception as e:
            print(f"[Erro] {e}")


def list_devices():
    print("\nDispositivos de entrada disponíveis:")
    print("-" * 50)
    for i, dev in enumerate(sd.query_devices()):
        if dev["max_input_channels"] > 0:
            print(f"  [{i:2d}] {dev['name']}")
    print("-" * 50)


def start_capture(vad_buf: VADBuffer):
    def audio_callback(indata, frames, time_info, status):
        if status:
            print(f"[sounddevice] {status}")
        vad_buf.feed(indata[:, 0].copy())

    device_kwargs = {}
    if config.DEVICE_INDEX is not None:
        device_kwargs["device"] = config.DEVICE_INDEX

    return sd.InputStream(
        samplerate=config.SAMPLE_RATE,
        channels=config.CHANNELS,
        dtype="float32",
        blocksize=config.BLOCK_SIZE,
        callback=audio_callback,
        **device_kwargs,
    )


def main():
    if "--list-devices" in sys.argv:
        list_devices()
        return

    print("=" * 55)
    print("  Tradutor de Áudio em Tempo Real")
    print("  EN → PT | Whisper + Google Translate")
    print("=" * 55)

    transcriber = Transcriber()
    translator = Translator()

    def on_chunk_ready(audio_np: np.ndarray):
        try:
            audio_queue.put_nowait(audio_np)
        except queue.Full:
            print("[Aviso] Fila cheia — descartando chunk.")

    vad_buf = VADBuffer(on_chunk_ready=on_chunk_ready)

    proc_thread = threading.Thread(
        target=processing_worker,
        args=(transcriber, translator),
        daemon=True,
    )
    proc_thread.start()

    stream = start_capture(vad_buf)

    print("\n[Sistema] Iniciando captura... Abra o browser e dê play.")
    print("[Sistema] Ctrl+C para parar.\n")

    with stream:
        try:
            while True:
                threading.Event().wait(1)
        except KeyboardInterrupt:
            pass

    audio_queue.put(None)
    proc_thread.join(timeout=3)
    print("\n[Sistema] Encerrado.")


if __name__ == "__main__":
    main()
