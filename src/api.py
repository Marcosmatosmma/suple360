"""
API Flask - Sistema de Detecção de Buracos
Arquivo principal que registra todas as rotas
"""
from flask import Flask

# Importa blueprints
from routes import (
    video_bp, 
    detections_bp, 
    lidar_bp, 
    map_bp, 
    calibration_bp, 
    gps_bp,
    lotes_bp
)
from routes.sistema import sistema_bp

# Importa funções de inicialização
from routes.video import init_video_routes
from routes.detections import init_detections_routes
from routes.lidar import init_lidar_routes
from routes.map import init_map_routes
from routes.calibration import init_calibration_routes
from routes.gps import init_gps_routes
from routes.lotes import init_lotes_routes


def create_app(db_manager, camera_manager, lidar_manager, mapper=None, gps_manager=None, detector=None):
    """Cria e configura aplicação Flask"""
    
    app = Flask(__name__, template_folder='templates', static_folder='static', static_url_path='/static')
    
    # Inicializa rotas com dependências
    init_video_routes(camera_manager)
    init_detections_routes(db_manager)
    init_lidar_routes(lidar_manager)
    init_map_routes(mapper)
    init_calibration_routes(camera_manager)
    init_gps_routes(gps_manager)
    init_lotes_routes(db_manager, detector, gps_manager)
    
    # Registra blueprints
    app.register_blueprint(video_bp)
    app.register_blueprint(detections_bp)
    app.register_blueprint(lidar_bp)
    app.register_blueprint(map_bp)
    app.register_blueprint(calibration_bp)
    app.register_blueprint(gps_bp)
    app.register_blueprint(lotes_bp)
    app.register_blueprint(sistema_bp)
    
    return app
