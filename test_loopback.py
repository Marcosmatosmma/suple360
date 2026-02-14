#!/usr/bin/env python3
"""Teste de loopback GPIO 14 → GPIO 15"""
import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

print("="*70)
print("🔄 TESTE DE LOOPBACK - GPIO 14 → GPIO 15")
print("="*70)
print()
print("⚠️  IMPORTANTE: Conecte um jumper do pino 8 ao pino 10!")
print("    (GPIO 14 → GPIO 15)")
print()
input("Pressione ENTER quando conectar o jumper...")
print()

GPIO.setup(14, GPIO.OUT)
GPIO.setup(15, GPIO.IN)

print("Testando comunicação...")
print("-"*70)

sucesso = 0
falha = 0

for i in range(10):
    # Envia HIGH
    GPIO.output(14, GPIO.HIGH)
    time.sleep(0.05)
    leitura = GPIO.input(15)
    
    if leitura == 1:
        print(f"Teste {i+1}/10: TX=HIGH → RX={leitura} ✅")
        sucesso += 1
    else:
        print(f"Teste {i+1}/10: TX=HIGH → RX={leitura} ❌")
        falha += 1
    
    # Envia LOW
    GPIO.output(14, GPIO.LOW)
    time.sleep(0.05)
    leitura = GPIO.input(15)
    
    if leitura == 0:
        print(f"Teste {i+1}/10: TX=LOW  → RX={leitura} ✅")
        sucesso += 1
    else:
        print(f"Teste {i+1}/10: TX=LOW  → RX={leitura} ❌")
        falha += 1

GPIO.cleanup()

print()
print("="*70)
print("RESULTADO:")
print("="*70)
print(f"Sucessos: {sucesso}/20")
print(f"Falhas:   {falha}/20")
print()

if sucesso == 20:
    print("✅✅✅ PINOS 100% FUNCIONAIS!")
    print()
    print("Conclusão:")
    print("  → Raspberry Pi está PERFEITO")
    print("  → Problema é DEFINITIVAMENTE o módulo GPS")
else:
    print("❌ Alguns testes falharam")
    print()
    print("Verifique:")
    print("  → Jumper está bem conectado nos pinos 8 e 10?")
    print("  → Tente outro jumper")

print("="*70)
