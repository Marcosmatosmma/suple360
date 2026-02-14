import serial
import time
import sys

def teste_gps():
    porta = '/dev/serial0'  # Geralmente ligado aos pinos GPIO 14 (TX) e 15 (RX - Pino 10)
    baudrate = 9600        # Baudrate padrão para a maioria dos módulos GPS
    
    print(f"Iniciando teste de GPS na porta {porta} (Baudrate: {baudrate})")
    print("Nota: O pino físico 10 do Raspberry Pi é o GPIO 15 (RX - Recebimento de dados).")
    print("      Certifique-se que o pino TX do seu módulo GPS está ligado no pino 10 do Raspberry Pi.")
    print("Pressione Ctrl+C para encerrar.")
    print("-" * 50)

    try:
        ser = serial.Serial(porta, baudrate, timeout=1)
    except serial.SerialException as e:
        print(f"Erro ao abrir a porta serial: {e}")
        print("Verifique se 'serial0' existe e se você tem permissão (o usuário deve estar no grupo 'dialout').")
        return

    try:
        start_time = time.time()
        while True:
            if ser.in_waiting > 0:
                try:
                    line = ser.readline()
                    # Tenta decodificar ignorando erros de bytes estranhos
                    line_str = line.decode('ascii', errors='ignore').strip()
                    
                    # Filtra apenas linhas que parecem NMEA (começam com $)
                    if line_str.startswith('$'):
                        print(f"✅ {line_str}")
                        
                        # Análise rápida para o usuário
                        if "GNGGA" in line_str or "GPGGA" in line_str:
                            parts = line_str.split(',')
                            if len(parts) > 6:
                                qual = parts[6]
                                sats = parts[7] if len(parts) > 7 else "?"
                                if qual == '0':
                                    print(f"   (Sem sinal de satélite ainda. Satélites visíveis: {sats})")
                                else:
                                    print(f"   (FIX OK! Satélites: {sats})")
                                    
                except Exception:
                    pass
            
            time.sleep(0.1)
            
            # Se passar 10 segundos sem dados, avisa
            if time.time() - start_time > 10 and ser.in_waiting == 0:
                 print(".", end="", flush=True) # Indicador de vida se não tiver dados
                 
    except KeyboardInterrupt:
        print("\nTeste encerrado pelo usuário.")
    finally:
        ser.close()
        print("Porta serial fechada.")

if __name__ == "__main__":
    teste_gps()
