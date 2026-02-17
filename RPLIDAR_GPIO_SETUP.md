# Conexão RPLidar A1 M8 via GPIO (UART) - Raspberry Pi 5

## 🔌 Pinagem RPLidar A1 M8

O RPLidar A1 M8 possui **DOIS conectores separados**:

### **Conector 1: Alimentação e Motor (3 fios)**
| Cor | Função | Descrição |
|-----|--------|-----------|
| 🔴 Vermelho | 5V | Alimentação principal (1A mínimo) |
| 🔵 Azul | GND | Terra |
| 🟡 Amarelo | MOTOCTL | Controle do motor (opcional) |

### **Conector 2: Comunicação UART (4 fios)**
| Cor | Função | Descrição |
|-----|--------|-----------|
| ⚪ Branco | RX | Recepção de dados (entrada do RPLidar) |
| 🟠 Laranja | TX | Transmissão de dados (saída do RPLidar) |
| ⚫ Preto | GND | Terra |
| 🟢 Verde | VCC/5V | Alimentação auxiliar (pode não usar) |

## 📍 Conexão no Raspberry Pi 5 GPIO

**IMPORTANTE**: GPS já usa UART0 (/dev/serial0 - GPIO 14/15), então vamos usar **UART5** para o RPLidar!

### **Conexões necessárias:**

```
CONECTOR 1 (Alimentação - 3 fios):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔴 Vermelho (5V)        →    Pino 2  (5V Power)
🔵 Azul (GND)           →    Pino 6  (GND)
🟡 Amarelo (MOTOCTL)    →    [não conectar - deixar flutuando]

CONECTOR 2 (UART - 4 fios):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚪ Branco (RX)          →    Pino 32 (GPIO 12 - UART5 TX)
🟠 Laranja (TX)         →    Pino 33 (GPIO 13 - UART5 RX)
⚫ Preto (GND)          →    Pino 34 (GND)
🟢 Verde (VCC)          →    [não conectar]
```

### Diagrama de Pinos GPIO:
```
     3.3V  [ 1] [ 2]  5V ←────────── 🔴 Vermelho (Conector 1)
   GPIO 2  [ 3] [ 4]  5V
   GPIO 3  [ 5] [ 6]  GND ←────────── 🔵 Azul (Conector 1)
   GPIO 4  [ 7] [ 8]  GPIO 14 (UART0 TX) ← GPS
      GND  [ 9] [10]  GPIO 15 (UART0 RX) ← GPS
  GPIO 17  [11] [12]  GPIO 18
  GPIO 27  [13] [14]  GND
  GPIO 22  [15] [16]  GPIO 23
     3.3V  [17] [18]  GPIO 24
  GPIO 10  [19] [20]  GND
   GPIO 9  [21] [22]  GPIO 25
  GPIO 11  [23] [24]  GPIO 8
      GND  [25] [26]  GPIO 7
   GPIO 0  [27] [28]  GPIO 1
   GPIO 5  [29] [30]  GND
   GPIO 6  [31] [32]  GPIO 12 (UART5 TX) ← ⚪ Branco (Conector 2)
  GPIO 13  [33] [34]  GND ←────────────── ⚫ Preto (Conector 2)
  (UART5 RX) ↑
  🟠 Laranja (Conector 2)
```

## ⚙️ Configuração do Sistema

### 1. Habilitar UART5 no Raspberry Pi 5

Adicione a seguinte linha ao arquivo `/boot/firmware/config.txt`:

```bash
sudo nano /boot/firmware/config.txt
```

Adicione no final do arquivo:
```
# UART5 para RPLidar A1 M8 (GPIO 12/13)
dtoverlay=uart5
```

Salve e reinicie:
```bash
sudo reboot
```

### 2. Verificar Porta Serial Criada

Após reiniciar, verifique se `/dev/ttyAMA4` foi criada:

```bash
ls -la /dev/ttyAMA4
```

Saída esperada:
```
crw-rw---- 1 root dialout 204, 68 Feb 14 17:40 /dev/ttyAMA4
```

### 3. Adicionar Permissões ao Usuário

```bash
sudo usermod -a -G dialout $USER
sudo usermod -a -G tty $USER
```

**IMPORTANTE**: Faça logout e login novamente para as permissões terem efeito.

### 4. Testar Comunicação com RPLidar

Primeiro conecte os fios conforme o diagrama acima, depois teste:

```bash
# Verificar se a porta responde
sudo python3 -c "
import serial
ser = serial.Serial('/dev/ttyAMA4', 115200, timeout=2)
print('✓ Porta serial abriu com sucesso!')
ser.close()
"
```

### 5. Teste com RPLidar Python

```bash
cd /home/suple/Desktop/suple360v2
sudo python3 -c "
from rplidar import RPLidar
print('Conectando ao RPLidar...')
lidar = RPLidar('/dev/ttyAMA4', baudrate=115200)
print('✓ RPLidar conectado!')
info = lidar.get_info()
print(f'Info: {info}')
health = lidar.get_health()
print(f'Saúde: {health}')
lidar.stop()
lidar.disconnect()
print('✓ Teste concluído!')
"
```

## 🐍 Configuração no Código Python

Atualize o arquivo de configuração para usar a porta UART5:

```python
# src/config.py
LIDAR_PORT = "/dev/ttyAMA4"  # UART5 (GPIO 12/13)
LIDAR_BAUD = 115200  # Baudrate padrão do RPLidar A1 M8
```

Ou use o comando automático:
```bash
cd /home/suple/Desktop/suple360v2
sed -i 's|LIDAR_PORT = "/dev/ttyUSB0"|LIDAR_PORT = "/dev/ttyAMA4"|' src/config.py
```

