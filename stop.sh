#!/bin/bash

echo "🛑 Parando Sistema Suple 360..."

# Para o processo Python
echo "  Parando Python..."
pkill -f "python3.*main.py"

# Para o Chromium
echo "  Parando Chromium..."
pkill chromium

sleep 2

# Verifica se parou
if pgrep -f "python3.*main.py" > /dev/null; then
    echo "  ⚠️  Python ainda rodando, forçando..."
    pkill -9 -f "python3.*main.py"
fi

if pgrep chromium > /dev/null; then
    echo "  ⚠️  Chromium ainda rodando, forçando..."
    pkill -9 chromium
fi

echo "✅ Sistema parado!"
