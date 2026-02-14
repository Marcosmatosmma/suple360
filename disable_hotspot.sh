#!/bin/bash

echo "============================================"
echo "Desabilitar Hotspot - Suple 360"
echo "============================================"
echo

# Para os serviços
echo "⏸️  Parando serviços..."
sudo systemctl stop hostapd
sudo systemctl stop dnsmasq

# Desabilita os serviços
echo "❌ Desabilitando serviços..."
sudo systemctl disable hostapd
sudo systemctl disable dnsmasq

# Restaura configurações originais
echo "🔄 Restaurando configurações originais..."
if [ -f /etc/dhcpcd.conf.backup ]; then
    sudo cp /etc/dhcpcd.conf.backup /etc/dhcpcd.conf
    echo "  ✓ dhcpcd.conf restaurado"
else
    echo "  ⚠️  Backup não encontrado, removendo configuração manualmente..."
    sudo sed -i '/# Configuração Hotspot Suple 360/,/nohook wpa_supplicant/d' /etc/dhcpcd.conf
fi

if [ -f /etc/dnsmasq.conf.backup ]; then
    sudo cp /etc/dnsmasq.conf.backup /etc/dnsmasq.conf
    echo "  ✓ dnsmasq.conf restaurado"
fi

# Remove regras iptables
echo "🔧 Removendo regras de firewall..."
sudo iptables -t nat -D POSTROUTING -o eth0 -j MASQUERADE 2>/dev/null
sudo iptables -D FORWARD -i eth0 -o wlan0 -m state --state RELATED,ESTABLISHED -j ACCEPT 2>/dev/null
sudo iptables -D FORWARD -i wlan0 -o eth0 -j ACCEPT 2>/dev/null

# Reinicia serviço de rede
echo "🔄 Reiniciando serviço de rede..."
sudo systemctl restart dhcpcd

echo
echo "============================================"
echo "✅ Hotspot desabilitado!"
echo "============================================"
echo
echo "Reinicie o sistema para aplicar as mudanças:"
echo "  sudo reboot"
echo
