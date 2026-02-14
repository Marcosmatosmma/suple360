#!/bin/bash

echo "============================================================"
echo "CONFIGURAÇÃO COMPLETA DO GPS - MÉTODO INSTRUCTABLES"
echo "============================================================"
echo ""

echo "⚠️  ATENÇÃO: Este script vai modificar arquivos críticos do sistema!"
echo "    Certifique-se de ter um backup do seu sistema antes de continuar."
echo ""
read -p "Deseja continuar? (s/n): " resposta

if [ "$resposta" != "s" ]; then
    echo "Operação cancelada."
    exit 0
fi

echo ""
echo "📋 Fazendo backup dos arquivos originais..."
sudo cp /boot/config.txt /boot/config.txt.backup.$(date +%Y%m%d_%H%M%S)
sudo cp /boot/cmdline.txt /boot/cmdline.txt.backup.$(date +%Y%m%d_%H%M%S)

echo "✅ Backups criados em /boot/"
echo ""

echo "🔧 1. Configurando /boot/config.txt..."
if ! grep -q "dtoverlay=pi3-disable-bt" /boot/config.txt; then
    echo "" | sudo tee -a /boot/config.txt
    echo "# Configuração GPS (método Instructables)" | sudo tee -a /boot/config.txt
    echo "dtparam=spi=on" | sudo tee -a /boot/config.txt
    echo "dtoverlay=pi3-disable-bt" | sudo tee -a /boot/config.txt
    echo "core_freq=250" | sudo tee -a /boot/config.txt
    echo "enable_uart=1" | sudo tee -a /boot/config.txt
    echo "force_turbo=1" | sudo tee -a /boot/config.txt
    echo "✅ Configurações adicionadas ao config.txt"
else
    echo "⚠️  Configurações já existem no config.txt"
fi

echo ""
echo "🔧 2. Configurando /boot/cmdline.txt..."
echo "   Conteúdo original salvo no backup"
echo "dwc_otg.lpm_enable=0 console=tty1 root=/dev/mmcblk0p2 rootfstype=ext4 elevator=deadline fsck.repair=yes rootwait quiet splash plymouth.ignore-serial-consoles" | sudo tee /boot/cmdline.txt
echo "✅ cmdline.txt reconfigurado"

echo ""
echo "🔧 3. Desabilitando serial getty service..."
sudo systemctl stop serial-getty@ttyAMA0.service 2>/dev/null
sudo systemctl disable serial-getty@ttyAMA0.service 2>/dev/null
sudo systemctl stop serial-getty@ttyS0.service 2>/dev/null
sudo systemctl disable serial-getty@ttyS0.service 2>/dev/null
echo "✅ Serial getty desabilitado"

echo ""
echo "🔧 4. Ativando ttyS0..."
sudo systemctl enable serial-getty@ttyS0.service 2>/dev/null
echo "✅ ttyS0 ativado"

echo ""
echo "📦 5. Instalando dependências..."
sudo apt-get update
sudo apt-get install -y minicom python3-serial
sudo pip3 install pynmea2
echo "✅ Minicom, pyserial e pynmea2 instalados"

echo ""
echo "============================================================"
echo "✅ CONFIGURAÇÃO COMPLETA!"
echo "============================================================"
echo ""
echo "⚠️  IMPORTANTE - CONEXÃO FÍSICA DO GPS:"
echo ""
echo "   GPS VCC  → Raspberry Pi pino 2  (5V)"
echo "   GPS GND  → Raspberry Pi pino 6  (GND)"
echo "   GPS TX   → Raspberry Pi pino 10 (GPIO 15, RX)"
echo "   GPS RX   → Raspberry Pi pino 8  (GPIO 14, TX)  ⚠️  VOCÊ PRECISA CONECTAR ESTE FORA!"
echo ""
echo "============================================================"
echo ""
echo "🔄 REINICIE O RASPBERRY PI para aplicar as mudanças:"
echo "    sudo reboot"
echo ""
echo "📍 Após reiniciar, teste com:"
echo "    sudo cat /dev/ttyAMA0"
echo "    ou execute: python3 test_gps.py"
echo ""
