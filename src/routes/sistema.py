"""
Rotas para controle do sistema (fechar navegador, reiniciar, etc)
"""
from flask import Blueprint, request, jsonify
import subprocess
import os

sistema_bp = Blueprint('sistema', __name__)

# Senha de manutenção
SENHA_MANUTENCAO = "999466"

@sistema_bp.route('/api/sistema/fechar-navegador', methods=['POST'])
def fechar_navegador():
    """Fecha o navegador Chromium (requer senha)"""
    try:
        data = request.json
        senha = data.get('senha', '')
        
        # Valida senha
        if senha != SENHA_MANUTENCAO:
            return jsonify({"error": "Senha incorreta"}), 403
        
        # Fecha todos os processos do Chromium
        try:
            subprocess.run(['pkill', '-f', 'chromium'], check=False)
            return jsonify({"success": True, "message": "Navegador fechado"})
        except Exception as e:
            return jsonify({"error": f"Erro ao fechar: {str(e)}"}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@sistema_bp.route('/api/sistema/status', methods=['GET'])
def sistema_status():
    """Retorna status do sistema"""
    try:
        # Verifica se Chromium está rodando
        result = subprocess.run(['pgrep', '-f', 'chromium'], 
                              capture_output=True, text=True)
        chromium_running = len(result.stdout.strip()) > 0
        
        # Verifica se Python está rodando
        result = subprocess.run(['pgrep', '-f', 'python3.*main.py'], 
                              capture_output=True, text=True)
        python_running = len(result.stdout.strip()) > 0
        
        return jsonify({
            "chromium_running": chromium_running,
            "python_running": python_running,
            "uptime": get_uptime()
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def get_uptime():
    """Retorna uptime do sistema"""
    try:
        with open('/proc/uptime', 'r') as f:
            uptime_seconds = float(f.readline().split()[0])
            hours = int(uptime_seconds // 3600)
            minutes = int((uptime_seconds % 3600) // 60)
            return f"{hours}h {minutes}min"
    except:
        return "Desconhecido"
