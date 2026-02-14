#!/usr/bin/env python3
"""
Teste GPS no Raspberry Pi 5 usando ttyAMA10
"""

import serial
import time
import sys

def teste_gps_pi5():
    porta = '/dev/ttyAMA10'  # Porta correta para GPIO 14/15 no Pi 5
    baudrate = 9600
    
    print(f"Teste GPS - Raspberry Pi 5")
    print(f"Porta: {porta} (GPIO 14/15 - Pinos 8/10)")
    print(f"Baudrate: {baudrate}")
    print("Pressione Ctrl+C para encerrar.")
    print("-" * 60)

    try:
        ser = serial.Serial(porta, baudrate, timeout=1)
        print(f"✅ Porta {porta} aberta com sucesso!")
        print()
    except serial.SerialException as e:
        print(f"❌ Erro ao abrir a porta: {e}")
        print("\nVerifique:")
        print("1. O usuário está no grupo 'dialout'")
        print("2. Adicione ao /boot/firmware/config.txt:")
        print("   dtoverlay=uart0-pi5")
        print("   enable_uart=1")
        print("3. Reinicie: sudo reboot")
        return

    try:
        dados_recebidos = 0
        start_time = time.time()
        
        while True:
            if ser.in_waiting > 0:
                try:
                    line = ser.readline()
                    line_str = line.decode('ascii', errors='ignore').strip()
                    
                    if line_str.startswith('$'):
                        dados_recebidos += 1
                        print(f"✅ {line_str}")
                        
                        # Análise de sinal GPS
                        if "GNGGA" in line_str or "GPGGA" in line_str:
                            parts = line_str.split(',')
                            if len(parts) > 6:
                                qual = parts[6]
                                sats = parts[7] if len(parts) > 7 else "?"
                                if qual == '0':
                                    print(f"   📡 Sem FIX. Satélites visíveis: {sats}")
                                else:
                                    print(f"   🌍 FIX OK! Satélites: {sats}")
                                    
                except Exception as e:
                    pass
            else:
                # Indicador de atividade
                if dados_recebidos == 0 and (time.time() - start_time) > 5:
                    print(".", end="", flush=True)
            
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n\nTeste encerrado.")
        if dados_recebidos > 0:
            print(f"✅ Total de mensagens NMEA recebidas: {dados_recebidos}")
        else:
            print("❌ Nenhum dado recebido.")
            print("\nVerifique as conexões:")
            print("  GPS TX → Pi RX (GPIO 15, pino físico 10)")
            print("  GPS RX → Pi TX (GPIO 14, pino físico 8)")
            print("  GPS GND → Pi GND")
            print("  GPS VCC → Pi 3.3V ou 5V")
    finally:
        ser.close()
        print("Porta serial fechada.")

if __name__ == "__main__":
    teste_gps_pi5()
