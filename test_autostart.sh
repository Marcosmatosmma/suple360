#!/bin/bash
# Testa o autostart manualmente (simula reinício do sistema)

echo "=========================================="
echo "  TESTE DE AUTOSTART - Suple360 v2"
echo "=========================================="
echo ""

# Para processos existentes
echo "→ Parando processos existentes..."
pkill -f "python3.*main.py" 2>/dev/null
pkill chromium 2>/dev/null
sleep 2

# Limpa logs
echo "→ Limpando logs..."
> /tmp/suple360.log
> /tmp/suple360_autostart.log

echo ""
echo "→ Executando autostart.sh..."
echo ""

# Executa autostart
/home/suple/Desktop/suple360v2/autostart.sh &

echo ""
echo "⏳ Aguardando sistema iniciar (45 segundos)..."
sleep 45

echo ""
echo "=========================================="
echo "  RESULTADOS"
echo "=========================================="
echo ""

# Verifica processo Python
if pgrep -f "python3.*main.py" > /dev/null; then
    echo "✓ Processo Python rodando"
    ps aux | grep "[p]ython3 src/main.py" | awk '{print "  PID: "$2", Mem: "$4"%, CPU: "$3"%"}'
else
    echo "❌ Processo Python NÃO está rodando"
fi

echo ""

# Verifica Chromium
if pgrep chromium > /dev/null; then
    echo "✓ Chromium aberto"
else
    echo "❌ Chromium NÃO está aberto"
fi

echo ""

# Testa servidor
if curl -s http://localhost:5000/api/gps/status > /dev/null 2>&1; then
    echo "✓ Servidor Flask respondendo"
    echo ""
    echo "  Status GPS:"
    curl -s http://localhost:5000/api/gps/status | python3 -m json.tool 2>/dev/null | head -10
else
    echo "❌ Servidor Flask NÃO está respondendo"
fi

echo ""
echo "=========================================="
echo "  LOGS"
echo "=========================================="
echo ""
echo "--- /tmp/suple360_autostart.log ---"
tail -15 /tmp/suple360_autostart.log 2>/dev/null || echo "Log não encontrado"
echo ""
echo "--- /tmp/suple360.log (últimas 20 linhas) ---"
tail -20 /tmp/suple360.log 2>/dev/null | grep -E "✓|⚠|❌|Servidor|Sistema"

echo ""
echo "=========================================="
echo "  Teste concluído!"
echo "=========================================="