## ⚡ Vantagens da Conexão GPIO

✅ **Mais estável** - Conexão direta UART, sem conversor USB-Serial  
✅ **Menor latência** - Comunicação nativa do hardware  
✅ **Libera porta USB** - Para outros dispositivos  
✅ **Mais compacto** - Menos cabos e conversores  
✅ **Menos interferência** - Sem ruído do conversor USB  

## 🔍 Troubleshooting

### Erro: Permission denied
```bash
# Dar permissão temporária
sudo chmod 666 /dev/ttyAMA4

# OU adicionar usuário ao grupo (requer logout/login)
sudo usermod -a -G dialout $USER
```

### Porta /dev/ttyAMA4 não existe

Verifique se adicionou `dtoverlay=uart5` no config.txt:
```bash
sudo grep uart5 /boot/firmware/config.txt
```

Se não tiver, adicione e reinicie:
```bash
echo "dtoverlay=uart5" | sudo tee -a /boot/firmware/config.txt
sudo reboot
```

### LIDAR não responde

1. **Verifique conexões físicas**:
   - RX do RPLidar (branco) → TX do Pi (GPIO 12 / Pino 32)
   - TX do RPLidar (amarelo) → RX do Pi (GPIO 13 / Pino 33)
   - GND conectado
   - 5V com alimentação adequada (min 1A)

2. **Teste a porta serial**:
```bash
sudo apt install screen -y
sudo screen /dev/ttyAMA4 115200
```

3. **Verifique com sudo primeiro**:
```bash
sudo python3 -c "from rplidar import RPLidar; l = RPLidar('/dev/ttyAMA4'); print(l.get_info())"
```

### Motor do LIDAR não gira

O RPLidar A1 M8 inicia o motor automaticamente ao receber comandos. Se o motor não girar:

1. Verifique alimentação 5V adequada (pelo menos 1A)
2. O pino MOTOCTL pode ser deixado desconectado (não é obrigatório)
3. Teste com um scan:
```bash
sudo python3 -c "
from rplidar import RPLidar
l = RPLidar('/dev/ttyAMA4')
for i, scan in enumerate(l.iter_scans()):
    print(f'Scan {i}: {len(scan)} pontos')
    if i > 2: break
l.stop(); l.disconnect()
"
```

## 📝 Notas Importantes

1. **DOIS CONECTORES separados**:
   - **Conector 1 (3 fios)**: Alimentação e motor
   - **Conector 2 (4 fios)**: Comunicação UART

2. **RX e TX são CRUZADOS**: 
   - RX do RPLidar (branco) conecta no TX do Pi (GPIO 12 - saída)
   - TX do RPLidar (laranja) conecta no RX do Pi (GPIO 13 - entrada)

3. **Três fios GND disponíveis**:
   - Azul (Conector 1) → Pino 6 (GND)
   - Preto (Conector 2) → Pino 34 (GND)
   - Total: 2 fios GND devem ser conectados

4. **GPS usa UART0**: 
   - GPS NEO-6M já está em /dev/serial0 (GPIO 14/15)
   - RPLidar usa UART5 em /dev/ttyAMA4 (GPIO 12/13)
   - Não há conflito entre os dois!

5. **Baudrate**: 
   - RPLidar A1 M8 usa **115200 baud** (padrão)
   - Não confundir com baudrate do GPS que é 9600

6. **Alimentação**: 
   - RPLidar precisa de **5V / 1A mínimo**
   - Usar fonte adequada ou pino 5V do Pi (se fonte do Pi for robusta)

7. **MOTOCTL (Fio Amarelo do Conector 1)**:
   - Controle do motor é **opcional**
   - Motor inicia automaticamente via comandos serial
   - **Deixar flutuando** (não conectar) - funciona normalmente

8. **Fio Verde (Conector 2)**:
   - Geralmente é VCC/5V auxiliar ou não usado
   - **Não conectar** - alimentação já vem pelo fio vermelho

9. **Dispositivos no sistema**:
   - `/dev/serial0` → GPS NEO-6M (UART0)
   - `/dev/ttyAMA4` → RPLidar A1 M8 (UART5)
   - `/dev/ttyUSB0` → (liberado, pode remover cabo USB do RPLidar)

## 🚀 Passo a Passo Resumido

1. **Conectar fios físicos** conforme diagrama:
   - **Conector 1 (3 fios)**: Vermelho→Pino2, Azul→Pino6
   - **Conector 2 (4 fios)**: Branco→Pino32, Laranja→Pino33, Preto→Pino34
   
2. **Adicionar `dtoverlay=uart5`** no /boot/firmware/config.txt
3. **Reiniciar** o Raspberry Pi
4. **Adicionar permissões**: `sudo usermod -a -G dialout $USER`
5. **Fazer logout/login** para aplicar permissões
6. **Testar porta**: `ls -la /dev/ttyAMA4`
7. **Atualizar código**: Mudar LIDAR_PORT para "/dev/ttyAMA4"
8. **Testar sistema**: `sudo python3 src/main.py`

### 📋 Checklist de Conexões:

```
CONECTOR 1 (Alimentação):
☐ 🔴 Vermelho → Pino 2 (5V)
☐ 🔵 Azul → Pino 6 (GND)
☐ 🟡 Amarelo → [NÃO CONECTAR]

CONECTOR 2 (UART):
☐ ⚪ Branco → Pino 32 (GPIO 12)
☐ 🟠 Laranja → Pino 33 (GPIO 13)
☐ ⚫ Preto → Pino 34 (GND)
☐ 🟢 Verde → [NÃO CONECTAR]

TOTAL: 5 fios conectados, 2 fios sem conexão
```

Pronto! Agora o RPLidar está conectado via GPIO direto! 🎉
