"""
Gerenciador do banco de dados SQLite
"""
import sqlite3
import threading
import os
from .schema import create_tables, get_current_version, set_version, SCHEMA_VERSION
from .migrations import migrate


class DatabaseManager:
    """Gerencia banco de dados SQLite para detecções"""
    
    def __init__(self, db_path="deteccoes/detections.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.lock = threading.Lock()
        self._init_db()
    
    def _init_db(self):
        """Cria tabelas e aplica migrations se necessário"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Cria tabelas base
        create_tables(cursor)
        
        # Verifica e aplica migrations
        current_version = get_current_version(cursor)
        
        if current_version < SCHEMA_VERSION:
            print(f"[DB] Schema desatualizado (v{current_version}), aplicando migrations...")
            migrate(cursor, current_version, SCHEMA_VERSION)
            set_version(cursor, SCHEMA_VERSION)
        elif current_version == 0:
            # Primeira vez, apenas define a versão
            set_version(cursor, SCHEMA_VERSION)
        
        conn.commit()
        conn.close()
        print(f"[DB] Banco inicializado (v{SCHEMA_VERSION})")
    
    def add_detection(self, photo_path, boxes, timestamp, analysis_data=None, gps_coords=None, lote_id=None):
        """
        Adiciona detecção e seus buracos ao banco.
        
        Args:
            photo_path: Nome do arquivo da foto
            boxes: Lista de boxes detectados
            timestamp: Data/hora da detecção
            analysis_data: Lista de dicionários com análises OpenCV (opcional)
            gps_coords: Dict com {"lat": float, "lng": float, "speed": float, "altitude": float} (opcional)
            lote_id: ID do lote ativo (opcional)
        """
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            try:
                lat = gps_coords.get("lat") if gps_coords else None
                lng = gps_coords.get("lng") if gps_coords else None
                speed = gps_coords.get("speed") if gps_coords else None
                altitude = gps_coords.get("altitude") if gps_coords else None
                
                cursor.execute(
                    'INSERT INTO detections (timestamp, photo_path, num_buracos, latitude, longitude, velocidade, altitude, lote_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                    (timestamp, photo_path, len(boxes), lat, lng, speed, altitude, lote_id)
                )
                detection_id = cursor.lastrowid
                
                for idx, box in enumerate(boxes):
                    if len(box) == 7:
                        x1, y1, x2, y2, conf, dist_m, width_m = box
                    else:
                        x1, y1, x2, y2, conf = box[:5]
                        dist_m, width_m = None, None
                    
                    # Dados da análise OpenCV (se disponível)
                    analysis = analysis_data[idx] if analysis_data and idx < len(analysis_data) else {}
                    track_id = analysis.get('track_id')
                    
                    # Extrai dados de análise
                    dims = analysis.get('dimensoes_reais', {})
                    geom = analysis.get('geometria', {})
                    tex = analysis.get('textura', {})
                    tex_avanc = analysis.get('textura_avancada', {})
                    prof = analysis.get('profundidade', {})
                    tipo_dano_info = analysis.get('tipo_dano', {})
                    classif = analysis.get('classificacao', {})
                    
                    cursor.execute('''
                        INSERT INTO buracos 
                        (detection_id, track_id, bbox_x1, bbox_y1, bbox_x2, bbox_y2, 
                         confianca, distancia_m, largura_m, altura_m, area_m2, perimetro_m,
                         aspect_ratio, circularidade, convexidade, orientacao_deg,
                         intensidade_media, desvio_padrao, contraste,
                         gradiente_medio, intensidade_sombra, variacao_intensidade,
                         profundidade_score, profundidade_cm, classificacao_profundidade,
                         entropia, energia_glcm, homogeneidade_glcm, densidade_bordas,
                         tipo_dano, tipo_dano_confianca,
                         severidade, prioridade)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        detection_id, 
                        track_id,
                        int(x1), int(y1), int(x2), int(y2),
                        float(conf),
                        float(dist_m) if dist_m else None,
                        dims.get('largura_m'),
                        dims.get('altura_m'),
                        dims.get('area_m2'),
                        dims.get('perimetro_m'),
                        geom.get('aspect_ratio'),
                        geom.get('circularidade'),
                        geom.get('convexidade'),
                        geom.get('orientacao_deg'),
                        tex.get('intensidade_media'),
                        tex.get('desvio_padrao'),
                        tex.get('contraste'),
                        prof.get('gradiente_medio'),
                        prof.get('intensidade_sombra'),
                        prof.get('variacao_intensidade'),
                        prof.get('profundidade_score'),
                        prof.get('profundidade_cm'),
                        prof.get('classificacao'),
                        tex_avanc.get('entropia'),
                        tex_avanc.get('energia'),
                        tex_avanc.get('homogeneidade'),
                        tex_avanc.get('densidade_bordas'),
                        tipo_dano_info.get('tipo_dano'),
                        tipo_dano_info.get('confianca'),
                        classif.get('severidade'),
                        classif.get('prioridade')
                    ))
                
                conn.commit()
                
                gps_info = f", GPS: {lat}, {lng}" if lat and lng else ""
                print(f"✅ [DB] Detecção salva: ID={detection_id}, Buracos={len(boxes)}{gps_info}")
                
                return detection_id
                
            except Exception as e:
                print(f"❌ [DB] Erro ao salvar detecção: {e}")
                import traceback
                traceback.print_exc()
                return None
            finally:
                conn.close()
    
    def get_recent(self, limit=20):
        """Retorna detecções recentes com seus buracos"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT * FROM detections ORDER BY id DESC LIMIT ?',
                (limit,)
            )
            detections = []
            
            for row in cursor.fetchall():
                detection = dict(row)
                
                cursor.execute(
                    'SELECT * FROM buracos WHERE detection_id = ?',
                    (detection['id'],)
                )
                buracos = [dict(b) for b in cursor.fetchall()]
                detection['buracos'] = buracos
                detections.append(detection)
            
            conn.close()
            return detections
    
    def get_by_id(self, detection_id):
        """Retorna detecção específica com seus buracos"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM detections WHERE id = ?', (detection_id,))
            row = cursor.fetchone()
            
            if not row:
                conn.close()
                return None
            
            detection = dict(row)
            cursor.execute('SELECT * FROM buracos WHERE detection_id = ?', (detection_id,))
            detection['buracos'] = [dict(b) for b in cursor.fetchall()]
            
            conn.close()
            return detection
    
    def get_stats(self):
        """Retorna estatísticas gerais"""
        with self.lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM detections')
            total_detections = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM buracos')
            total_buracos = cursor.fetchone()[0]
            
            conn.close()
            return {
                'total_detections': total_detections,
                'total_buracos': total_buracos
            }
