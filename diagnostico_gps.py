#!/usr/bin/env python3
"""
Diagnóstico completo do GPS - testa todas as possibilidades
"""

import os
import sys
import time

print("="*70)
print("DIAGNÓSTICO COMPLETO DO GPS GY-GPSMU2")
print("="*70)
print()

# 1. Verificar portas seriais
print("1️⃣  PORTAS SERIAIS DISPONÍVEIS:")
print("-"*70)
os.system("ls -la /dev/tty* /dev/serial* 2>/dev/null | grep -E 'ttyAMA|ttyS|serial|ttyUSB'")
print()

# 2. Verificar grupos do usuário
print("2️⃣  GRUPOS DO USUÁRIO:")
print("-"*70)
os.system("groups")
print()

# 3. Verificar UART habilitado
print("3️⃣  CONFIGURAÇÃO UART (config.txt):")
print("-"*70)
os.system("grep -E 'uart|serial|bluetooth' /boot/firmware/config.txt 2>/dev/null || grep -E 'uart|serial|bluetooth' /boot/config.txt 2>/dev/null")
print()

# 4. Verificar console serial
print("4️⃣  CONSOLE SERIAL (cmdline.txt):")
print("-"*70)
result = os.popen("cat /boot/firmware/cmdline.txt 2>/dev/null || cat /boot/cmdline.txt 2>/dev/null").read()
if "console=ttyAMA0" in result or "console=serial" in result:
    print("⚠️  PROBLEMA: Console serial ativo na porta!")
    print(result)
else:
    print("✅ Console serial NÃO está usando a porta")
print()

# 5. Testar cada porta com pyserial
print("5️⃣  TESTE DE LEITURA COM PYSERIAL:")
print("-"*70)

try:
    import serial
    print("✅ Biblioteca pyserial instalada")
except ImportError:
    print("❌ pyserial NÃO instalada!")
    print("   Execute: pip3 install pyserial")
    sys.exit(1)

portas = ['/dev/ttyAMA0', '/dev/ttyS0', '/dev/serial0', '/dev/ttyUSB0']
baudrates = [9600, 4800, 38400, 57600, 115200]

for porta in portas:
    if not os.path.exists(porta):
        print(f"   {porta}: ❌ Não existe")
        continue
    
    print(f"\n   Testando {porta}:")
    
    for baud in baudrates:
        try:
            ser = serial.Serial(
                port=porta,
                baudrate=baud,
                timeout=2,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                bytesize=serial.EIGHTBITS
            )
            
            print(f"      Baudrate {baud}... ", end="", flush=True)
            
            # Tenta ler 10 vezes
            dados_recebidos = False
            for _ in range(10):
                linha = ser.readline()
                if linha:
                    # Verifica se é NMEA
                    if b'$GP' in linha or b'$GN' in linha or b'$GL' in linha:
                        print(f"✅ DADOS GPS RECEBIDOS!")
                        print(f"         Dados: {linha.decode('ascii', errors='ignore').strip()[:80]}")
                        dados_recebidos = True
                        break
                    else:
                        print(f"⚠️  Dados (não GPS): {linha[:40]}")
                        dados_recebidos = True
                        break
            
            if not dados_recebidos:
                print("❌ Sem dados")
            
            ser.close()
            
            if dados_recebidos:
                print(f"\n   ✅ GPS ENCONTRADO: {porta} @ {baud} baud")
                break
                
        except serial.SerialException as e:
            print(f"❌ Erro: {e}")
        except Exception as e:
            print(f"❌ Erro: {e}")
    else:
        continue
    break

print()
print("="*70)

# 6. Teste raw com cat
print("6️⃣  TESTE RAW COM CAT (5 segundos):")
print("-"*70)
print("   Executando: timeout 5 cat /dev/ttyAMA0")
os.system("timeout 5 cat /dev/ttyAMA0 2>&1 | head -3 || echo '   ❌ Sem dados recebidos'")

print()
print("="*70)
print("DIAGNÓSTICO CONCLUÍDO")
print("="*70)
print()

print("💡 POSSÍVEIS CAUSAS SE NÃO DETECTOU:")
print()
print("1. GPS não alimentado:")
print("   - Verificar LED no módulo GPS aceso")
print("   - Medir tensão: VCC = 3.3V ou 5V")
print()
print("2. Conexões erradas:")
print("   - GPS TX → Pi RX (GPIO 15, pino 10)")
print("   - GPS RX → Pi TX (GPIO 14, pino 8)")
print("   - Tente INVERTER TX/RX se não funcionar")
print()
print("3. GPS sem FIX ainda:")
print("   - Antena conectada?")
print("   - GPS com visão do céu?")
print("   - Aguarde 1-5 minutos na primeira vez")
print("   - Mesmo sem FIX, deve enviar dados NMEA")
print()
print("4. Baudrate errado:")
print("   - Padrão: 9600 baud")
print("   - Teste outros: 4800, 38400, 115200")
print()
print("5. Porta serial ocupada:")
print("   - Feche outros programas usando serial")
print("   - Reinicie o Raspberry Pi")
