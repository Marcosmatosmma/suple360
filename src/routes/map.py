"""
Rotas do mapa 2D (visualização e estatísticas)
"""
from flask import Blueprint, render_template, jsonify
import cv2
import base64
import time

map_bp = Blueprint('map', __name__)

_mapper = None

def init_map_routes(mapper):
    """Inicializa rotas com dependências"""
    global _mapper
    _mapper = mapper

@map_bp.route('/map')
def map_view():
    """Página do mapa 2D"""
    return render_template('map.html')

@map_bp.route('/api/map/current')
def get_current_map():
    """Retorna imagem do mapa atual em base64"""
    if not _mapper:
        return jsonify({"error": "Mapper não disponível"}), 503
    
    try:
        mapa_img = _mapper.render()
        _, buffer = cv2.imencode('.png', mapa_img)
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        
        stats = _mapper.get_statistics()
        
        return jsonify({
            "success": True,
            "image": f"data:image/png;base64,{img_base64}",
            "statistics": stats
        })
    except Exception as e:
        print(f"[ERRO] Ao gerar mapa: {str(e)}")
        return jsonify({"error": str(e)}), 500

@map_bp.route('/api/map/statistics')
def get_map_statistics():
    """Retorna estatísticas do mapa"""
    if not _mapper:
        return jsonify({"error": "Mapper não disponível"}), 503
    
    try:
        stats = _mapper.get_statistics()
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@map_bp.route('/api/map/clear', methods=['POST'])
def clear_map():
    """Limpa o mapa"""
    if not _mapper:
        return jsonify({"error": "Mapper não disponível"}), 503
    
    try:
        _mapper.clear()
        return jsonify({"success": True, "message": "Mapa limpo"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@map_bp.route('/api/map/export')
def export_map():
    """Exporta mapa como imagem PNG"""
    if not _mapper:
        return jsonify({"error": "Mapper não disponível"}), 503
    
    try:
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        filename = f"mapa_{timestamp}.png"
        filepath = f"/home/suple/Desktop/suple360v2/deteccoes/{filename}"
        
        _mapper.export_image(filepath)
        
        return jsonify({
            "success": True,
            "filepath": filepath,
            "filename": filename
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
