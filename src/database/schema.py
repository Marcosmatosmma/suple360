"""
Definição do schema do banco de dados
"""

# Versão atual do schema
SCHEMA_VERSION = 3

# SQL para criar tabelas
TABLES = {
    'lotes': '''
        CREATE TABLE IF NOT EXISTS lotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            status TEXT DEFAULT 'ativo',
            data_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            data_fim TIMESTAMP,
            total_deteccoes INTEGER DEFAULT 0,
            total_km REAL DEFAULT 0.0
        )
    ''',
    
    'trajetoria': '''
        CREATE TABLE IF NOT EXISTS trajetoria (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lote_id INTEGER NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            velocidade REAL,
            altitude REAL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (lote_id) REFERENCES lotes(id)
        )
    ''',
    
    'detections': '''
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lote_id INTEGER,
            timestamp TEXT NOT NULL,
            photo_path TEXT NOT NULL,
            num_buracos INTEGER DEFAULT 0,
            latitude REAL,
            longitude REAL,
            velocidade REAL,
            altitude REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (lote_id) REFERENCES lotes(id)
        )
    ''',
    
    'buracos': '''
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
    ''',
    
    'schema_version': '''
        CREATE TABLE IF NOT EXISTS schema_version (
            version INTEGER PRIMARY KEY,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    '''
}

# Índices para melhorar performance
INDEXES = [
    'CREATE INDEX IF NOT EXISTS idx_detections_timestamp ON detections(timestamp)',
    'CREATE INDEX IF NOT EXISTS idx_detections_lote ON detections(lote_id)',
    'CREATE INDEX IF NOT EXISTS idx_buracos_detection_id ON buracos(detection_id)',
    'CREATE INDEX IF NOT EXISTS idx_buracos_track_id ON buracos(track_id)',
    'CREATE INDEX IF NOT EXISTS idx_detections_gps ON detections(latitude, longitude)',
    'CREATE INDEX IF NOT EXISTS idx_trajetoria_lote ON trajetoria(lote_id)',
    'CREATE INDEX IF NOT EXISTS idx_trajetoria_timestamp ON trajetoria(timestamp)'
]


def create_tables(cursor):
    """Cria todas as tabelas do schema"""
    for table_name, sql in TABLES.items():
        cursor.execute(sql)
    
    # Cria índices
    for index_sql in INDEXES:
        cursor.execute(index_sql)


def get_current_version(cursor):
    """Retorna versão atual do schema"""
    try:
        cursor.execute('SELECT MAX(version) FROM schema_version')
        result = cursor.fetchone()[0]
        return result if result else 0
    except:
        return 0


def set_version(cursor, version):
    """Define versão do schema"""
    cursor.execute('INSERT INTO schema_version (version) VALUES (?)', (version,))
