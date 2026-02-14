#!/usr/bin/env python3
"""
Monitor GPS continuamente até obter FIX e exibir Latitude/Longitude
"""

import serial
import time
from datetime import datetime

def converter_coordenada(coord_str, direcao):
    """
    Converte coordenada NMEA para formato decimal
    Exemplo: 2307.1256,N -> 23.118760
    """
    if not coord_str or not direcao:
        return None
    
    try:
        # Formato NMEA: DDMM.MMMM (latitude) ou DDDMM.MMMM (longitude)
        if direcao in ['N', 'S']:
            # Latitude: 2 dígitos para graus
            graus = float(coord_str[:2])
            minutos = float(coord_str[2:])
        else:
            # Longitude: 3 dígitos para graus
            graus = float(coord_str[:3])
            minutos = float(coord_str[3:])
        
        decimal = graus + (minutos / 60.0)
        
        # Ajusta sinal para Sul e Oeste
        if direcao in ['S', 'W']:
            decimal = -decimal
        
        return decimal
    except:
        return None

def monitor_gps():
    porta = '/dev/serial0'
    baudrate = 9600
    
    print("="*70)
    print("MONITOR GPS - AGUARDANDO FIX")
    print("="*70)
    print()
    print("Aguardando sinal GPS... (Pressione Ctrl+C para sair)")
    print("Dica: Coloque o GPS próximo a uma janela ou ao ar livre")
    print()
    print("-"*70)
    
    try:
        ser = serial.Serial(porta, baudrate, timeout=1)
    except Exception as e:
        print(f"❌ Erro ao abrir porta: {e}")
        return
    
    fix_obtido = False
    ultima_atualizacao = time.time()
    contador_sem_fix = 0
    max_sats_visto = 0
    
    try:
        while True:
            if ser.in_waiting > 0:
                try:
                    line = ser.readline().decode('ascii', errors='ignore').strip()
                    
                    if not line.startswith('$'):
                        continue
                    
                    # Mensagem GGA - contém posição e qualidade
                    if 'GNGGA' in line or 'GPGGA' in line:
                        parts = line.split(',')
                        
                        if len(parts) < 10:
                            continue
                        
                        timestamp = parts[1]
                        latitude = parts[2]
                        lat_dir = parts[3]
                        longitude = parts[4]
                        lon_dir = parts[5]
                        quality = parts[6]
                        num_sats = parts[7]
                        hdop = parts[8] if parts[8] else "?"
                        altitude = parts[9] if parts[9] else "?"
                        
                        # Converte para decimal
                        lat_decimal = converter_coordenada(latitude, lat_dir)
                        lon_decimal = converter_coordenada(longitude, lon_dir)
                        
                        # Atualiza display
                        agora = datetime.now().strftime("%H:%M:%S")
                        
                        if quality != '0' and lat_decimal and lon_decimal:
                            # TEM FIX!
                            if not fix_obtido:
                                print("\n" + "="*70)
                                print("🎉 FIX OBTIDO! 🎉")
                                print("="*70)
                                fix_obtido = True
                            
                            print(f"\n[{agora}] ✅ GPS FIX ATIVO")
                            print(f"  📍 Latitude:  {lat_decimal:.6f}° {lat_dir}")
                            print(f"  📍 Longitude: {lon_decimal:.6f}° {lon_dir}")
                            print(f"  🛰️  Satélites: {num_sats}")
                            print(f"  📏 Altitude:  {altitude} m")
                            print(f"  📊 HDOP:      {hdop}")
                            print(f"  🔗 Google Maps: https://www.google.com/maps?q={lat_decimal},{lon_decimal}")
                            
                        else:
                            # Sem FIX ainda
                            contador_sem_fix += 1
                            if time.time() - ultima_atualizacao > 3:
                                try:
                                    sats = int(num_sats) if num_sats else 0
                                    if sats > max_sats_visto:
                                        max_sats_visto = sats
                                except:
                                    sats = 0
                                
                                print(f"[{agora}] ⏳ Aguardando FIX... (Satélites: {num_sats}, Máx: {max_sats_visto})")
                                ultima_atualizacao = time.time()
                    
                    # Mensagem GSV - satélites visíveis
                    elif 'GPGSV' in line:
                        parts = line.split(',')
                        if len(parts) > 3:
                            try:
                                total_sats = int(parts[3])
                                if total_sats > max_sats_visto:
                                    max_sats_visto = total_sats
                            except:
                                pass
                
                except Exception as e:
                    pass
            
            time.sleep(0.1)
    
    except KeyboardInterrupt:
        print("\n\n" + "="*70)
        print("Monitor GPS encerrado pelo usuário")
        print("="*70)
        if fix_obtido:
            print("✅ FIX foi obtido durante a sessão")
        else:
            print(f"⚠️  FIX não foi obtido (máximo de {max_sats_visto} satélites vistos)")
            print("\nDicas:")
            print("• Certifique-se que a antena GPS está conectada")
            print("• Coloque o GPS com visão clara do céu")
            print("• Aguarde 2-5 minutos em local aberto")
    finally:
        ser.close()
        print("Porta serial fechada.")

if __name__ == "__main__":
    monitor_gps()
