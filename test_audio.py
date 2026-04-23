"""Mostra o nível de energia do BlackHole em tempo real. Ctrl+C para parar."""
import numpy as np
import sounddevice as sd
import sys

DEVICE = "BlackHole 2ch"
RATE = 16000

def callback(indata, frames, time, status):
    rms = float(np.sqrt(np.mean(indata ** 2)))
    bars = int(rms * 1000)
    indicator = "█" * min(bars, 40)
    status_str = "VOZ" if rms > 0.01 else "silêncio"
    print(f"\r  RMS: {rms:.5f}  [{indicator:<40}]  {status_str}    ", end="", flush=True)

print(f"Monitorando '{DEVICE}'... (Ctrl+C para parar)\n")
try:
    with sd.InputStream(device=DEVICE, samplerate=RATE, channels=1, callback=callback):
        input()
except KeyboardInterrupt:
    print("\nEncerrado.")
except Exception as e:
    print(f"\nErro: {e}")
    print("Verifique se DEVICE_INDEX está correto em config.py")
