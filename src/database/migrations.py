"""
Sistema de migrations do banco de dados
"""
import sqlite3


# Lista de migrations disponíveis (versionadas)
MIGRATIONS = {}


def migrate(cursor, from_version, to_version):
    """
    Executa migrations entre versões
    
    Args:
        cursor: Cursor do SQLite
        from_version: Versão atual do banco
        to_version: Versão alvo
    """
    print(f"[DB] Iniciando migration: v{from_version} → v{to_version}")
    
    for version in range(from_version + 1, to_version + 1):
        if version in MIGRATIONS:
            print(f"[DB] Aplicando migration v{version}...")
            MIGRATIONS[version](cursor)
        else:
            print(f"[DB] Migration v{version} não encontrada, pulando...")
    
    print(f"[DB] Migrations concluídas")


# ==========================================
# DEFINIÇÃO DE MIGRATIONS
# ==========================================

def migration_v2(cursor):
    """Adiciona sistema de lotes e trajetória"""
    print("[DB] Migration v2: Adicionando lotes e trajetória...")
    
    # Criar tabela de lotes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS lotes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            status TEXT DEFAULT 'ativo',
            data_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            data_fim TIMESTAMP,
            total_deteccoes INTEGER DEFAULT 0,
            total_km REAL DEFAULT 0.0
        )
    ''')
    
    # Criar tabela de trajetória
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trajetoria (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lote_id INTEGER NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            velocidade REAL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (lote_id) REFERENCES lotes(id)
        )
    ''')
    
    # Adicionar campo lote_id na tabela detections
    try:
        cursor.execute('ALTER TABLE detections ADD COLUMN lote_id INTEGER')
    except sqlite3.OperationalError:
        print("[DB] Coluna lote_id já existe")
    
    # Adicionar campo velocidade na tabela detections
    try:
        cursor.execute('ALTER TABLE detections ADD COLUMN velocidade REAL')
    except sqlite3.OperationalError:
        print("[DB] Coluna velocidade já existe")
    
    # Criar índices
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_detections_lote ON detections(lote_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_trajetoria_lote ON trajetoria(lote_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_trajetoria_timestamp ON trajetoria(timestamp)')
    
    # Não insere versão aqui - será feito pelo manager
    print("[DB] Migration v2 concluída!")


def migration_v3(cursor):
    """Adiciona campo de altitude nas tabelas trajetoria e detections"""
    print("[DB] Migration v3: Adicionando campo altitude...")
    
    # Adicionar campo altitude na tabela trajetoria
    try:
        cursor.execute('ALTER TABLE trajetoria ADD COLUMN altitude REAL')
        print("[DB] Coluna altitude adicionada em trajetoria")
    except sqlite3.OperationalError:
        print("[DB] Coluna altitude já existe em trajetoria")
    
    # Adicionar campo altitude na tabela detections
    try:
        cursor.execute('ALTER TABLE detections ADD COLUMN altitude REAL')
        print("[DB] Coluna altitude adicionada em detections")
    except sqlite3.OperationalError:
        print("[DB] Coluna altitude já existe em detections")
    
    print("[DB] Migration v3 concluída!")


MIGRATIONS[2] = migration_v2
MIGRATIONS[3] = migration_v3

# Adicione novas migrations aqui conforme necessário
