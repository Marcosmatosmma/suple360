"""
Rotas de vídeo e streaming
"""
from flask import Blueprint, Response, render_template
import cv2
import time

video_bp = Blueprint('video', __name__)

# Referência global para o camera_manager (será injetada)
_camera_manager = None

def init_video_routes(camera_manager):
    """Inicializa rotas com dependências"""
    global _camera_manager
    _camera_manager = camera_manager

def generate_frames():
    """Gera frames para o stream MJPEG"""
    while True:
        frame = _camera_manager.get_stream_frame()
        if frame is not None:
            ret, buffer = cv2.imencode('.jpg', frame)
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n'
                       b'Content-Length: ' + f'{len(frame_bytes)}'.encode() + b'\r\n\r\n' +
                       frame_bytes + b'\r\n')
        time.sleep(0.03)

@video_bp.route('/')
def index():
    """Página inicial com Vue.js"""
    return render_template('index.html')

@video_bp.route('/video_feed')
def video_feed():
    """Rota para o stream de vídeo"""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')
