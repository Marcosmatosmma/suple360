#!/bin/bash

echo "============================================"
echo "Instalador Systemd Service - Suple 360"
echo "============================================"
echo

# Copia o service para systemd
sudo cp /home/suple/Desktop/suple360v2/suple360.service /etc/systemd/system/

# Recarrega systemd
sudo systemctl daemon-reload

# Habilita o serviço
sudo systemctl enable suple360.service

echo
echo "============================================"
echo "✅ Serviço systemd instalado!"
echo "============================================"
echo
echo "Comandos úteis:"
echo "  Iniciar:  sudo systemctl start suple360"
echo "  Parar:    sudo systemctl stop suple360"
echo "  Status:   sudo systemctl status suple360"
echo "  Logs:     sudo journalctl -u suple360 -f"
echo "  Desabilitar: sudo systemctl disable suple360"
echo
echo "O sistema iniciará automaticamente no próximo boot."
echo
