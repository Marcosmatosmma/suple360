#!/bin/bash

# Script de autostart para Raspberry Pi
# Inicia o sistema Suple 360 e abre o navegador automaticamente

# Aguarda 10 segundos para garantir que o sistema está pronto
sleep 10

# Diretório do projeto
PROJECT_DIR="/home/suple/Desktop/suple360v2"

# Aguarda conectar ao WiFi do ESP8266 (opcional)
# Tenta conectar ao WiFi do ESP8266 se configurado
if grep -q "ESP8266" /etc/wpa_supplicant/wpa_supplicant.conf 2>/dev/null; then
    echo "Aguardando conexão WiFi ESP8266..."
    sleep 10
fi

# Inicia o sistema usando o run.sh
cd "$PROJECT_DIR"
./run.sh > /tmp/suple360.log 2>&1 &

# Aguarda o Flask iniciar (10 segundos)
sleep 10

# Abre o navegador Chromium em modo normal maximizado
DISPLAY=:0 chromium --start-maximized http://localhost:5000 &

echo "Sistema Suple 360 iniciado com sucesso!"
