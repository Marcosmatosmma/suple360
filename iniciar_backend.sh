#!/bin/bash
# Script simples para iniciar apenas o backend (sem navegador)

# Para processos existentes
pkill -f "python3.*main.py" 2>/dev/null
sleep 2

# Diretório do projeto
cd /home/suple/Desktop/suple360v2

# Inicia o sistema
./run.sh > /tmp/suple360.log 2>&1 &

echo "✓ Sistema Suple360 iniciado em background"
echo "✓ Acesse: http://localhost:5000"
echo "✓ Logs: /tmp/suple360.log"
