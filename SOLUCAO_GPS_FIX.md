# GPS Fix Issue - Raspberry Pi 5

## Problema Identificado

✅ **GPS está recebendo dados** (comunicação serial OK)  
✅ **GPS vê 13 satélites** com sinal forte (22-27 dB)  
❌ **GPS usa 0 satélites** para calcular posição  

**Conclusão:** O módulo GPS está com problema de hardware/alimentação, NÃO é problema de software.

## Comparação ESP8266 vs Raspberry Pi 5

| Aspecto | ESP8266 | Raspberry Pi 5 |
|---------|---------|----------------|
| Consumo de corrente | ~80mA | ~3000mA |
| Interferência EMI | Baixa | **Alta** |
| Pino 3.3V corrente | ~500mA | ~500mA |
| Ruído elétrico | Mínimo | **Significativo** |

O Raspberry Pi 5 é muito mais potente e gera **muito mais interferência eletromagnética** que pode afetar o GPS.

## Soluções (em ordem de prioridade)

### 1. 🔋 Alimentação Externa (MAIS PROVÁVEL)

O GPS pode não estar recebendo corrente suficiente do Raspberry Pi.

**Teste:**
```bash
# Meça a tensão no pino VCC do GPS
# Deve ser 3.3V ou 5V estável
```

**Solução:**
- Conecte o GPS VCC a uma fonte externa de 5V
- Mantenha apenas GND, TX, RX conectados ao Raspberry Pi
- **OU** use um hub USB alimentado para fornecer 5V ao GPS

### 2. ⚡ Interferência Eletromagnética

O Raspberry Pi 5 tem processador mais potente que gera interferência.

**Soluções:**
- Use cabos **mais longos** (15-30cm) para afastar o GPS do Pi
- Adicione um **capacitor de 100µF** entre VCC e GND do GPS
- Coloque o módulo GPS em uma **caixa metálica aterrada**
- Teste com o Pi em modo de baixo consumo

### 3. 🔌 Verificar Conexão RX do GPS

O GPS recebe comandos pelo pino RX. Se não estiver conectado, pode não processar satélites.

**Verificação:**
```
GPS Module          Raspberry Pi 5
----------          --------------
VCC        →        Pin 1 (3.3V) ou Pin 2 (5V)
GND        →        Pin 6 (GND)
TX         →        Pin 10 (GPIO 15 - RX) ✅
RX         →        Pin 8  (GPIO 14 - TX) ⚠️ VERIFIQUE ESTE!
```

**Alguns módulos GPS precisam do RX conectado para funcionar corretamente.**

### 4. 📡 Teste com Alimentação USB

**Método mais simples para testar:**

1. Consiga um cabo USB com fios expostos
2. Conecte:
   - USB 5V → GPS VCC
   - USB GND → GPS GND (e também ao GND do Pi)
   - GPS TX → Pi RX (GPIO 15, pino 10)
   - GPS RX → Pi TX (GPIO 14, pino 8)

Isso elimina o problema de alimentação do Pi.

## Teste Rápido de Alimentação

Execute este comando para verificar se há quedas de tensão:

```bash
vcgencmd measure_volts
```

Se mostrar menos de 3.2V, o problema é alimentação insuficiente.

## Próximo Passo Recomendado

**TESTE DEFINITIVO:**

1. Desconecte o GPS VCC do Raspberry Pi
2. Conecte GPS VCC a uma fonte externa de 5V (carregador USB, por exemplo)
3. Mantenha GND comum entre GPS, fonte externa e Raspberry Pi
4. Execute: `python3 monitor_gps.py`

Se funcionar com alimentação externa, **o problema é alimentação insuficiente do Pi**.

## Alternativa: Usar Módulo GPS USB

Se o problema persistir, considere usar um módulo GPS USB que tem:
- Alimentação própria via USB
- Isolamento de interferência
- Funciona como `/dev/ttyUSB0`
