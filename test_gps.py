#!/usr/bin/env python3
"""
Script de teste para módulo GPS GY-GPSMU2 (NEO-6M/7M/8M)
Testa conexão serial e leitura de dados NMEA

Conexões típicas:
- VCC  → 3.3V ou 5V
- GND  → GND
- TX   → GPIO 15 (RX do Pi)
- RX   → GPIO 14 (TX do Pi)

Portas comuns: /dev/ttyAMA0, /dev/ttyS0, /dev/serial0
"""

import serial
import time
import sys

def test_gps_connection():
    """Testa conexão com módulo GPS"""
    
    print("="*70)
    print("TESTE DE MÓDULO GPS GY-GPSMU2")
    print("="*70)
    print()
    
    # Portas comuns no Raspberry Pi
    portas_possiveis = [
        '/dev/ttyAMA0',   # Porta serial padrão (Pi 3/4)
        '/dev/ttyS0',     # Porta serial mini UART
        '/dev/serial0',   # Link simbólico para porta serial principal
        '/dev/ttyUSB0',   # Se usando adaptador USB
    ]
    
    print("🔍 Testando portas seriais disponíveis...")
    print()
    
    gps_port = None
    gps_serial = None
    
    # Tenta encontrar a porta do GPS
    for porta in portas_possiveis:
        try:
            print(f"   Testando: {porta}...", end=" ")
            ser = serial.Serial(
                port=porta,
                baudrate=9600,
                timeout=1,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                bytesize=serial.EIGHTBITS
            )
            
            # Lê algumas linhas para verificar se há dados NMEA
            tentativas = 0
            dados_validos = False
            
            while tentativas < 5 and not dados_validos:
                linha = ser.readline()
                if linha.startswith(b'$GP') or linha.startswith(b'$GN'):
                    dados_validos = True
                    gps_port = porta
                    gps_serial = ser
                    print("✅ GPS ENCONTRADO!")
                    break
                tentativas += 1
            
            if not dados_validos:
                ser.close()
                print("❌ Sem dados GPS")
            else:
                break
                
        except serial.SerialException as e:
            print(f"❌ Porta não disponível")
        except Exception as e:
            print(f"❌ Erro: {e}")
    
    if not gps_serial:
        print()
        print("="*70)
        print("❌ GPS NÃO ENCONTRADO")
        print("="*70)
        print()
        print("Verifique:")
        print("  1. Conexões físicas:")
        print("     - VCC → 3.3V ou 5V")
        print("     - GND → GND")
        print("     - TX (GPS) → RX (Pi GPIO 15)")
        print("     - RX (GPS) → TX (Pi GPIO 14)")
        print()
        print("  2. Serial habilitada:")
        print("     sudo raspi-config")
        print("     → Interface Options → Serial Port")
        print("     → Login shell: NO")
        print("     → Serial port hardware: YES")
        print()
        print("  3. Antena GPS conectada")
        print("  4. GPS com visão do céu (espere 1-2 min para fix)")
        return False
    
    print()
    print("="*70)
    print(f"✅ GPS CONECTADO NA PORTA: {gps_port}")
    print("="*70)
    print()
    
    # Lê e exibe dados NMEA em tempo real
    print("📡 Lendo dados NMEA... (pressione Ctrl+C para sair)")
    print()
    print("Legenda:")
    print("  $GPGGA - Posição e fix")
    print("  $GPGSA - Satélites ativos")
    print("  $GPGSV - Satélites visíveis")
    print("  $GPRMC - Dados recomendados mínimos")
    print()
    print("-"*70)
    
    fix_obtido = False
    lat = None
    lon = None
    alt = None
    satelites = 0
    
    contador_linhas = 0
    start_time = time.time()
    
    try:
        while True:
            linha = gps_serial.readline()
            
            if not linha:
                continue
            
            try:
                linha_str = linha.decode('ascii', errors='ignore').strip()
            except:
                continue
            
            if not linha_str.startswith('$'):
                continue
            
            contador_linhas += 1
            tempo_decorrido = int(time.time() - start_time)
            
            # Exibe linha completa
            print(f"[{tempo_decorrido:3d}s] {linha_str}")
            
            # Parse de dados importantes
            partes = linha_str.split(',')
            
            # $GPGGA - Dados de posição
            if linha_str.startswith('$GPGGA') or linha_str.startswith('$GNGGA'):
                try:
                    if len(partes) > 9:
                        # Fix quality (0=invalid, 1=GPS, 2=DGPS)
                        fix_quality = partes[6] if len(partes) > 6 else '0'
                        satelites = partes[7] if len(partes) > 7 else '0'
                        
                        if fix_quality != '0':
                            if not fix_obtido:
                                print()
                                print("🎯 FIX GPS OBTIDO!")
                                print("-"*70)
                                fix_obtido = True
                            
                            # Latitude
                            lat_raw = partes[2]
                            lat_dir = partes[3]
                            if lat_raw:
                                lat_deg = float(lat_raw[:2])
                                lat_min = float(lat_raw[2:])
                                lat = lat_deg + (lat_min / 60.0)
                                if lat_dir == 'S':
                                    lat = -lat
                            
                            # Longitude
                            lon_raw = partes[4]
                            lon_dir = partes[5]
                            if lon_raw:
                                lon_deg = float(lon_raw[:3])
                                lon_min = float(lon_raw[3:])
                                lon = lon_deg + (lon_min / 60.0)
                                if lon_dir == 'W':
                                    lon = -lon
                            
                            # Altitude
                            alt = partes[9] if len(partes) > 9 else None
                            
                            print()
                            print(f"📍 Posição Atual:")
                            print(f"   Latitude:  {lat:.6f}°")
                            print(f"   Longitude: {lon:.6f}°")
                            print(f"   Altitude:  {alt}m")
                            print(f"   Satélites: {satelites}")
                            print(f"   Google Maps: https://www.google.com/maps?q={lat},{lon}")
                            print("-"*70)
                
                except (ValueError, IndexError) as e:
                    pass
            
            # A cada 20 linhas, mostra resumo
            if contador_linhas % 20 == 0:
                print()
                if fix_obtido:
                    print(f"✅ Status: FIX OBTIDO | Satélites: {satelites} | Linhas: {contador_linhas}")
                else:
                    print(f"⏳ Status: AGUARDANDO FIX... | Linhas: {contador_linhas} | Tempo: {tempo_decorrido}s")
                    print("   (Coloque GPS próximo a janela/área externa)")
                print()
    
    except KeyboardInterrupt:
        print()
        print()
        print("="*70)
        print("RESUMO DO TESTE")
        print("="*70)
        print(f"Porta:         {gps_port}")
        print(f"Linhas NMEA:   {contador_linhas}")
        print(f"Tempo total:   {tempo_decorrido}s")
        
        if fix_obtido:
            print(f"Status:        ✅ FIX OBTIDO")
            print(f"Última posição:")
            print(f"  Lat: {lat:.6f}°")
            print(f"  Lon: {lon:.6f}°")
            print(f"  Alt: {alt}m")
            print(f"  Sats: {satelites}")
            print()
            print("✅ GPS FUNCIONANDO CORRETAMENTE!")
        else:
            print(f"Status:        ⚠️  SEM FIX")
            print()
            print("Dicas:")
            print("  - Espere 1-5 minutos em área externa")
            print("  - Certifique antena conectada")
            print("  - Verifique visão do céu")
        
        print("="*70)
    
    finally:
        if gps_serial:
            gps_serial.close()
            print()
            print("🔌 Porta serial fechada")

def verificar_porta_serial_habilitada():
    """Verifica se porta serial está habilitada no Raspberry Pi"""
    import os
    
    # Verifica se serial está disponível
    if not (os.path.exists('/dev/ttyAMA0') or 
            os.path.exists('/dev/ttyS0') or 
            os.path.exists('/dev/serial0')):
        print()
        print("⚠️  AVISO: Porta serial pode não estar habilitada")
        print()
        print("Para habilitar:")
        print("  1. sudo raspi-config")
        print("  2. Interface Options → Serial Port")
        print("  3. Login shell via serial: NO")
        print("  4. Serial port hardware enabled: YES")
        print("  5. Reinicie o Raspberry Pi")
        print()

if __name__ == "__main__":
    print()
    verificar_porta_serial_habilitada()
    
    try:
        test_gps_connection()
    except Exception as e:
        print()
        print(f"❌ Erro inesperado: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
