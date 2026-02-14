# 🚀 Guia de Autostart - Suple 360

## Como instalar o autostart

Execute o instalador:

```bash
cd /home/suple/Desktop/suple360v2
./install_autostart.sh
```

Pronto! O sistema agora iniciará automaticamente ao ligar o Raspberry Pi.

---

## O que acontece ao ligar?

1. ⏱️ Aguarda 10 segundos para boot completo
2. 📡 Conecta ao WiFi ESP8266 (se configurado)
3. 🚀 Executa `run.sh` (que usa `/usr/bin/python3`)
4. ⏱️ Aguarda 10 segundos para Flask iniciar
5. 🌐 Abre Chromium em modo kiosk no `http://localhost:5000`

---

## Testar sem reiniciar

```bash
/home/suple/Desktop/suple360v2/autostart.sh
```

---

## Ver logs em tempo real

```bash
tail -f /tmp/suple360.log
```

---

## Desabilitar autostart

```bash
rm ~/.config/autostart/suple360.desktop
```

---

## Reabilitar autostart

```bash
cd /home/suple/Desktop/suple360v2
./install_autostart.sh
```

---

## Estrutura de arquivos

- **autostart.sh** → Script principal de inicialização
- **run.sh** → Script que você já usa (com `/usr/bin/python3`)
- **suple360.desktop** → Arquivo desktop entry
- **install_autostart.sh** → Instalador automático
- **/tmp/suple360.log** → Logs do sistema

---

## Troubleshooting

### Sistema não inicia automaticamente

```bash
# Verifica se está instalado
ls ~/.config/autostart/suple360.desktop

# Reinstala
cd /home/suple/Desktop/suple360v2
./install_autostart.sh
```

### Navegador não abre

```bash
# Instala Chromium (se necessário)
sudo apt install chromium-browser

# Testa manualmente
DISPLAY=:0 chromium-browser http://localhost:5000
```

### Ver o que está acontecendo

```bash
# Logs em tempo real
tail -f /tmp/suple360.log

# Processos rodando
ps aux | grep python3
ps aux | grep chromium
```

### Reiniciar apenas o sistema (sem reiniciar Pi)

```bash
# Para processos
pkill -f "python3.*main.py"
pkill chromium

# Inicia novamente
/home/suple/Desktop/suple360v2/autostart.sh
```

---

## Configurações avançadas

### Mudar tempo de espera

Edite `autostart.sh`:

```bash
nano /home/suple/Desktop/suple360v2/autostart.sh
```

Ajuste as linhas:
```bash
sleep 10  # Tempo inicial (linha 7)
sleep 10  # Tempo ESP8266 (linha 14)
sleep 10  # Tempo Flask (linha 21)
```

### Modo navegador diferente

Edite `autostart.sh` linha 24:

```bash
# Kiosk (atual - tela cheia sem barras)
chromium-browser --kiosk --noerrdialogs http://localhost:5000

# Fullscreen (com F11 para sair)
chromium-browser --start-fullscreen http://localhost:5000

# Janela normal maximizada
chromium-browser --start-maximized http://localhost:5000
```

---

## ✅ Checklist

- [ ] Executar `./install_autostart.sh`
- [ ] Testar com `./autostart.sh` (sem reiniciar)
- [ ] Verificar logs: `tail -f /tmp/suple360.log`
- [ ] Reiniciar Raspberry Pi: `sudo reboot`
- [ ] Confirmar que sistema iniciou automaticamente
- [ ] Confirmar que navegador abriu em tela cheia
