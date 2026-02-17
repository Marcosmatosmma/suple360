# Configuração GPS no Raspberry Pi 5

## Problema Identificado

O **Raspberry Pi 5 mudou completamente a arquitetura UART** comparado aos modelos anteriores (Pi 3, Pi 4). 

### Diferenças principais:
- **Pi 3/4**: `/dev/ttyAMA0` ou `/dev/serial0` → GPIO 14/15 (pinos 8/10)
- **Pi 5**: `/dev/ttyAMA0` → Bluetooth (reservado)
- **Pi 5**: GPIO 14/15 → Precisa de configuração especial

## Solução: Configurar UART0 no Pi 5

### Passo 1: Editar o arquivo de configuração

```bash
sudo nano /boot/firmware/config.txt
```

### Passo 2: Adicionar no final do arquivo

```ini
# Habilitar UART para GPS
enable_uart=1
dtoverlay=uart0-pi5
```

**Explicação:**
- `enable_uart=1` - Habilita a UART
- `dtoverlay=uart0-pi5` - Mapeia UART0 para os pinos GPIO 14/15

### Passo 3: Salvar e reiniciar

```bash
sudo reboot
```

### Passo 4: Após reiniciar, verificar

```bash
ls -la /dev/serial0
```

Deve mostrar: `/dev/serial0 -> ttyAMA0`

E agora `/dev/ttyAMA0` estará mapeado para GPIO 14/15!

## Conexões Físicas

```
GPS Module          Raspberry Pi 5
----------          --------------
VCC        →        Pin 1 (3.3V) ou Pin 2 (5V)
GND        →        Pin 6 (GND)
TX         →        Pin 10 (GPIO 15 - RX)
RX         →        Pin 8  (GPIO 14 - TX)
```

## Testar após configuração

Use o script `teste_gps_porta10.py` modificado para usar `/dev/serial0`:

```bash
python3 teste_gps_porta10.py
```

## Alternativa: Desabilitar Bluetooth

Se você não usa Bluetooth, pode desabilitá-lo e liberar a UART0:

```ini
# No /boot/firmware/config.txt
dtoverlay=disable-bt
enable_uart=1
```

Depois:
```bash
sudo systemctl disable hciuart
sudo reboot
```

## Verificação Final

Após a configuração, execute:

```bash
python3 diagnostico_gps.py
```

Deve mostrar dados NMEA válidos em `/dev/ttyAMA0` ou `/dev/serial0`.
