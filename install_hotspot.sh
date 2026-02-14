#!/bin/bash

echo "=========================================="
echo "Instalador de Hotspot WiFi - Suple 360"
echo "=========================================="
echo

# Nome da rede e senha
SSID="Suple360"
PASSWORD="suple360"

echo "Configuração:"
echo "  Nome da rede (SSID): $SSID"
echo "  Senha: $PASSWORD"
echo

# Instala dependências
echo "Instalando dependências..."
sudo apt update
sudo apt install -y hostapd dnsmasq

# Para os serviços
echo "Parando serviços..."
sudo systemctl stop hostapd
sudo systemctl stop dnsmasq

# Backup das configurações originais
echo "Fazendo backup das configurações..."
sudo cp /etc/dhcpcd.conf /etc/dhcpcd.conf.backup 2>/dev/null || true
sudo cp /etc/dnsmasq.conf /etc/dnsmasq.conf.backup 2>/dev/null || true

# Configura IP estático para wlan0
echo "Configurando IP estático..."
sudo tee -a /etc/dhcpcd.conf > /dev/null << EOF

# Hotspot Suple360
interface wlan0
    static ip_address=192.168.50.1/24
    nohook wpa_supplicant
EOF

# Configura dnsmasq (DHCP server)
echo "Configurando servidor DHCP..."
sudo tee /etc/dnsmasq.conf > /dev/null << EOF
interface=wlan0
dhcp-range=192.168.50.10,192.168.50.100,255.255.255.0,24h
domain=local
address=/gw.local/192.168.50.1
EOF

# Configura hostapd (Access Point)
echo "Configurando Access Point..."
sudo tee /etc/hostapd/hostapd.conf > /dev/null << EOF
interface=wlan0
driver=nl80211
ssid=$SSID
hw_mode=g
channel=7
wmm_enabled=0
macaddr_acl=0
auth_algs=1
ignore_broadcast_ssid=0
wpa=2
wpa_passphrase=$PASSWORD
wpa_key_mgmt=WPA-PSK
wpa_pairwise=TKIP
rsn_pairwise=CCMP
EOF

# Aponta hostapd para o arquivo de configuração
sudo tee /etc/default/hostapd > /dev/null << EOF
DAEMON_CONF="/etc/hostapd/hostapd.conf"
EOF

# Habilita roteamento IP
echo "Habilitando roteamento IP..."
sudo sed -i 's/#net.ipv4.ip_forward=1/net.ipv4.ip_forward=1/' /etc/sysctl.conf
sudo sysctl -p

# Configura NAT (para compartilhar internet se tiver ethernet)
echo "Configurando NAT..."
sudo iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
sudo iptables -A FORWARD -i eth0 -o wlan0 -m state --state RELATED,ESTABLISHED -j ACCEPT
sudo iptables -A FORWARD -i wlan0 -o eth0 -j ACCEPT

# Salva regras do iptables
sudo sh -c "iptables-save > /etc/iptables.ipv4.nat"

# Adiciona restore das regras no boot
if ! grep -q "iptables-restore" /etc/rc.local 2>/dev/null; then
    sudo sed -i 's/exit 0/iptables-restore < \/etc\/iptables.ipv4.nat\nexit 0/' /etc/rc.local
fi

# Habilita serviços
echo "Habilitando serviços..."
sudo systemctl unmask hostapd
sudo systemctl enable hostapd
sudo systemctl enable dnsmasq

echo
echo "=========================================="
echo "✅ Hotspot instalado com sucesso!"
echo "=========================================="
echo
echo "Configuração:"
echo "  Nome da rede: $SSID"
echo "  Senha: $PASSWORD"
echo "  IP do Raspberry Pi: 192.168.50.1"
echo
echo "Para acessar o sistema após conectar:"
echo "  http://192.168.50.1:5000"
echo
echo "⚠️  IMPORTANTE: Reinicie o Raspberry Pi"
echo "  sudo reboot"
echo
echo "Após reiniciar, a rede WiFi '$SSID' estará disponível."
echo
