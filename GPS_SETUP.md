# 🛰️ Guia de Integração GPS GY-GPSMU2

## 📋 Especificações do Módulo

- **Modelo:** GY-GPSMU2
- **Chipset:** NEO-6M/7M/8M
- **Protocolo:** NMEA 0183
- **Baudrate:** 9600 bps
- **Tensão:** 3.3V - 5V
- **Precisão:** ~2.5m (com fix)

---

## 🔌 Conexões Físicas

### Pinagem do Módulo GPS:

```
┌─────────────────┐
│  GY-GPSMU2      │
│                 │
│  VCC  → 5V      │  (ou 3.3V)
│  GND  → GND     │
│  TX   → GPIO 15 │  (RX do Pi)
│  RX   → GPIO 14 │  (TX do Pi)
└─────────────────┘
```

### Pinagem Raspberry Pi (GPIO):

```
     3V3  (1) (2)  5V    ← Use 5V para alimentar GPS
     GPIO2 (3) (4)  5V
     GPIO3 (5) (6)  GND   ← GND
     GPIO4 (7) (8)  GPIO14 (TX)  ← Conecte RX do GPS aqui
     GND   (9) (10) GPIO15 (RX)  ← Conecte TX do GPS aqui
```

**Resumo:**
- GPS VCC → Pi pino 2 ou 4 (5V)
- GPS GND → Pi pino 6 ou 9 (GND)
- GPS TX → Pi pino 10 (GPIO 15 - RX)
- GPS RX → Pi pino 8 (GPIO 14 - TX)

---

## ⚙️ Configuração do Raspberry Pi

### 1. Habilitar Porta Serial

```bash
sudo raspi-config
```

Navegue:
1. **3 Interface Options**
2. **I6 Serial Port**
3. **"Would you like a login shell to be accessible over serial?"** → **NO**
4. **"Would you like the serial port hardware to be enabled?"** → **YES**
5. **Finish** → **Reboot**

### 2. Instalar Biblioteca pyserial

```bash
pip3 install pyserial
```

### 3. Verificar Porta Serial Disponível

```bash
ls -l /dev/serial* /dev/ttyAMA* /dev/ttyS*
```

Saída esperada:
```
lrwxrwxrwx 1 root root 5 Jan  6 12:00 /dev/serial0 -> ttyS0
crw-rw---- 1 root dialout 204, 64 Jan  6 12:00 /dev/ttyAMA0
crw-rw---- 1 root dialout   4, 64 Jan  6 12:00 /dev/ttyS0
```

---

## 🧪 Teste de Funcionamento

### Rodar Script de Teste:

```bash
cd /home/suple/Desktop/suple360v2
python3 test_gps.py
```

### O que o Script Faz:

1. **Testa portas seriais** disponíveis
2. **Detecta módulo GPS** automaticamente
3. **Lê dados NMEA** em tempo real
4. **Parseia coordenadas** (latitude, longitude, altitude)
5. **Mostra status do FIX** GPS
6. **Gera link do Google Maps**

### Saída Esperada:

```
======================================================================
TESTE DE MÓDULO GPS GY-GPSMU2
======================================================================

🔍 Testando portas seriais disponíveis...

   Testando: /dev/serial0... ✅ GPS ENCONTRADO!

======================================================================
✅ GPS CONECTADO NA PORTA: /dev/serial0
======================================================================

📡 Lendo dados NMEA... (pressione Ctrl+C para sair)

Legenda:
  $GPGGA - Posição e fix
  $GPGSA - Satélites ativos
  $GPGSV - Satélites visíveis
  $GPRMC - Dados recomendados mínimos

----------------------------------------------------------------------
[  0s] $GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47
[  1s] $GPGSA,A,3,04,05,09,12,24,25,29,30,,,,,1.8,0.9,1.5*31
[  2s] $GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A

🎯 FIX GPS OBTIDO!
----------------------------------------------------------------------

📍 Posição Atual:
   Latitude:  48.117300°
   Longitude: 11.516667°
   Altitude:  545.4m
   Satélites: 8
   Google Maps: https://www.google.com/maps?q=48.117300,11.516667
----------------------------------------------------------------------
```

---

## 🔍 Resolução de Problemas

### Problema 1: "GPS NÃO ENCONTRADO"

**Causa:** Porta serial não habilitada ou GPS não conectado

