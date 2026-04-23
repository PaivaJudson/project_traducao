#!/bin/bash
# setup_mac.sh — configura tudo no Mac do zero

set -e

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║   Setup do Tradutor em Tempo Real (Mac)  ║"
echo "╚══════════════════════════════════════════╝"
echo ""

# 1. BlackHole (redireciona áudio do browser para o script)
echo "→ [1/4] Verificando BlackHole..."
if brew list blackhole-2ch &>/dev/null; then
    echo "   BlackHole já instalado."
else
    echo "   Instalando BlackHole via Homebrew..."
    brew install blackhole-2ch
    echo ""
    echo "   ✅ BlackHole instalado."
    echo "   ⚠️  PRÓXIMO PASSO MANUAL:"
    echo "      1. Abra 'Configuração de Áudio MIDI' (Spotlight → 'Audio MIDI Setup')"
    echo "      2. Clique em '+' → 'Create Multi-Output Device'"
    echo "      3. Marque: Built-in Output + BlackHole 2ch"
    echo "      4. Nas preferências de som do Mac, selecione esse Multi-Output"
    echo "      5. Nos System Settings → Sound → Output: selecione 'Multi-Output Device'"
    echo "      6. Volte aqui e pressione Enter para continuar..."
    read -p ""
fi

# 2. Python virtual environment
echo ""
echo "→ [2/4] Criando ambiente virtual Python..."
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi
source .venv/bin/activate

# 3. Dependências Python
echo ""
echo "→ [3/4] Instalando dependências Python..."
pip install --upgrade pip -q
pip install -r requirements.txt

# 4. Verificação
echo ""
echo "→ [4/4] Verificando instalação..."
python3 -c "
import faster_whisper, sounddevice, webrtcvad, deep_translator
print('   faster-whisper ✅')
print('   sounddevice    ✅')
print('   webrtcvad      ✅')
print('   deep-translator ✅')
"

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║   Setup concluído!                       ║"
echo "║                                          ║"
echo "║   Para listar dispositivos:              ║"
echo "║   python main.py --list-devices          ║"
echo "║                                          ║"
echo "║   Para iniciar:                          ║"
echo "║   python main.py                         ║"
echo "╚══════════════════════════════════════════╝"
echo ""
echo "Dica: procure 'BlackHole 2ch' na lista de dispositivos"
echo "      e coloque o índice em config.py → DEVICE_INDEX"
echo ""
