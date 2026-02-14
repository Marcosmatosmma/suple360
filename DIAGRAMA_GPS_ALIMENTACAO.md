# GPS + Raspberry Pi 5 - Diagrama de Conexão com Alimentação Externa

## Problema Identificado

O Raspberry Pi 5 não fornece **corrente suficiente** para o GPS funcionar completamente:
- Processador serial do GPS funciona (transmite dados)
- Receptor RF não funciona (não consegue FIX)
- LED não acende

## Solução: Alimentação Externa

### Diagrama de Conexão

```
┌─────────────────────────┐
│  Carregador USB 5V      │
│  (Celular, 500mA+)      │
└───────┬─────────────────┘
        │
        ├─── Vermelho (5V) ────────┐
        │                          │
        └─── Preto (GND) ──────┐   │
                               │   │
┌──────────────────────────┐  │   │
│   Módulo GPS             │  │   │
│                          │  │   │
│  VCC ←───────────────────┼──┘   │
│  GND ←───────────────────┼──┐   │
│  TX  ─────────────────┐  │  │   │
│  RX  ─────────────┐   │  │  │   │
└───────────────────┼───┼──┘  │   │
                    │   │     │   │
                    │   │     │   │
┌───────────────────┼───┼─────┼───┼─────────┐
│  Raspberry Pi 5   │   │     │   │         │
│                   │   │     │   │         │
│  Pino 8  (TX) ←───┘   │     │   │         │
│  Pino 10 (RX) ←───────┘     │   │         │
│  Pino 6  (GND) ←────────────┘   │         │
│  Pino 2  (5V)  [NÃO USAR] ──────┘         │
│                                            │
└────────────────────────────────────────────┘
```

### Conexões Resumidas

| Componente | Pino/Fio | Conecta em |
|------------|----------|------------|
| **Carregador USB** | 5V (vermelho) | GPS VCC |
| **Carregador USB** | GND (preto) | GPS GND + Pi GND |
| **GPS** | TX | Pi pino 10 (GPIO 15) |
| **GPS** | RX | Pi pino 8 (GPIO 14) |
| **GPS** | VCC | Carregador 5V |
| **GPS** | GND | Carregador GND + Pi pino 6 |

⚠️ **IMPORTANTE:** GND deve ser comum entre GPS, Carregador e Raspberry Pi!

## Como Preparar o Carregador

1. Pegue um carregador USB velho (5V, qualquer amperagem)
2. Corte o cabo USB
3. Descasque os fios:
   - **Vermelho** = 5V
   - **Preto** = GND
   - (Ignore verde e branco - são dados USB)
4. Conecte conforme diagrama acima

## Teste

Após conectar:

```bash
# O LED do GPS deve acender/piscar
python3 monitor_gps.py

# Aguarde 1-3 minutos
# Deve obter FIX e mostrar lat/lng
```

## Por que isso resolve?

- **Raspberry Pi 5:** Consome ~3A, sobra pouco para GPS
- **GPS:** Precisa de 30-50mA estáveis para receptor RF
- **Carregador USB:** Fornece 500mA-2A dedicados ao GPS
- **Resultado:** GPS tem energia suficiente para funcionar completamente
