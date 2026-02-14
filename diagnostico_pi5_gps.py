#!/usr/bin/env python3
"""
Diagnóstico específico para GPS no Raspberry Pi 5
O Pi 5 tem diferenças importantes na UART comparado aos modelos anteriores
"""

import os
import subprocess

print("="*70)
print("DIAGNÓSTICO GPS - RASPBERRY PI 5")
print("="*70)
print()

# 1. Verificar modelo do Raspberry Pi
print("1️⃣  MODELO DO RASPBERRY PI:")
print("-"*70)
try:
    model = subprocess.check_output("cat /proc/device-tree/model", shell=True).decode().strip()
    print(f"   {model}")
    if "Raspberry Pi 5" not in model:
        print("   ⚠️  ATENÇÃO: Este não parece ser um Raspberry Pi 5!")
except:
    print("   ❌ Não foi possível determinar o modelo")
print()

# 2. Verificar portas seriais disponíveis
print("2️⃣  PORTAS SERIAIS DISPONÍVEIS:")
print("-"*70)
os.system("ls -la /dev/tty* 2>/dev/null | grep -E 'ttyAMA|ttyS|serial'")
print()

# 3. Verificar configuração UART no config.txt
print("3️⃣  CONFIGURAÇÃO UART (config.txt):")
print("-"*70)
config_files = ["/boot/firmware/config.txt", "/boot/config.txt"]
for config_file in config_files:
    if os.path.exists(config_file):
        print(f"   Arquivo: {config_file}")
        os.system(f"grep -E 'uart|serial|dtoverlay.*uart' {config_file} 2>/dev/null || echo '   (sem configurações UART)'")
        print()
        break

# 4. IMPORTANTE: No Pi 5, a UART padrão mudou
print("4️⃣  INFORMAÇÕES IMPORTANTES PARA RASPBERRY PI 5:")
print("-"*70)
print("""
   No Raspberry Pi 5, há mudanças importantes:
   
   • A UART0 (ttyAMA0) agora está dedicada ao Bluetooth por padrão
   • Para usar GPIO 14/15 (pinos 8/10), você precisa usar ttyAMA10
   • Ou desabilitar o Bluetooth e liberar a ttyAMA0
   
   SOLUÇÕES:
   
   A) Usar ttyAMA10 (recomendado):
      Adicione ao /boot/firmware/config.txt:
      dtoverlay=uart0-pi5
      
   B) Desabilitar Bluetooth e usar ttyAMA0:
      Adicione ao /boot/firmware/config.txt:
      dtoverlay=disable-bt
      enable_uart=1
""")
print()

# 5. Verificar se ttyAMA10 existe
print("5️⃣  VERIFICAÇÃO DA PORTA ttyAMA10 (específica do Pi 5):")
print("-"*70)
if os.path.exists("/dev/ttyAMA10"):
    print("   ✅ /dev/ttyAMA10 existe!")
    os.system("ls -la /dev/ttyAMA10")
else:
    print("   ❌ /dev/ttyAMA10 NÃO existe")
    print("   → Você precisa adicionar 'dtoverlay=uart0-pi5' ao config.txt")
print()

# 6. Verificar grupos do usuário
print("6️⃣  GRUPOS DO USUÁRIO:")
print("-"*70)
os.system("groups")
print()

# 7. Testar leitura rápida
print("7️⃣  TESTE RÁPIDO DE LEITURA:")
print("-"*70)
portas_teste = ['/dev/ttyAMA10', '/dev/ttyAMA0', '/dev/serial0']
for porta in portas_teste:
    if os.path.exists(porta):
        print(f"   Testando {porta}...")
        result = os.system(f"timeout 2 cat {porta} 2>&1 | head -2")
        print()

print("="*70)
print("PRÓXIMOS PASSOS:")
print("="*70)
print("""
1. Edite o arquivo de configuração:
   sudo nano /boot/firmware/config.txt
   
2. Adicione no final do arquivo:
   dtoverlay=uart0-pi5
   enable_uart=1
   
3. Reinicie o Raspberry Pi:
   sudo reboot
   
4. Após reiniciar, a porta /dev/ttyAMA10 estará disponível
   
5. Use essa porta no seu código Python:
   serial.Serial('/dev/ttyAMA10', 9600)
""")
