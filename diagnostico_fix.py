#!/usr/bin/env python3
"""
Diagnóstico avançado - Por que GPS vê satélites mas não consegue FIX?
"""

import serial
import time

def diagnostico_fix():
    porta = '/dev/serial0'
    baudrate = 9600
    
    print("="*70)
    print("DIAGNÓSTICO: GPS VÊ SATÉLITES MAS NÃO CONSEGUE FIX")
    print("="*70)
    print()
    
    try:
        ser = serial.Serial(porta, baudrate, timeout=1)
    except Exception as e:
        print(f"❌ Erro: {e}")
        return
    
    print("Analisando mensagens GSA (DOP e satélites ativos)...\n")
    
    start_time = time.time()
    gsv_sats = []
    gsa_sats = []
    gga_info = {}
    
    while time.time() - start_time < 15:
        if ser.in_waiting > 0:
            try:
                line = ser.readline().decode('ascii', errors='ignore').strip()
                
                if not line.startswith('$'):
                    continue
                
                # GSV - Satélites visíveis
                if 'GPGSV' in line:
                    parts = line.split(',')
                    if len(parts) > 7:
                        # Extrai IDs e SNR dos satélites
                        for i in range(4, min(len(parts)-1, 20), 4):
                            if i < len(parts) and parts[i]:
                                sat_id = parts[i]
                                snr = parts[i+3] if (i+3) < len(parts) else ""
                                if sat_id and sat_id not in [s[0] for s in gsv_sats]:
                                    gsv_sats.append((sat_id, snr))
                
                # GSA - Satélites usados para FIX
                elif 'GPGSA' in line or 'GNGSA' in line:
                    parts = line.split(',')
                    print(f"📡 GSA: {line}")
                    if len(parts) > 3:
                        mode = parts[1]  # A=Auto, M=Manual
                        fix_type = parts[2]  # 1=No fix, 2=2D, 3=3D
                        print(f"   Modo: {mode}, Tipo FIX: {fix_type} (1=Sem FIX, 2=2D, 3=3D)")
                        
                        # Satélites usados (posições 3-14)
                        sats_usados = [parts[i] for i in range(3, 15) if i < len(parts) and parts[i]]
                        if sats_usados:
                            print(f"   Satélites usados: {', '.join(sats_usados)}")
                            gsa_sats.extend(sats_usados)
                        else:
                            print(f"   ⚠️  NENHUM satélite sendo usado!")
                        
                        # DOP values
                        if len(parts) > 17:
                            pdop = parts[15] if parts[15] else "?"
                            hdop = parts[16] if parts[16] else "?"
                            vdop = parts[17].split('*')[0] if parts[17] else "?"
                            print(f"   PDOP: {pdop}, HDOP: {hdop}, VDOP: {vdop}")
                    print()
                
                # GGA - Qualidade do FIX
                elif 'GNGGA' in line or 'GPGGA' in line:
                    parts = line.split(',')
                    if len(parts) > 8:
                        quality = parts[6]
                        num_sats = parts[7]
                        hdop = parts[8]
                        print(f"🌍 GGA: Quality={quality}, Sats={num_sats}, HDOP={hdop}")
                        gga_info = {'quality': quality, 'sats': num_sats, 'hdop': hdop}
                
            except Exception as e:
                pass
        
        time.sleep(0.1)
    
    ser.close()
    
    print("\n" + "="*70)
    print("ANÁLISE FINAL")
    print("="*70)
    print()
    print(f"Satélites VISÍVEIS (GSV): {len(gsv_sats)}")
    if gsv_sats:
        print("  IDs e SNR:")
        for sat_id, snr in gsv_sats[:10]:
            snr_str = f"{snr} dB" if snr else "sem sinal"
            print(f"    Sat {sat_id}: {snr_str}")
    
    print()
    print(f"Satélites USADOS (GSA): {len(set(gsa_sats))}")
    if gsa_sats:
        print(f"  IDs: {', '.join(set(gsa_sats))}")
    
    print()
    print("POSSÍVEIS CAUSAS:")
    print()
    
    if len(gsv_sats) > 4 and len(set(gsa_sats)) == 0:
        print("❌ PROBLEMA CRÍTICO: GPS vê satélites mas não usa NENHUM!")
        print()
        print("Causas mais prováveis:")
        print()
        print("1. 🔋 ALIMENTAÇÃO INSUFICIENTE")
        print("   O Raspberry Pi 5 pode não estar fornecendo corrente suficiente")
        print("   Solução: Use alimentação externa 5V para o GPS")
        print()
        print("2. ⚡ INTERFERÊNCIA ELETROMAGNÉTICA")
        print("   O Raspberry Pi 5 gera mais interferência que o ESP8266")
        print("   Solução: Afaste o módulo GPS do Raspberry Pi com cabos mais longos")
        print()
        print("3. 🔌 PROBLEMA NO PINO RX (GPIO 15)")
        print("   O GPS envia dados (TX funciona) mas não recebe comandos (RX)")
        print("   Solução: Verifique conexão GPS RX -> Pi TX (GPIO 14, pino 8)")
        print()
        print("4. 📡 ANTENA COM MAU CONTATO")
        print("   Reconecte firmemente a antena GPS")
        print()
        print("TESTE RECOMENDADO:")
        print("• Conecte o GPS VCC a uma fonte externa de 5V")
        print("• Ou use um cabo USB com alimentação separada")
    
    elif len(gsv_sats) < 4:
        print("⚠️  Poucos satélites visíveis (precisa de pelo menos 4)")
        print("   Melhore a posição da antena")

if __name__ == "__main__":
    diagnostico_fix()
