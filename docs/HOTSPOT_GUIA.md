# 📡 Guia Hotspot WiFi - Suple 360

## Como criar uma rede WiFi no Raspberry Pi

Execute o instalador:

```bash
cd /home/suple/Desktop/suple360v2
./install_hotspot.sh
```

Após a instalação, **reinicie o Raspberry Pi**:

```bash
sudo reboot
```

---

## 📶 Conectando ao Hotspot

Após reiniciar, procure pela rede WiFi:

**Nome da rede:** `Suple360`  
**Senha:** `suple360`

---

## 🌐 Acessando o Sistema

Após conectar na rede WiFi, abra o navegador:

```
http://192.168.50.1:5000
```

---

## ⚙️ Configuração

- **SSID (Nome):** Suple360
- **Senha:** suple360
- **IP do Raspberry Pi:** 192.168.50.1
- **Faixa DHCP:** 192.168.50.10 - 192.168.50.100
- **Canal WiFi:** 7

---

## 🔧 Personalizar Rede

Edite o script antes de executar:

```bash
nano /home/suple/Desktop/suple360v2/install_hotspot.sh
```

Altere as linhas:

```bash
SSID="Suple360"          # Nome da rede
PASSWORD="suple360"       # Senha (mínimo 8 caracteres)
```

---

## 📋 Comandos Úteis

### Ver status do hotspot

```bash
sudo systemctl status hostapd
sudo systemctl status dnsmasq
```

### Reiniciar serviços

```bash
sudo systemctl restart hostapd
sudo systemctl restart dnsmasq
```

### Ver dispositivos conectados

```bash
arp -a
```

### Parar hotspot

```bash
sudo systemctl stop hostapd
sudo systemctl stop dnsmasq
```

### Desabilitar hotspot permanentemente

```bash
sudo systemctl disable hostapd
sudo systemctl disable dnsmasq
```

---

## 🔍 Troubleshooting

### Rede não aparece

```bash
# Verificar interface WiFi
iwconfig

# Verificar status hostapd
sudo systemctl status hostapd

# Ver logs
sudo journalctl -u hostapd -f
```

### Não consegue conectar

```bash
# Verificar configuração
cat /etc/hostapd/hostapd.conf

# Reiniciar serviços
sudo systemctl restart hostapd
sudo systemctl restart dnsmasq
```

### IP não está funcionando

```bash
# Verificar IP da interface
ip addr show wlan0

# Deve mostrar: 192.168.50.1/24

# Se não estiver, reinicie dhcpcd
sudo systemctl restart dhcpcd
```

---

## 🌐 Compartilhar Internet (Opcional)

Se você conectar um cabo Ethernet ao Raspberry Pi, o hotspot automaticamente compartilhará a internet com os dispositivos conectados.

---

## ⚠️ Importante

- **O Raspberry Pi não poderá se conectar a outras redes WiFi** enquanto o hotspot estiver ativo
- Para usar WiFi normal novamente, desabilite o hotspot
- O sistema Suple 360 continuará funcionando normalmente
- Acesse via: `http://192.168.50.1:5000`

---

## 🔄 Voltar ao WiFi Normal

Para desabilitar o hotspot e usar WiFi normal:

```bash
# Para serviços
sudo systemctl stop hostapd
sudo systemctl stop dnsmasq
sudo systemctl disable hostapd
sudo systemctl disable dnsmasq

# Restaura configuração
sudo cp /etc/dhcpcd.conf.backup /etc/dhcpcd.conf

# Reinicia
sudo reboot
```

---

## ✅ Checklist de Instalação

- [ ] Executar `./install_hotspot.sh`
- [ ] Aguardar instalação completa
- [ ] Reiniciar: `sudo reboot`
- [ ] Procurar rede WiFi "Suple360"
- [ ] Conectar com senha "suple360"
- [ ] Acessar `http://192.168.50.1:5000`
- [ ] Verificar sistema funcionando

---

## 📱 Conexão Completa

### Fluxo de uso:

1. **Ligue o Raspberry Pi** → Sistema inicia automaticamente
2. **Procure rede "Suple360"** no seu PC/celular
3. **Conecte com senha "suple360"**
4. **Abra navegador:** `http://192.168.50.1:5000`
5. **Configure GPS:** `http://192.168.50.1:5000/gps_config`

---

## 🎯 Resumo

| Item | Valor |
|------|-------|
| **Nome da Rede** | Suple360 |
| **Senha** | suple360 |
| **IP Raspberry Pi** | 192.168.50.1 |
| **URL Sistema** | http://192.168.50.1:5000 |
| **URL Config GPS** | http://192.168.50.1:5000/gps_config |
