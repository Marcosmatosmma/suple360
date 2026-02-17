"""
Rotas do LIDAR (visualização e API de dados)
"""
from flask import Blueprint, render_template, jsonify

lidar_bp = Blueprint('lidar', __name__)

_lidar_manager = None

def init_lidar_routes(lidar_manager):
    """Inicializa rotas com dependências"""
    global _lidar_manager
    _lidar_manager = lidar_manager

@lidar_bp.route('/lidar')
def lidar_fullscreen():
    """Página LIDAR em tela cheia"""
    return render_template('lidar.html')

@lidar_bp.route('/api/lidar/latest')
def lidar_latest():
    """Retorna leitura agregada do LIDAR por setor"""
    data = _lidar_manager.get_data()
    return jsonify({
        "sectors": data,
        "sector_deg": _lidar_manager.sector_deg,
        "port": _lidar_manager.port,
        "baud": _lidar_manager.baud,
        "available": _lidar_manager.has_lidar and bool(data)
    })

@lidar_bp.route('/api/test-lidar', methods=['GET'])
def test_lidar():
    """Retorna dados atuais do LIDAR para teste de distâncias"""
    data = _lidar_manager.get_data()
    
    if not data:
        return jsonify({"success": False, "error": "LIDAR offline ou sem dados"}), 503
    
    results = []
    for sector_id, measurements in data.items():
        if measurements:
            distances = [m[0] for m in measurements] if isinstance(measurements, list) else [measurements]
            if distances:
                avg_distance = sum(distances) / len(distances)
                min_distance = min(distances)
                max_distance = max(distances)
                results.append({
                    "sector": sector_id,
                    "angle_deg": int(sector_id) * _lidar_manager.sector_deg if str(sector_id).isdigit() else 0,
                    "num_points": len(distances),
                    "avg_distance_m": round(avg_distance, 2),
                    "min_distance_m": round(min_distance, 2),
                    "max_distance_m": round(max_distance, 2)
                })
    
    return jsonify({"success": True, "lidar_test": results, "total_sectors": len(results)})
