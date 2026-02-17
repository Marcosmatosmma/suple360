"""
Rotas de detecções (histórico, estatísticas, imagens)
"""
from flask import Blueprint, jsonify, send_file
import os

detections_bp = Blueprint('detections', __name__)

_db_manager = None

def init_detections_routes(db_manager):
    """Inicializa rotas com dependências"""
    global _db_manager
    _db_manager = db_manager

@detections_bp.route('/api/detections/recent')
def get_recent_detections():
    """Retorna as detecções mais recentes do banco"""
    detections = _db_manager.get_recent(limit=20)
    return jsonify({"detections": detections, "total": len(detections)})

@detections_bp.route('/api/detections/stats')
def get_detection_stats():
    """Retorna estatísticas gerais"""
    stats = _db_manager.get_stats()
    return jsonify(stats)

@detections_bp.route('/api/detections/<int:detection_id>')
def get_detection(detection_id):
    """Retorna detalhes de uma detecção específica"""
    det = _db_manager.get_by_id(detection_id)
    if det:
        return jsonify(det)
    return jsonify({"error": "Detecção não encontrada"}), 404

@detections_bp.route('/api/clear-history', methods=['POST'])
def clear_history():
    """Limpa todo o histórico de detecções e imagens"""
    try:
        db_file = '/home/suple/Desktop/suple360v2/deteccoes/detections.db'
        if os.path.exists(db_file):
            os.remove(db_file)
            print("[INFO] Banco de dados deletado")
        
        deteccoes_dir = '/home/suple/Desktop/suple360v2/deteccoes'
        if os.path.exists(deteccoes_dir):
            for file in os.listdir(deteccoes_dir):
                if file.endswith('.jpg'):
                    file_path = os.path.join(deteccoes_dir, file)
                    os.remove(file_path)
                    print(f"[INFO] Imagem deletada: {file}")
        
        _db_manager._init_db()
        print("[INFO] Histórico completamente limpo e banco reinicializado")
        
        return jsonify({"success": True, "message": "Histórico limpo com sucesso"})
    except Exception as e:
        print(f"[ERRO] Ao limpar histórico: {str(e)}")
        return jsonify({"success": False, "error": str(e)}), 500

@detections_bp.route('/api/db-info', methods=['GET'])
def db_info():
    """Retorna informações sobre o banco de dados"""
    try:
        stats = _db_manager.get_stats()
        db_path = '/home/suple/Desktop/suple360v2/deteccoes/detections.db'
        db_exists = os.path.exists(db_path)
        db_size = os.path.getsize(db_path) if db_exists else 0
        
        return jsonify({
            "success": True,
            "db_exists": db_exists,
            "db_size_bytes": db_size,
            "total_detections": stats.get('total_detections', 0),
            "total_potholes": stats.get('total_potholes', 0)
        })
    except Exception as e:
        print(f"[ERRO] Ao obter info do DB: {str(e)}")
        return jsonify({"success": False, "error": str(e)}), 500

@detections_bp.route('/deteccoes/<path:filename>')
def serve_detection_image(filename):
    """Serve imagens de detecção"""
    deteccoes_dir = '/home/suple/Desktop/suple360v2/deteccoes'
    filepath = os.path.join(deteccoes_dir, filename)
    
    if os.path.exists(filepath) and os.path.isfile(filepath):
        return send_file(filepath, mimetype='image/jpeg')
    
    print(f"[ERRO] Imagem não encontrada: {filepath}")
    return jsonify({"error": f"Imagem não encontrada: {filename}"}), 404
