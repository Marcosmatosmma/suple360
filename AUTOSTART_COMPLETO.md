# 🚀 GUIA DE AUTOSTART - Sistema Suple360

## ✅ Status da Instalação

**Autostart configurado com sucesso!**

O sistema está configurado para iniciar automaticamente quando você:
1. Liga o Raspberry Pi
2. Faz login na interface gráfica

## 📋 Como Funciona

1. **Desktop faz login** → Executa `~/.config/autostart/suple360.desktop`
2. **Desktop autostart** → Chama `/home/suple/Desktop/suple360v2/autostart.sh`
3. **Script autostart.sh**:
   - Aguarda 20 segundos (sistema estabilizar)
   - Inicia `python3 src/main.py` em background
   - Aguarda 30 segundos (Flask iniciar)
   - Verifica se servidor está respondendo
   - Abre Chromium em modo kiosk fullscreen

## 🧪 Testar Antes de Reiniciar

```bash
cd /home/suple/Desktop/suple360v2
./test_autostart.sh
```

Este script simula o autostart e mostra:
- ✓ Se processo Python está rodando
- ✓ Se Chromium abriu
- ✓ Se servidor Flask responde
- 📝 Logs do sistema

## 🔄 Reiniciar e Testar

```bash
sudo reboot
```

Após reiniciar:
1. Faça login normalmente
2. Aguarde ~1 minuto
3. Sistema deve abrir automaticamente em tela cheia

## 📊 Verificar se Funcionou

### Verificar processo rodando:
```bash
ps aux | grep python3.*main.py
```

### Verificar navegador:
```bash
ps aux | grep chromium
```

### Testar API:
```bash
curl http://localhost:5000/api/gps/status
```

## 📝 Logs

### Log do autostart:
```bash
cat /tmp/suple360_autostart.log
```

### Log do sistema:
```bash
tail -50 /tmp/suple360.log
```

## ⚙️ Configurações

### Arquivos importantes:
- `~/.config/autostart/suple360.desktop` - Desktop autostart entry
- `/home/suple/Desktop/suple360v2/autostart.sh` - Script de inicialização
- `/home/suple/Desktop/suple360v2/run.sh` - Script que inicia Python

### Modificar tempo de espera:

Edite `autostart.sh`:
```bash
nano /home/suple/Desktop/suple360v2/autostart.sh
```

Altere as linhas:
```bash
sleep 20  # Tempo inicial (linha 10)
sleep 30  # Tempo para Flask (linha 26)
```

## 🛠️ Troubleshooting

### Sistema não inicia automaticamente

1. **Verificar se autostart existe:**
```bash
ls -la ~/.config/autostart/suple360.desktop
```

2. **Reinstalar autostart:**
```bash
cd /home/suple/Desktop/suple360v2
./install_autostart_complete.sh
```

3. **Verificar logs após reboot:**
```bash
cat /tmp/suple360_autostart.log
cat /tmp/suple360.log
```

### Navegador não abre

1. **Verificar se Chromium está instalado:**
```bash
which chromium-browser
```

2. **Instalar se necessário:**
```bash
sudo apt install chromium-browser -y
```

### Servidor não responde

1. **Verificar se processo está rodando:**
```bash
ps aux | grep python3.*main.py
```

2. **Ver erros nos logs:**
```bash
tail -100 /tmp/suple360.log | grep -E "❌|Error|Exception"
```

3. **Iniciar manualmente para debug:**
```bash
cd /home/suple/Desktop/suple360v2
python3 src/main.py
```

## 🔧 Alternativa: Systemd Service

Se o desktop autostart não funcionar, use systemd:

### Habilitar serviço:
```bash
sudo systemctl enable suple360.service
sudo systemctl start suple360.service
```

### Ver status:
```bash
sudo systemctl status suple360.service
```

### Ver logs:
```bash
sudo journalctl -u suple360.service -f
```

### Desabilitar (voltar para desktop autostart):
```bash
sudo systemctl disable suple360.service
sudo systemctl stop suple360.service
```

## 📱 Funcionalidades Disponíveis

O sistema funciona **COM ou SEM câmera**:

✅ **Com Câmera**: Detecção completa de buracos  
✅ **Sem Câmera**: GPS, mapas, histórico e configurações funcionam

## 🎯 Comportamento Esperado

### No boot:
1. Pi liga → 0s
2. Desktop carrega → ~30s
3. Login automático (se configurado) → ~40s
4. Autostart executa → ~40s
5. Sistema Python inicia → ~60s
6. Flask responde → ~90s
7. Chromium abre fullscreen → ~100s

**Total: ~1min 40s** desde ligar até sistema pronto

## ⚡ Otimizações Futuras

Para boot mais rápido:
1. Desabilitar serviços desnecessários
2. Usar autologin
3. Reduzir timeouts no autostart.sh
4. Usar systemd service ao invés de desktop autostart

## 📞 Comandos Úteis

```bash
# Iniciar manualmente
cd /home/suple/Desktop/suple360v2
./run.sh

# Parar sistema
pkill -f "python3.*main.py"
pkill chromium

# Reiniciar sistema
pkill -f "python3.*main.py" && sleep 2 && ./run.sh &

# Ver processos
ps aux | grep -E "python3|chromium"

# Testar autostart
./test_autostart.sh
```

---

**🎉 Sistema Pronto para Uso Automático!**

Após reiniciar, o sistema iniciará sozinho e estará pronto para detectar buracos! 🚗💨
