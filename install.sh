#!/bin/bash

# --------------------------
# 🌈 Wanisah Interactive Installer
# --------------------------

# --- Color Codes ---
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[1;34m'
MAGENTA='\033[1;35m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

clear

# --- ASCII Art Banner ---
BANNER=$(
	cat <<'EOF'


                                ██╗    ██╗ █████╗ ███╗   ██╗██╗███████╗ █████╗ ██╗  ██╗
                                ██║    ██║██╔══██╗████╗  ██║██║██╔════╝██╔══██╗██║  ██║
                                ██║ █╗ ██║███████║██╔██╗ ██║██║███████╗███████║███████║
                                ██║███╗██║██╔══██║██║╚██╗██║██║╚════██║██╔══██║██╔══██║
                                ╚███╔███╔╝██║  ██║██║ ╚████║██║███████║██║  ██║██║  ██║
                                ╚══╝╚══╝ ╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝
                               🔊 Wanisah Interactive Installer - Sit back and have fun!

EOF
)

if command -v lolcat &>/dev/null; then
	echo "$BANNER" | lolcat
else
	echo -e "${MAGENTA}$BANNER${NC}"
fi

echo "----------------------------------------------------------------------------------------------------------------"

# STEP 1: System Requirements
echo -e "\n${BOLD}${BLUE}📦 Starting Wanisah installation...${NC}"
echo "-----------------------------------"

if [[ ! -f arch_req.txt ]]; then
	echo -e "${RED}❌ Missing 'arch_req.txt'. Please make sure it exists.${NC}"
	exit 1
fi

echo -e "${YELLOW}🔧 Installing required system packages with pacman...${NC}"
sudo pacman -S --needed --noconfirm $(<arch_req.txt)

# STEP 2: Python Check
echo -e "\n${BLUE}🐍 Checking for Python 3.11...${NC}"
if ! command -v python3.11 &>/dev/null; then
	echo -e "${RED}❌ python3.11 not found. Please install it with pyenv:${NC}"
	echo ""
	echo "   pyenv install 3.11.9"
	echo "   pyenv local 3.11.9"
	echo ""
	exit 1
fi

# STEP 3: Virtual Environment
echo -e "\n${BLUE}📁 Setting up virtual environment...${NC}"
if [[ ! -d "venv" ]]; then
	echo -e "${CYAN}🔧 Creating Python 3.11 virtual environment...${NC}"
	python3.11 -m venv venv
else
	echo -e "${YELLOW}🔄 Virtual environment already exists. Activating it...${NC}"
fi

# STEP 4: Activate virtual environment (use correct shell detection)
if [ -n "$FISH_VERSION" ]; then
	# Running in Fish shell
	source venv/bin/activate.fish
elif [ -n "$ZSH_VERSION" ]; then
	source venv/bin/activate
elif [ -n "$BASH_VERSION" ]; then
	source venv/bin/activate
else
	echo -e "${RED}⚠️ Unknown or unsupported shell. Attempting default activation...${NC}"
	source venv/bin/activate 2>/dev/null || {
		echo -e "${RED}❌ Could not activate virtual environment. Please do so manually.${NC}"
		exit 1
	}
fi
# STEP 5: Python Dependencies
echo -e "\n${BLUE}📦 Installing Python dependencies...${NC}"
if [[ ! -f requirements.txt ]]; then
	echo -e "${RED}❌ Missing 'requirements.txt'. Please make sure it exists.${NC}"
	exit 1
fi

pip install --upgrade pip
pip install -r requirements.txt

# STEP 6: Piper Voices
echo -e "\n${CYAN}🗣️ Downloading Piper voice models (TTS)...${NC}"
python3 -m piper.download_voices en_US-ryan-medium
python3 -m piper.download_voices tr_TR-dfki-medium

# STEP 7: Vosk Model Selection
echo -e "\n${CYAN}🎤 Downloading Vosk speech recognition models (STT)...${NC}"
mkdir -p modals

# Make sure testyyy directory exists
if [[ ! -d "modals" ]]; then
	echo -e "${CYAN}📁 'testyyy' directory not found. Creating it...${NC}"
	mkdir -p testyyy
fi

# Declare available English Vosk models
declare -A VOSK_EN_MODELS
VOSK_EN_MODELS["1"]="vosk-model-small-en-us-0.15"
VOSK_EN_MODELS["2"]="vosk-model-en-us-0.22"
VOSK_EN_MODELS["3"]="vosk-model-en-us-0.22-lgraph"
VOSK_EN_MODELS["4"]="vosk-model-en-us-0.42-gigaspeech"

echo ""
echo -e "${YELLOW}🌐 Choose English Vosk STT Model:${NC}"
echo "  1) Small         (40MB)     - WER 9.85 | Fast, good for Android/RPi"
echo "  2) Medium        (1.8GB)    - WER 5.69 | Most accurate, general use"
echo "  3) LGraph        (128MB)    - WER 7.82 | Lightweight + dynamic graph"
echo "  4) Gigaspeech    (2.3GB)    - WER 5.64 | Optimized for podcasts/audio"
read -p "Your choice (1-4): " EN_CHOICE
EN_MODEL=${VOSK_EN_MODELS[$EN_CHOICE]}

if [[ -z "$EN_MODEL" ]]; then
	echo -e "${RED}❌ Invalid selection. Aborting.${NC}"
	exit 1
fi

echo -e "\n${GREEN}📥 Downloading English model: $EN_MODEL${NC}"
wget -q --show-progress "https://alphacephei.com/vosk/models/$EN_MODEL.zip"
unzip -q "$EN_MODEL.zip"
mv "$EN_MODEL" "modals/vosk-model"
rm "$EN_MODEL.zip"

# STEP: Fixed Turkish Model
TR_MODEL="vosk-model-small-tr-0.3"
echo -e "\n${GREEN}📥 Downloading Turkish model: $TR_MODEL${NC}"
wget -q --show-progress "https://alphacephei.com/vosk/models/$TR_MODEL.zip"
unzip -q "$TR_MODEL.zip"
mv "$TR_MODEL" "models/vosk-model-tr"
rm "$TR_MODEL.zip"

# ✅ Done
echo -e "\n${BOLD}${GREEN}✅ Wanisah was installed successfully!${NC}"
echo -e "${BLUE}🚀 Run it with:${NC} ${YELLOW}python main.py${NC}"
