"""
Configurações centralizadas do sistema Suple360
"""
import os

# Diretórios base
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(BASE_DIR, 'src')
DETECCOES_DIR = os.path.join(BASE_DIR, 'deteccoes')
MODEL_DIR = os.path.join(BASE_DIR, 'model')

# Arquivos
MODEL_PATH = os.path.join(MODEL_DIR, 'best.pt')
DB_PATH = os.path.join(DETECCOES_DIR, 'detections.db')
GPS_CONFIG_FILE = os.path.join(BASE_DIR, 'gps_config.json')

# Câmera
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_HFOV_DEG = 70.0

# Detecção YOLO
DETECTION_WIDTH = 640
DETECTION_HEIGHT = 360

# LIDAR
LIDAR_PORT = "/dev/ttyUSB0"
LIDAR_BAUD = 115200
LIDAR_SECTOR_DEG = 5

# GPS
GPS_PORT = "/dev/serial0"
GPS_BAUD = 9600
GPS_TIMEOUT = 20

# Mapper
MAP_SIZE_M = 20
MAP_RESOLUTION_PX = 800

# Flask
FLASK_HOST = '0.0.0.0'
FLASK_PORT = 5000

# Tracker
TRACKER_IOU_THRESHOLD = 0.3
TRACKER_MAX_AGE_SECONDS = 5.0

# Garantir que diretórios existam
os.makedirs(DETECCOES_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)