**Solução:**
```bash
# Verificar se porta serial existe
ls -l /dev/serial0

# Se não existir, habilitar via raspi-config
sudo raspi-config
# Interface Options → Serial Port
# Login shell: NO
# Hardware: YES
# Reboot
```

---

### Problema 2: "Sem dados GPS" ou dados corrompidos

**Causa:** Conexões invertidas TX/RX

**Solução:**
- GPS **TX** deve ir para Pi **RX** (GPIO 15)
- GPS **RX** deve ir para Pi **TX** (GPIO 14)
- Se não funcionar, inverta TX/RX

---

### Problema 3: "SEM FIX" (não obtém coordenadas)

**Causa:** GPS não consegue ver satélites

**Solução:**
1. **Antena conectada?** Verifique conector da antena
2. **Área externa?** GPS precisa visão do céu
3. **Espere 1-5 minutos** (cold start)
4. **Evite:** interiores, áreas cobertas, urbanos densos

**Dica:** LED no módulo pisca indicando busca de satélites:
- Piscando rápido = buscando satélites
- Piscando lento (1x/seg) = FIX obtido

---

### Problema 4: "Permission denied" ao acessar porta serial

**Causa:** Usuário não tem permissão

**Solução:**
```bash
# Adicionar usuário ao grupo dialout
sudo usermod -a -G dialout $USER

# Fazer logout e login novamente
# ou
sudo reboot
```

---

## 📊 Dados NMEA Explicados

### $GPGGA - Posição e Qualidade do Fix

```
$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47
       ^^^^^^ ^^^^^^^^^ ^ ^^^^^^^^^^ ^ ^^ ^^^ ^^^^^
       |      |         | |          | |  |   |
       |      |         | |          | |  |   └─ Altitude (m)
       |      |         | |          | |  └───── HDOP
       |      |         | |          | └──────── Satélites
       |      |         | |          └────────── Fix quality (0=invalid, 1=GPS, 2=DGPS)
       |      |         | └───────────────────── Longitude E/W
       |      |         └─────────────────────── Latitude N/S
       └──────────────────────────────────────── Hora UTC (12:35:19)
```

**Fix Quality:**
- `0` = Inválido (sem fix)
- `1` = GPS fix (SPS)
- `2` = DGPS fix (mais preciso)

---

### $GPRMC - Dados Mínimos Recomendados

```
$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A
       ^^^^^^ ^ ^^^^^^^^^ ^ ^^^^^^^^^^ ^ ^^^^^ ^^^^^ ^^^^^^
       |      | |         | |          | |     |     |
       |      | |         | |          | |     |     └─ Data (23/03/94)
       |      | |         | |          | |     └─────── Direção (84.4°)
       |      | |         | |          | └───────────── Velocidade (22.4 knots)
       |      | |         | |          └─────────────── Longitude
       |      | |         | └────────────────────────── Latitude
       |      | └──────────────────────────────────────── Status (A=válido, V=inválido)
       └────────────────────────────────────────────────── Hora UTC
```

---

## ✅ Checklist de Verificação

Antes de integrar ao sistema, confirme:

- [ ] GPS conectado corretamente (VCC, GND, TX, RX)
- [ ] Antena GPS conectada ao módulo
- [ ] Porta serial habilitada no Raspberry Pi
- [ ] Script `test_gps.py` detecta o GPS
- [ ] FIX GPS obtido (coordenadas válidas)
- [ ] Coordenadas fazem sentido (sua localização real)
- [ ] Link do Google Maps funciona

---

## 🚀 Próximos Passos

Após teste bem-sucedido:

1. **Criar módulo `gps_manager.py`** similar ao `lidar_manager.py`
2. **Integrar ao detector** para capturar GPS a cada buraco
3. **Salvar no banco** latitude, longitude, altitude
4. **Atualizar mapa** com coordenadas GPS reais
5. **Exportar KML/GeoJSON** para Google Earth

---

## 📚 Referências

- [Raspberry Pi Serial Configuration](https://www.raspberrypi.com/documentation/computers/configuration.html#configuring-uarts)
- [NMEA 0183 Protocol](https://www.gpsinformation.org/dale/nmea.htm)
- [NEO-6M Datasheet](https://content.u-blox.com/sites/default/files/products/documents/NEO-6_DataSheet_%28GPS.G6-HW-09005%29.pdf)

---

**Autor:** Sistema Suple360 v2  
**Data:** Janeiro 2026  
**Branch:** `gps`
