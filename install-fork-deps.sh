#!/bin/bash
# Installation script for Ulauncher fork dependencies

set -e

echo "🚀 Installing Ulauncher Fork Dependencies"
echo "=========================================="
echo ""

# Detect package manager
if command -v apt &> /dev/null; then
    PKG_MANAGER="apt"
    WEBKIT_PKG="gir1.2-webkit2-4.1"
elif command -v dnf &> /dev/null; then
    PKG_MANAGER="dnf"
    WEBKIT_PKG="webkit2gtk4.1"
elif command -v pacman &> /dev/null; then
    PKG_MANAGER="pacman"
    WEBKIT_PKG="webkit2gtk-4.1"
else
    echo "❌ Unsupported package manager. Please install WebKit2GTK manually."
    exit 1
fi

echo "📦 Detected package manager: $PKG_MANAGER"
echo ""

# Install WebKit2GTK
echo "Installing WebKit2GTK..."
case $PKG_MANAGER in
    apt)
        sudo apt update
        sudo apt install -y $WEBKIT_PKG
        ;;
    dnf)
        sudo dnf install -y $WEBKIT_PKG
        ;;
    pacman)
        sudo pacman -S --noconfirm $WEBKIT_PKG
        ;;
esac

echo "✅ WebKit2GTK installed"
echo ""

# Check if Ollama is installed
if command -v ollama &> /dev/null; then
    echo "✅ Ollama already installed"
    
    # Check if Mistral model is available
    if ollama list | grep -q mistral; then
        echo "✅ Mistral model already installed"
    else
        echo "📥 Pulling Mistral model..."
        ollama pull mistral
        echo "✅ Mistral model installed"
    fi
else
    echo "📥 Installing Ollama..."
    curl -fsSL https://ollama.com/install.sh | sh
    echo "✅ Ollama installed"
    
    echo "📥 Pulling Mistral model..."
    ollama pull mistral
    echo "✅ Mistral model installed"
fi

echo ""
echo "=========================================="
echo "✅ All dependencies installed!"
echo ""
echo "Next steps:"
echo "1. Start Ollama: ollama serve"
echo "2. Run Ulauncher: python3 -m ulauncher"
echo "3. Try 'g <query>' for web search"
echo "4. Try 'a <query>' for AI queries"
echo ""
echo "See FORK_FEATURES.md for more details."
