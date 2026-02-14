#!/bin/bash

echo "====================================="
echo "Instalador de Autostart - Suple 360"
echo "====================================="
echo

# Diretório do projeto
PROJECT_DIR="/home/suple/Desktop/suple360v2"

# Torna os scripts executáveis
chmod +x "$PROJECT_DIR/autostart.sh"
chmod +x "$PROJECT_DIR/run.sh"
echo "✓ Scripts tornados executáveis"

# Cria diretório autostart se não existir
mkdir -p ~/.config/autostart
echo "✓ Diretório autostart criado"

# Copia o arquivo .desktop para autostart
cp "$PROJECT_DIR/suple360.desktop" ~/.config/autostart/
echo "✓ Arquivo suple360.desktop copiado para autostart"

# Torna o .desktop executável
chmod +x ~/.config/autostart/suple360.desktop
echo "✓ Arquivo .desktop tornado executável"

echo
echo "====================================="
echo "✅ Autostart instalado com sucesso!"
echo "====================================="
echo
echo "O sistema Suple 360 agora iniciará automaticamente"
echo "quando você ligar o Raspberry Pi."
echo
echo "Configuração:"
echo "  - Script: $PROJECT_DIR/autostart.sh"
echo "  - Usa: $PROJECT_DIR/run.sh"
echo "  - Logs: /tmp/suple360.log"
echo
echo "Para desabilitar:"
echo "  rm ~/.config/autostart/suple360.desktop"
echo
echo "Para testar agora (sem reiniciar):"
echo "  $PROJECT_DIR/autostart.sh"
echo
echo "Para ver logs em tempo real:"
echo "  tail -f /tmp/suple360.log"
echo
