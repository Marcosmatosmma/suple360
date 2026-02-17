# Checklist de Diagnóstico - GPS não liga

## Situação Atual
- ✅ Tensão medida: 5.1V (correto)
- ❌ LED do GPS não acende
- ✅ Dados NMEA sendo recebidos (comunicação serial funciona)
- ❌ GPS vê satélites mas não consegue FIX

## Isso é MUITO ESTRANHO!

Se o GPS não está ligando (LED apagado) mas você está recebendo dados NMEA, há duas possibilidades:

### Possibilidade 1: LED queimado, GPS funcionando
- O LED pode estar queimado
- O GPS está funcionando mas sem indicação visual
- **Teste:** Se recebe dados NMEA, o GPS está ligado

### Possibilidade 2: GPS em modo de baixa energia
- Alguns módulos GPS desligam o LED para economizar energia
- O GPS funciona mas não adquire FIX por falta de energia

### Possibilidade 3: Problema de GND
- **MAIS PROVÁVEL:** GND mal conectado
- Sem GND comum, a tensão está presente mas não há retorno de corrente
- GPS "meio funciona" mas não consegue processar satélites

## Verificações URGENTES

### 1. Verificar GND (CRÍTICO!)

```bash
# Meça continuidade entre:
# - GPS GND
# - Raspberry Pi GND (pino 6, 9, 14, 20, 25, 30, 34 ou 39)
```

**Sintoma de GND ruim:**
- Tensão VCC correta (5.1V) ✅
- LED não acende ❌
- Dados NMEA aparecem mas corrompidos/instáveis ⚠️
- GPS não consegue FIX ❌

### 2. Verificar conexões físicas

```
GPS Module          Raspberry Pi 5          Status
----------          --------------          ------
VCC (vermelho)  →   Pin 2 (5V)             [ ] Conectado firmemente?
GND (preto)     →   Pin 6 (GND)            [ ] Conectado firmemente?
TX  (branco)    →   Pin 10 (GPIO 15 - RX)  [ ] Conectado?
RX  (verde)     →   Pin 8  (GPIO 14 - TX)  [ ] Conectado?
```

### 3. Qual modelo de GPS você tem?

Diferentes modelos têm comportamentos diferentes:
- **NEO-6M**: LED pisca quando tem FIX, apagado sem FIX
- **NEO-7M**: LED sempre aceso quando alimentado
- **GY-GPS6MV2**: LED pisca sempre que alimentado
- **Beitian BN-880**: LED RGB com cores diferentes

**Qual é o seu modelo?**

### 4. Teste de corrente

```bash
# Meça a corrente consumida pelo GPS
# Deve ser: 30-50mA em operação normal
# Se for 0mA: GPS não está recebendo energia (problema de GND)
# Se for >100mA: possível curto-circuito
```

## Ação Imediata Recomendada

1. **Desligue tudo**
2. **Reconecte o GND** com firmeza (use outro pino GND se necessário)
3. **Verifique se não há fios soltos**
4. **Ligue novamente e observe:**
   - LED acende?
   - Qual a corrente consumida?
   - Dados NMEA ainda aparecem?

## Se o LED continuar apagado mas dados NMEA aparecem

Isso significa que:
- O GPS está parcialmente alimentado
- Há problema de GND ou alimentação instável
- O processador GPS funciona mas o receptor de RF não tem energia suficiente
- **Solução:** Usar alimentação externa dedicada para o GPS
