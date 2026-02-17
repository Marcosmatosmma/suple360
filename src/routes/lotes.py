"""
Rotas para gerenciamento de lotes de detecção
"""
from flask import Blueprint, jsonify, request
import time

lotes_bp = Blueprint('lotes', __name__)

_db_manager = None
_detector = None
_gps_manager = None

def init_lotes_routes(db_manager, detector, gps_manager):
    """Inicializa rotas com dependências"""
    global _db_manager, _detector, _gps_manager
    _db_manager = db_manager
    _detector = detector
    _gps_manager = gps_manager


@lotes_bp.route('/api/lotes', methods=['GET'])
def listar_lotes():
    """Lista todos os lotes"""
    try:
        import sqlite3
        conn = sqlite3.connect(_db_manager.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, nome, status, data_inicio, data_fim, 
                   total_deteccoes, total_km
            FROM lotes
            ORDER BY data_inicio DESC
        ''')
        
        lotes = []
        for row in cursor.fetchall():
            lotes.append({
                'id': row[0],
                'nome': row[1],
                'status': row[2],
                'data_inicio': row[3],
                'data_fim': row[4],
                'total_deteccoes': row[5],
                'total_km': row[6]
            })
        
        conn.close()
        return jsonify({'success': True, 'lotes': lotes})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@lotes_bp.route('/api/lotes/current', methods=['GET'])
def lote_atual():
    """Retorna o lote ativo atual"""
    try:
        import sqlite3
        conn = sqlite3.connect(_db_manager.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, nome, status, data_inicio
            FROM lotes
            WHERE status = 'ativo'
            ORDER BY data_inicio DESC
            LIMIT 1
        ''')
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return jsonify({
                'success': True,
                'lote': {
                    'id': row[0],
                    'nome': row[1],
                    'status': row[2],
                    'data_inicio': row[3]
                }
            })
        else:
            return jsonify({'success': True, 'lote': None})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@lotes_bp.route('/api/lotes/start', methods=['POST'])
def iniciar_lote():
    """Inicia um novo lote de detecção"""
    try:
        import sqlite3
        data = request.json
        nome = data.get('nome', f'Lote {time.strftime("%Y-%m-%d %H:%M")}')
        
        conn = sqlite3.connect(_db_manager.db_path)
        cursor = conn.cursor()
        
        # Finalizar qualquer lote ativo
        cursor.execute('''
            UPDATE lotes 
            SET status = 'finalizado', data_fim = CURRENT_TIMESTAMP
            WHERE status = 'ativo'
        ''')
        
        # Criar novo lote
        cursor.execute('''
            INSERT INTO lotes (nome, status, data_inicio)
            VALUES (?, 'ativo', CURRENT_TIMESTAMP)
        ''', (nome,))
        
        lote_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Ativar detector com o lote
        if _detector:
            _detector.current_lote_id = lote_id
            _detector.lote_ativo = True
        
        return jsonify({
            'success': True,
            'message': f'Lote "{nome}" iniciado',
            'lote_id': lote_id
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@lotes_bp.route('/api/lotes/stop', methods=['POST'])
def parar_lote():
    """Para o lote ativo atual"""
    try:
        import sqlite3
        conn = sqlite3.connect(_db_manager.db_path)
        cursor = conn.cursor()
        
        # Atualizar estatísticas finais
        cursor.execute('''
            UPDATE lotes 
            SET status = 'finalizado',
                data_fim = CURRENT_TIMESTAMP,
                total_deteccoes = (
                    SELECT COUNT(*) FROM detections WHERE lote_id = lotes.id
                )
            WHERE status = 'ativo'
        ''')
        
        conn.commit()
        conn.close()
        
        # Desativar detector
        if _detector:
            _detector.lote_ativo = False
            _detector.current_lote_id = None
        
        return jsonify({
            'success': True,
            'message': 'Lote finalizado'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@lotes_bp.route('/api/lotes/trajectory/<int:lote_id>', methods=['GET'])
def obter_trajetoria(lote_id):
    """Retorna a trajetória de um lote"""
    try:
        import sqlite3
        conn = sqlite3.connect(_db_manager.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT latitude, longitude, velocidade, timestamp
            FROM trajetoria
            WHERE lote_id = ?
            ORDER BY timestamp ASC
        ''', (lote_id,))
        
        pontos = []
        for row in cursor.fetchall():
            pontos.append({
                'lat': row[0],
                'lng': row[1],
                'velocidade': row[2],
                'timestamp': row[3]
            })
        
        conn.close()
        return jsonify({
            'success': True,
            'pontos': pontos
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
