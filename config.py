# --- Whisper ---
WHISPER_MODEL = "base"       # tiny | base | small | medium (quanto maior, mais lento e preciso)
WHISPER_LANGUAGE = "en"      # idioma de ENTRADA (en = inglês)

# --- Áudio ---
SAMPLE_RATE = 16000          # Hz — Whisper exige 16kHz
CHANNELS = 1
BLOCK_SIZE = 512             # amostras por callback (~32ms a 16kHz)

# --- VAD (detecção de voz) ---
VAD_AGGRESSIVENESS = 2       # 0-3: quanto maior, mais agressivo em cortar silêncio
SILENCE_THRESHOLD = 0.8      # segundos de silêncio para fechar um chunk
MIN_CHUNK_DURATION = 1.0     # segundos mínimos para processar
MAX_CHUNK_DURATION = 8.0     # segundos máximos antes de forçar processamento

# --- Tradução ---
SOURCE_LANG = "en"
TARGET_LANG = "pt"

# --- UI ---
OVERLAY_FONT_SIZE = 14
OVERLAY_OPACITY = 0.85
MAX_HISTORY_LINES = 8        # quantas linhas manter no overlay



# Defina aqui o índice do BlackHole ou deixe None para usar o padrão do sistema
DEVICE_INDEX = "BlackHole 2ch"
