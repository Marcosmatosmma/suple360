#!/bin/bash

# Script de autostart para Raspberry Pi
# Inicia o sistema Suple 360 e abre o navegador automaticamente

LOGFILE="/tmp/suple360_autostart.log"
echo "[$(date)] Iniciando autostart..." > "$LOGFILE"

# Aguarda 20 segundos para garantir que o sistema está pronto (câmera, USB, etc)
echo "[$(date)] Aguardando sistema inicializar..." >> "$LOGFILE"
sleep 20

# Diretório do projeto
PROJECT_DIR="/home/suple/Desktop/suple360v2"

# Aguarda conectar ao WiFi do ESP8266 (opcional)
if grep -q "ESP8266" /etc/wpa_supplicant/wpa_supplicant.conf 2>/dev/null; then
    echo "[$(date)] Aguardando WiFi ESP8266..." >> "$LOGFILE"
    sleep 10
fi

# Inicia o sistema usando o run.sh
echo "[$(date)] Iniciando sistema Suple360..." >> "$LOGFILE"
cd "$PROJECT_DIR"
./run.sh > /tmp/suple360.log 2>&1 &

# Aguarda o Flask iniciar completamente (30 segundos)
echo "[$(date)] Aguardando Flask..." >> "$LOGFILE"
sleep 30

# Verifica se o servidor está respondendo
echo "[$(date)] Testando servidor Flask..." >> "$LOGFILE"
for i in {1..15}; do
    if curl -s http://localhost:5000 > /dev/null 2>&1; then
        echo "[$(date)] ✓ Servidor Flask respondendo!" >> "$LOGFILE"
        break
    fi
    echo "[$(date)] Aguardando Flask... tentativa $i/15" >> "$LOGFILE"
    sleep 2
done

# Sistema iniciado com sucesso
echo "[$(date)] ✅ Sistema Suple360 iniciado com sucesso!" >> "$LOGFILE"
echo "[$(date)] 📡 Servidor disponível em http://192.168.101.16:5000" >> "$LOGFILE"
    http://localhost:5000 >> "$LOGFILE" 2>&1 &

echo "[$(date)] ✓ Autostart concluído!" >> "$LOGFILE"

echo "Sistema Suple 360 iniciado com sucesso!"
