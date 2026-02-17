"""
Módulo de rotas da API Flask
"""

from .video import video_bp
from .detections import detections_bp
from .lidar import lidar_bp
from .map import map_bp
from .calibration import calibration_bp
from .gps import gps_bp
from .lotes import lotes_bp

__all__ = [
    'video_bp',
    'detections_bp',
    'lidar_bp',
    'map_bp',
    'calibration_bp',
    'gps_bp',
    'lotes_bp'
]
