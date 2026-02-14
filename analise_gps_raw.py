
import serial
import binascii
import sys
import time

def analyze_raw_serial(port='/dev/serial0', baudrates=[9600, 4800, 19200, 38400, 57600, 115200]):
    print(f"ANÁLISE DE DADOS RAW GPS - Porta: {port}")
    print("="*60)
    
    try:
        # Check permissions
        test = serial.Serial(port, timeout=0.1)
        test.close()
    except Exception as e:
        print(f"❌ Erro ao abrir porta {port}: {e}")
        return

    for baud in baudrates:
        print(f"\nTESTANDO BAUDRATE: {baud}")
        print("-" * 30)
        
        try:
            ser = serial.Serial(port, baud, timeout=2)
            # Clear buffer
            ser.reset_input_buffer()
            
            # Read 200 bytes or timeout
            start_time = time.time()
            data = b""
            while len(data) < 200 and (time.time() - start_time) < 3.0:
                chunk = ser.read(ser.in_waiting or 1)
                if chunk:
                    data += chunk
            
            ser.close()
            
            if not data:
                print("   ❌ Sem dados recebidos")
                continue
                
            print(f"   ✅ Recebidos {len(data)} bytes")
            print("   Exemplo (ASCII):")
            try:
                # Try to decode as much as possible, replacing errors
                ascii_view = data.decode('ascii', errors='replace')
                # Replace control chars with dot
                safe_ascii = "".join([c if c.isprintable() else '.' for c in ascii_view])
                print(f"      {safe_ascii[:100]}...")
            except:
                pass
                
            print("   Exemplo (HEX):")
            hex_view = binascii.hexlify(data[:50]).decode('ascii')
            # Format hex nicely
            formatted_hex = " ".join([hex_view[i:i+2] for i in range(0, len(hex_view), 2)])
            print(f"      {formatted_hex}")
            
            # Simple heuristic
            if b'$G' in data:
                print("   🌟 DETECTADO PADRÃO NMEA ($G...)")
            elif b'\xb5b' in data: # u-blox binary header
                 print("   🌟 DETECTADO PADRÃO BINÁRIO U-BLOX (0xB5 0x62)")
            else:
                 print("   ⚠️  Dados parecem ruído ou protocolo desconhecido")

        except Exception as e:
            print(f"   ❌ Erro: {e}")

if __name__ == "__main__":
    analyze_raw_serial()
