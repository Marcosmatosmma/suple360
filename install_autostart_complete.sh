#!/bin/bash
# Instalador completo do autostart Suple360
# Configura tanto o .desktop quanto o systemd service

echo "╔══════════════════════════════════════════════════════════╗"
echo "║    INSTALADOR DE AUTOSTART - Suple360 v2               ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

PROJECT_DIR="/home/suple/Desktop/suple360v2"
USER="suple"

# 1. Instalar autostart do desktop (funciona com interface gráfica)
echo "→ Instalando Desktop Autostart..."
mkdir -p ~/.config/autostart

cat > ~/.config/autostart/suple360.desktop << 'EOF'
[Desktop Entry]
Type=Application
Name=Suple 360
Comment=Sistema de detecção de buracos
Exec=/home/suple/Desktop/suple360v2/autostart.sh
Terminal=false
Hidden=false
X-GNOME-Autostart-enabled=true
EOF

chmod +x ~/.config/autostart/suple360.desktop
echo "✓ Desktop autostart instalado em ~/.config/autostart/"

# 2. Copiar arquivo de serviço systemd (backup caso desktop não funcione)
echo ""
echo "→ Instalando Systemd Service (opcional)..."

sudo cp "$PROJECT_DIR/suple360.service" /etc/systemd/system/
sudo systemctl daemon-reload
echo "✓ Serviço systemd instalado"

# 3. Garantir que scripts são executáveis
echo ""
echo "→ Configurando permissões..."
chmod +x "$PROJECT_DIR/autostart.sh"
chmod +x "$PROJECT_DIR/run.sh"
echo "✓ Permissões configuradas"

# 4. Desabilitar screensaver/DPMS
echo ""
echo "→ Desabilitando screensaver..."
if command -v xset > /dev/null; then
    DISPLAY=:0 xset s off 2>/dev/null || true
    DISPLAY=:0 xset -dpms 2>/dev/null || true
    DISPLAY=:0 xset s noblank 2>/dev/null || true
    echo "✓ Screensaver desabilitado"
fi

# 5. Mostrar status
echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║    INSTALAÇÃO CONCLUÍDA                                  ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "✓ Métodos de autostart configurados:"
echo "  1. Desktop Autostart: ~/.config/autostart/suple360.desktop"
echo "  2. Systemd Service:   /etc/systemd/system/suple360.service (desabilitado)"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🚀 PRÓXIMOS PASSOS:"
echo ""
echo "  OPÇÃO 1: Autostart via Desktop (RECOMENDADO)"
echo "  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  1. sudo reboot"
echo "  2. Sistema iniciará automaticamente após login"
echo ""
echo "  OPÇÃO 2: Autostart via Systemd (se opção 1 não funcionar)"
echo "  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  1. sudo systemctl enable suple360.service"
echo "  2. sudo reboot"
echo "  3. Sistema iniciará automaticamente no boot"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🧪 TESTAR ANTES DE REINICIAR:"
echo ""
echo "  ./test_autostart.sh"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📝 LOGS:"
echo "  - Autostart: /tmp/suple360_autostart.log"
echo "  - Sistema:   /tmp/suple360.log"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
