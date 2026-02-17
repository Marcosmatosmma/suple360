"""
Rotas do GPS (configuração e status)
"""
from flask import Blueprint, render_template, jsonify, request
import json
import os
import time

gps_bp = Blueprint('gps', __name__)

_gps_manager = None

def init_gps_routes(gps_manager):
    """Inicializa rotas com dependências"""
    global _gps_manager
    _gps_manager = gps_manager

@gps_bp.route('/gps_config')
def gps_config_page():
    """Página de configuração do GPS"""
    return render_template('gps_config.html')

@gps_bp.route('/api/gps/config', methods=['GET', 'POST'])
def gps_config():
    """Gerencia configuração do GPS"""
    config_file = '/home/suple/Desktop/suple360v2/gps_config.json'
    
    if request.method == 'GET':
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    config = json.load(f)
                return jsonify(config)
            else:
                return jsonify({"ip": "192.168.4.1", "port": 80, "endpoint": "/gettelemetria"})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    elif request.method == 'POST':
        try:
            data = request.json
            ip = data.get('ip', '192.168.4.1')
            port = data.get('port', 80)
            endpoint = data.get('endpoint', '/gettelemetria')
            
            config = {"ip": ip, "port": port, "endpoint": endpoint}
            
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            # GPS NEO-6M usa porta serial, não precisa reconfigurar
            
            return jsonify({"success": True, "message": "Configuração salva"})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

@gps_bp.route('/api/gps/status')
def gps_status():
    """Retorna status do GPS"""
    if not _gps_manager:
        return jsonify({"connected": False, "error": "GPS não configurado"})
    
    coords = _gps_manager.get_coordinates()
    
    return jsonify({
        "connected": coords is not None,
        "lat": coords.get("lat") if coords else None,
        "lng": coords.get("lng") if coords else None,
        "sats": coords.get("sats") if coords else 0,
        "hdop": coords.get("hdop") if coords else None,
        "speed": coords.get("speed") if coords else 0.0,
        "altitude": coords.get("altitude") if coords else None,
        "last_update": time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(_gps_manager.last_update)) if _gps_manager.last_update else None
    })

@gps_bp.route('/api/gps/test', methods=['POST'])
def gps_test():
    """Testa conexão com GPS"""
    try:
        data = request.json
        ip = data.get('ip', '192.168.4.1')
        port = data.get('port', 80)
        endpoint = data.get('endpoint', '/gettelemetria')
        
        import requests
        url = f"http://{ip}:{port}{endpoint}"
        response = requests.get(url, timeout=3)
        
        if response.status_code == 200:
            coords = response.json()
            lat = coords.get('lat')
            lng = coords.get('lng') or coords.get('lon')
            
            return jsonify({
                "success": True,
                "lat": lat,
                "lng": lng
            })
        else:
            return jsonify({"success": False, "error": f"Status code: {response.status_code}"})
            
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})
