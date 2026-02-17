#!/bin/bash
# Script para iniciar Suple360 manualmente

# Para processos existentes
pkill -f "python3.*main.py" 2>/dev/null
sleep 2

# Limpa logs
> /tmp/suple360.log

# Diretório do projeto
cd /home/suple/Desktop/suple360v2

# Inicia o sistema
./run.sh > /tmp/suple360.log 2>&1 &

# Aguarda Flask iniciar
sleep 10

echo "✅ Sistema Suple360 iniciado!"
echo "📡 Acesse: http://localhost:5000"
echo "🗺️  Mapa 2D: http://localhost:5000/map"
echo ""
echo "Para parar: ./stop.sh"
