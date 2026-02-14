import sqlite3
import threading
import os


class DatabaseManager:
    """Gerencia banco de dados SQLite para detecções"""
    
    def __init__(self, db_path="deteccoes/detections.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.lock = threading.Lock()
        self._init_db()
    
    def _init_db(self):
        """Cria tabelas se não existirem"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                photo_path TEXT NOT NULL,
                num_buracos INTEGER DEFAULT 0,
                latitude REAL,
                longitude REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS buracos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                detection_id INTEGER NOT NULL,
                track_id INTEGER,
                bbox_x1 INTEGER,
                bbox_y1 INTEGER,
                bbox_x2 INTEGER,
                bbox_y2 INTEGER,
                confianca REAL,
                distancia_m REAL,
                largura_m REAL,
                altura_m REAL,
                area_m2 REAL,
                perimetro_m REAL,
                aspect_ratio REAL,
                circularidade REAL,
                convexidade REAL,
                orientacao_deg REAL,
                intensidade_media REAL,
                desvio_padrao REAL,
                contraste REAL,
                gradiente_medio REAL,
                intensidade_sombra REAL,
                variacao_intensidade REAL,
                profundidade_score REAL,
                profundidade_cm REAL,
                classificacao_profundidade TEXT,
                entropia REAL,
                energia_glcm REAL,
                homogeneidade_glcm REAL,
                densidade_bordas REAL,
                tipo_dano TEXT,
                tipo_dano_confianca REAL,
                severidade TEXT,
                prioridade TEXT,
                FOREIGN KEY (detection_id) REFERENCES detections(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_detection(self, photo_path, boxes, timestamp, analysis_data=None, gps_coords=None):
        """
        Adiciona detecção e seus buracos ao banco.
        
        Args:
            photo_path: Nome do arquivo da foto
            boxes: Lista de boxes detectados
            timestamp: Data/hora da detecção
            analysis_data: Lista de dicionários com análises OpenCV (opcional)
            gps_coords: Dict com {"lat": float, "lng": float} (opcional)
        """
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                lat = gps_coords.get("lat") if gps_coords else None
                lng = gps_coords.get("lng") if gps_coords else None
                
                cursor.execute(
                    'INSERT INTO detections (timestamp, photo_path, num_buracos, latitude, longitude) VALUES (?, ?, ?, ?, ?)',
                    (timestamp, photo_path, len(boxes), lat, lng)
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
                conn.close()
                
                gps_info = f", GPS: {lat}, {lng}" if lat and lng else ""
                print(f"✅ [DB] Detecção salva no banco: ID={detection_id}, Buracos={len(boxes)}{gps_info}")
            except Exception as e:
                print(f"❌ [DB] Erro ao salvar detecção: {e}")
                import traceback
                traceback.print_exc()
            finally:
                conn.close()
            return detection_id
    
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
