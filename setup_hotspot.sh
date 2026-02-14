#!/bin/bash

echo "============================================"
echo "Configuração de Hotspot WiFi - Suple 360"
echo "============================================"
echo

# Instala pacotes necessários
echo "📦 Instalando pacotes necessários..."
sudo apt update
sudo apt install -y hostapd dnsmasq

# Para os serviços
echo "⏸️  Parando serviços..."
sudo systemctl stop hostapd
sudo systemctl stop dnsmasq

# Backup das configurações originais
echo "💾 Fazendo backup das configurações..."
sudo cp /etc/dhcpcd.conf /etc/dhcpcd.conf.backup 2>/dev/null || true
sudo cp /etc/dnsmasq.conf /etc/dnsmasq.conf.backup 2>/dev/null || true

# Configura IP estático para wlan0
echo "🔧 Configurando IP estático..."
sudo tee -a /etc/dhcpcd.conf > /dev/null << EOF

# Configuração Hotspot Suple 360
interface wlan0
    static ip_address=192.168.10.1/24
    nohook wpa_supplicant
EOF

# Configura DHCP (dnsmasq)
echo "🔧 Configurando DHCP..."
sudo tee /etc/dnsmasq.conf > /dev/null << EOF
# Configuração Suple 360 Hotspot
interface=wlan0
dhcp-range=192.168.10.10,192.168.10.50,255.255.255.0,24h
domain=wlan
address=/gw.wlan/192.168.10.1
EOF

# Configura Access Point (hostapd)
echo "🔧 Configurando Access Point..."
sudo tee /etc/hostapd/hostapd.conf > /dev/null << EOF
# Configuração Suple 360 Hotspot
interface=wlan0
driver=nl80211
ssid=Suple360
hw_mode=g
channel=7
wmm_enabled=0
macaddr_acl=0
auth_algs=1
ignore_broadcast_ssid=0
wpa=2
wpa_passphrase=suple360
wpa_key_mgmt=WPA-PSK
wpa_pairwise=TKIP
rsn_pairwise=CCMP
EOF

# Aponta hostapd para o arquivo de configuração
echo "🔧 Configurando caminho do hostapd..."
sudo tee /etc/default/hostapd > /dev/null << EOF
DAEMON_CONF="/etc/hostapd/hostapd.conf"
EOF

# Habilita IP forwarding (para compartilhar internet se tiver eth0)
echo "🌐 Habilitando IP forwarding..."
sudo sed -i 's/#net.ipv4.ip_forward=1/net.ipv4.ip_forward=1/' /etc/sysctl.conf
sudo sysctl -w net.ipv4.ip_forward=1

# Configura NAT (para compartilhar internet de eth0 para wlan0)
echo "🔧 Configurando NAT..."
sudo iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
sudo iptables -A FORWARD -i eth0 -o wlan0 -m state --state RELATED,ESTABLISHED -j ACCEPT
sudo iptables -A FORWARD -i wlan0 -o eth0 -j ACCEPT

# Salva regras iptables
sudo sh -c "iptables-save > /etc/iptables.ipv4.nat"

# Carrega iptables no boot
if ! grep -q "iptables-restore" /etc/rc.local 2>/dev/null; then
    sudo sed -i 's/exit 0/iptables-restore < \/etc\/iptables.ipv4.nat\nexit 0/' /etc/rc.local
fi

# Habilita e inicia serviços
echo "🚀 Habilitando serviços..."
sudo systemctl unmask hostapd
sudo systemctl enable hostapd
sudo systemctl enable dnsmasq

echo
echo "============================================"
echo "✅ Configuração concluída!"
echo "============================================"
echo
echo "Nome da rede: Suple360"
echo "Senha: suple360"
echo "IP do Raspberry: 192.168.10.1"
echo "Acesso web: http://192.168.10.1:5000"
echo
echo "Para aplicar as configurações, reinicie o sistema:"
echo "  sudo reboot"
echo
echo "Após reiniciar:"
echo "  - Conecte no WiFi 'Suple360' (senha: suple360)"
echo "  - Acesse: http://192.168.10.1:5000"
echo
echo "⚠️  IMPORTANTE: O WiFi atual será desabilitado!"
echo "   Para reverter, restaure os backups:"
echo "   sudo cp /etc/dhcpcd.conf.backup /etc/dhcpcd.conf"
echo
