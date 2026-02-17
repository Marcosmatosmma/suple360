#!/bin/bash
# Script de instalação do RPLidar A1 M8 via GPIO (UART5)

echo "========================================="
echo "  RPLidar A1 M8 - Instalação GPIO"
echo "========================================="
echo ""

# Verifica se já está configurado
if grep -q "dtoverlay=uart5" /boot/firmware/config.txt; then
    echo "✓ UART5 já está habilitado no config.txt"
else
    echo "→ Adicionando dtoverlay=uart5 no config.txt..."
    echo "" | sudo tee -a /boot/firmware/config.txt
    echo "# UART5 para RPLidar A1 M8 (GPIO 12/13 = Pinos 32/33)" | sudo tee -a /boot/firmware/config.txt
    echo "dtoverlay=uart5" | sudo tee -a /boot/firmware/config.txt
    echo "✓ UART5 habilitado!"
    REBOOT_NEEDED=1
fi

# Adiciona usuário aos grupos necessários
echo ""
echo "→ Adicionando usuário aos grupos dialout e tty..."
sudo usermod -a -G dialout $USER
sudo usermod -a -G tty $USER
echo "✓ Permissões configuradas!"

# Atualiza config.py
echo ""
echo "→ Atualizando src/config.py..."
cd /home/suple/Desktop/suple360v2
if grep -q 'LIDAR_PORT = "/dev/ttyUSB0"' src/config.py; then
    sed -i 's|LIDAR_PORT = "/dev/ttyUSB0"|LIDAR_PORT = "/dev/ttyAMA4"|' src/config.py
    echo "✓ Porta LIDAR atualizada para /dev/ttyAMA4"
else
    echo "⚠ config.py já está configurado ou tem formato diferente"
fi

echo ""
echo "========================================="
echo "  Configuração Concluída!"
echo "========================================="
echo ""

if [ "$REBOOT_NEEDED" = "1" ]; then
    echo "⚠  ATENÇÃO: Você precisa:"
    echo ""
    echo "   1. CONECTAR os fios do RPLidar (2 conectores):"
    echo ""
    echo "      CONECTOR 1 (Alimentação - 3 fios):"
    echo "      • 🔴 Vermelho (5V)      → Pino 2"
    echo "      • 🔵 Azul (GND)         → Pino 6"
    echo "      • 🟡 Amarelo (MOTOCTL)  → [NÃO CONECTAR]"
    echo ""
    echo "      CONECTOR 2 (UART - 4 fios):"
    echo "      • ⚪ Branco (RX)        → Pino 32 (GPIO 12)"
    echo "      • 🟠 Laranja (TX)       → Pino 33 (GPIO 13)"
    echo "      • ⚫ Preto (GND)        → Pino 34"
    echo "      • 🟢 Verde (VCC)        → [NÃO CONECTAR]"
    echo ""
    echo "      TOTAL: 5 fios conectados, 2 sem conexão"
    echo ""
    echo "   2. REINICIAR o sistema:"
    echo "      sudo reboot"
    echo ""
    echo "   3. Após reiniciar, fazer LOGOUT/LOGIN para aplicar permissões"
    echo ""
    echo "   4. Testar com: ls -la /dev/ttyAMA4"
    echo ""
else
    echo "✓ Sistema já configurado!"
    echo ""
    echo "→ Verifique se a porta existe:"
    ls -la /dev/ttyAMA4 2>/dev/null && echo "  ✓ /dev/ttyAMA4 detectado!" || echo "  ⚠ /dev/ttyAMA4 não encontrado - reinicie o sistema"
    echo ""
    echo "→ Para testar o RPLidar:"
    echo "  sudo python3 -c \"from rplidar import RPLidar; l = RPLidar('/dev/ttyAMA4'); print(l.get_info())\""
    echo ""
fi

echo "========================================="
echo "📖 Documentação completa em:"
echo "   RPLIDAR_GPIO_SETUP.md"
echo "========================================="
