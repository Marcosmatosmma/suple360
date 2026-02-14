#!/usr/bin/env python3
"""
Diagnóstico completo - comparação de dados GPS
Verifica se o GPS está realmente recebendo sinal dos satélites
"""

import serial
import time

def diagnostico_completo():
    porta = '/dev/serial0'
    baudrate = 9600
    
    print("="*70)
    print("DIAGNÓSTICO DETALHADO DO GPS")
    print("="*70)
    print()
    
    try:
        ser = serial.Serial(porta, baudrate, timeout=1)
        print(f"✅ Porta {porta} aberta com sucesso\n")
    except Exception as e:
        print(f"❌ Erro ao abrir porta: {e}")
        return
    
    print("Coletando dados por 10 segundos...\n")
    print("-"*70)
    
    start_time = time.time()
    
    # Contadores
    mensagens = {
        'GGA': 0,
        'GSA': 0,
        'GSV': 0,
        'RMC': 0,
        'VTG': 0,
        'ZDA': 0
    }
    
    satelites_visiveis = set()
    max_sats = 0
    tem_fix = False
    
    while time.time() - start_time < 10:
        if ser.in_waiting > 0:
            try:
                line = ser.readline().decode('ascii', errors='ignore').strip()
                
                if not line.startswith('$'):
                    continue
                
                # Identifica tipo de mensagem
                for tipo in mensagens.keys():
                    if tipo in line:
                        mensagens[tipo] += 1
                        break
                
                # Analisa mensagens específicas
                if 'GPGSV' in line or 'GNGSV' in line or 'GLGSV' in line or 'BDGSV' in line:
                    # Mensagem de satélites visíveis
                    parts = line.split(',')
                    if len(parts) > 3:
                        try:
                            num_sats = int(parts[3])
                            if num_sats > max_sats:
                                max_sats = num_sats
                        except:
                            pass
                    print(f"📡 {line}")
                
                elif 'GNGGA' in line or 'GPGGA' in line:
                    parts = line.split(',')
                    if len(parts) > 7:
                        quality = parts[6]
                        sats = parts[7]
                        print(f"🌍 GGA - Quality: {quality}, Sats usados: {sats}")
                        if quality != '0':
                            tem_fix = True
                
                elif 'GNRMC' in line or 'GPRMC' in line:
                    parts = line.split(',')
                    if len(parts) > 2:
                        status = parts[2]
                        print(f"📍 RMC - Status: {status} ({'Válido' if status == 'A' else 'Inválido'})")
                        
            except Exception as e:
                pass
        
        time.sleep(0.1)
    
    ser.close()
    
    print()
    print("="*70)
    print("RESUMO DO DIAGNÓSTICO")
    print("="*70)
    print()
    print(f"Mensagens recebidas:")
    for tipo, count in mensagens.items():
        if count > 0:
            print(f"  {tipo}: {count}")
    print()
    print(f"Satélites máximos detectados: {max_sats}")
    print(f"FIX obtido: {'✅ SIM' if tem_fix else '❌ NÃO'}")
    print()
    
    if max_sats == 0:
        print("⚠️  PROBLEMA CRÍTICO: GPS não está vendo NENHUM satélite!")
        print()
        print("Possíveis causas:")
        print("1. 🔌 Antena GPS desconectada ou com mau contato")
        print("2. ⚡ Alimentação insuficiente (VCC muito baixo)")
        print("3. 🔧 Módulo GPS danificado")
        print("4. 📶 Interferência eletromagnética severa")
        print()
        print("VERIFICAÇÕES URGENTES:")
        print("• Confirme que a antena está FIRMEMENTE conectada")
        print("• Meça a tensão VCC do GPS (deve ser 3.3V ou 5V)")
        print("• Verifique se o LED do GPS está piscando")
        print("• Teste o GPS novamente no ESP8266 para confirmar que funciona")
    elif max_sats > 0 and not tem_fix:
        print(f"⚠️  GPS vê {max_sats} satélites mas não consegue FIX")
        print("Isso pode ser normal em ambientes fechados ou com obstrução.")
        print("Tente colocar o GPS próximo a uma janela ou ao ar livre.")
    else:
        print("✅ GPS funcionando corretamente!")

if __name__ == "__main__":
    diagnostico_completo()
