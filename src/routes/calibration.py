"""
Rotas de calibração de câmera (xadrez e ArUco)
"""
from flask import Blueprint, render_template, jsonify, send_file, request, Response
import cv2
import numpy as np
import os
import time

calibration_bp = Blueprint('calibration', __name__)

_camera_manager = None

# Estado global para calibração
calibration_images = []
current_frame_status = {'pattern_detected': False, 'quality': 0}

def init_calibration_routes(camera_manager):
    """Inicializa rotas com dependências"""
    global _camera_manager
    _camera_manager = camera_manager

@calibration_bp.route('/calibracao')
def calibracao_page():
    """Página de calibração"""
    return render_template('calibracao.html')

@calibration_bp.route('/api/gerar_padrao_xadrez')
def gerar_padrao_xadrez():
    """Gera PDF com padrão xadrez"""
    try:
        from pattern_generator import CalibrationPatternGenerator
        
        generator = CalibrationPatternGenerator()
        output_path = '/home/suple/Desktop/suple360v2/deteccoes/padrao_xadrez.pdf'
        
        generator.gerar_padrao_xadrez(
            pattern_size=(9, 6),
            square_size_mm=25,
            output_path=output_path
        )
        
        return send_file(
            output_path,
            mimetype='application/pdf',
            as_attachment=True,
            download_name='padrao_xadrez.pdf'
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@calibration_bp.route('/api/gerar_aruco_markers')
def gerar_aruco_markers():
    """DEPRECADO - Agora usa imagem existente"""
    return jsonify({"error": "Use /api/baixar_aruco_imagem"}), 410

@calibration_bp.route('/api/baixar_aruco_imagem')
def baixar_aruco_imagem():
    """Baixa imagem ArUco existente (do OpenCV docs)"""
    try:
        imagem_path = '/home/suple/Desktop/suple360v2/singlemarkerssource.jpg'
        
        if not os.path.exists(imagem_path):
            return jsonify({"error": "Imagem ArUco não encontrada"}), 404
        
        return send_file(
            imagem_path,
            mimetype='image/jpeg',
            as_attachment=True,
            download_name='aruco_markers_opencv.jpg'
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==========================================
# ROTAS DE CALIBRAÇÃO EM TEMPO REAL
# ==========================================

@calibration_bp.route('/calibracao_live')
def calibracao_live_page():
    """Página de calibração em tempo real"""
    return render_template('calibracao_live.html')

def generate_calibration_frames():
    """Gera frames com overlay de calibração"""
    while True:
        frame = _camera_manager.get_stream_frame()
        if frame is not None:
            pattern_type = getattr(generate_calibration_frames, 'pattern_type', 'chessboard')
            
            if pattern_type == 'chessboard':
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                # Flags para melhorar detecção
                flags = cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE + cv2.CALIB_CB_FAST_CHECK
                ret, corners = cv2.findChessboardCorners(gray, (9, 6), flags)
                
                if ret:
                    # Refina os cantos para maior precisão
                    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
                    corners_refined = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
                    
                    cv2.drawChessboardCorners(frame, (9, 6), corners_refined, ret)
                    quality = min(100, int((len(corners_refined) / 54) * 100))
                    current_frame_status['pattern_detected'] = True
                    current_frame_status['quality'] = quality
                    
                    cv2.putText(frame, f"Padrao detectado! Qualidade: {quality}%", 
                                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                else:
                    current_frame_status['pattern_detected'] = False
                    current_frame_status['quality'] = 0
                    cv2.putText(frame, "Aguardando padrao xadrez (9x6)...", 
                                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)
            
            elif pattern_type == 'aruco':
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
                parameters = cv2.aruco.DetectorParameters()
                detector = cv2.aruco.ArucoDetector(aruco_dict, parameters)
                corners, ids, rejected = detector.detectMarkers(gray)
                
                if ids is not None and len(ids) > 0:
                    cv2.aruco.drawDetectedMarkers(frame, corners, ids)
                    quality = min(100, len(ids) * 20)
                    current_frame_status['pattern_detected'] = True
                    current_frame_status['quality'] = quality
                    
                    cv2.putText(frame, f"{len(ids)} markers detectados! Qualidade: {quality}%", 
                                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                else:
                    current_frame_status['pattern_detected'] = False
                    current_frame_status['quality'] = 0
                    cv2.putText(frame, "Aguardando markers ArUco...", 
                                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)
            
            ret, buffer = cv2.imencode('.jpg', frame)
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n'
                       b'Content-Length: ' + f'{len(frame_bytes)}'.encode() + b'\r\n\r\n' +
                       frame_bytes + b'\r\n')
        time.sleep(0.03)

@calibration_bp.route('/api/calibracao_stream')
def calibracao_stream():
    """Stream de vídeo com detecção de padrões"""
    return Response(generate_calibration_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@calibration_bp.route('/api/calibracao_status')
def calibracao_status():
    """Retorna status atual da detecção"""
    return jsonify(current_frame_status)

@calibration_bp.route('/api/calibracao_capturar', methods=['POST'])
def calibracao_capturar():
    """Captura frame para calibração"""
    try:
        data = request.json
        pattern_type = data.get('pattern_type', 'chessboard')
        
        generate_calibration_frames.pattern_type = pattern_type
        
        frame = _camera_manager.get_stream_frame()
        if frame is None:
            return jsonify({"success": False, "error": "Câmera não disponível"}), 503
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        if pattern_type == 'chessboard':
            # Flags para melhorar detecção
            flags = cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE + cv2.CALIB_CB_FAST_CHECK
            ret, corners = cv2.findChessboardCorners(gray, (9, 6), flags)
            
            if not ret:
                return jsonify({"success": False, "error": "Padrão xadrez não detectado. Tente melhorar a iluminação ou aproximar o padrão."}), 400
            
            # Refina os cantos
            criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
            corners_refined = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
            
            quality = min(100, int((len(corners_refined) / 54) * 100))
            calibration_images.append({
                'frame': frame.copy(),
                'gray': gray.copy(),
                'corners': corners_refined,
                'pattern_type': 'chessboard',
                'quality': quality
            })
            
        elif pattern_type == 'aruco':
            aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
            parameters = cv2.aruco.DetectorParameters()
            detector = cv2.aruco.ArucoDetector(aruco_dict, parameters)
            corners, ids, rejected = detector.detectMarkers(gray)
            
            if ids is None or len(ids) == 0:
                return jsonify({"success": False, "error": "Markers ArUco não detectados"}), 400
            
            quality = min(100, len(ids) * 20)
            calibration_images.append({
                'frame': frame.copy(),
                'gray': gray.copy(),
                'corners': corners,
                'ids': ids,
                'pattern_type': 'aruco',
                'quality': quality
            })
        
        return jsonify({
            "success": True,
            "captured": len(calibration_images),
            "quality": quality
        })
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@calibration_bp.route('/api/calibracao_executar', methods=['POST'])
def calibracao_executar():
    """Executa calibração com as imagens capturadas"""
    try:
        if len(calibration_images) < 10:
            return jsonify({
                "success": False,
                "error": f"Mínimo de 10 fotos necessárias. Capturadas: {len(calibration_images)}"
            }), 400
        
        data = request.json
        pattern_type = data.get('pattern_type', 'chessboard')
        
        objpoints = []
        imgpoints = []
        
        if pattern_type == 'chessboard':
            objp = np.zeros((6*9, 3), np.float32)
            objp[:, :2] = np.mgrid[0:9, 0:6].T.reshape(-1, 2) * 0.025
            
            for img_data in calibration_images:
                if img_data['pattern_type'] == 'chessboard':
                    objpoints.append(objp)
                    imgpoints.append(img_data['corners'])
            
            h, w = calibration_images[0]['gray'].shape
            ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(
                objpoints, imgpoints, (w, h), None, None
            )
            
        elif pattern_type == 'aruco':
            # Coleta todos os corners e IDs de todas as imagens
            all_corners = []
            all_ids = []
            
            for img_data in calibration_images:
                if img_data['pattern_type'] == 'aruco':
                    all_corners.append(img_data['corners'])
                    all_ids.append(img_data['ids'])
            
            # Tamanho do marker em metros (50mm = 0.05m)
            marker_length = 0.05
            
            objpoints_aruco = []
            imgpoints_aruco = []
            
            for corners_set, ids_set in zip(all_corners, all_ids):
                if ids_set is None or len(ids_set) == 0:
                    continue
                
                # Para cada marker detectado
                for i, marker_id in enumerate(ids_set):
                    marker_corners = corners_set[i][0]
                    
                    # Pontos 3D do marker (plano Z=0)
                    obj_pts = np.array([
                        [-marker_length/2,  marker_length/2, 0],
                        [ marker_length/2,  marker_length/2, 0],
                        [ marker_length/2, -marker_length/2, 0],
                        [-marker_length/2, -marker_length/2, 0]
                    ], dtype=np.float32)
                    
                    objpoints_aruco.append(obj_pts)
                    imgpoints_aruco.append(marker_corners.astype(np.float32))
            
            if len(objpoints_aruco) < 4:
                return jsonify({"success": False, "error": "Poucos markers detectados. Capture mais fotos."}), 400
            
            h, w = calibration_images[0]['gray'].shape
            ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(
                objpoints_aruco, imgpoints_aruco, (w, h), None, None
            )
            
            objpoints = objpoints_aruco
            imgpoints = imgpoints_aruco
        
        if not ret:
            return jsonify({"success": False, "error": "Falha na calibração"}), 500
        
        timestamp = int(time.time())
        output_file = f'/home/suple/Desktop/suple360v2/calibracao_{pattern_type}.npz'
        np.savez(
            output_file,
            camera_matrix=mtx,
            dist_coeffs=dist,
            pattern_type=pattern_type,
            num_images=len(calibration_images),
            timestamp=timestamp
        )
        
        mean_error = 0
        for i in range(len(objpoints)):
            imgpoints2, _ = cv2.projectPoints(objpoints[i], rvecs[i], tvecs[i], mtx, dist)
            error = cv2.norm(imgpoints[i], imgpoints2, cv2.NORM_L2) / len(imgpoints2)
            mean_error += error
        mean_error /= len(objpoints)
        
        return jsonify({
            "success": True,
            "reprojection_error": mean_error,
            "focal_x": float(mtx[0, 0]),
            "focal_y": float(mtx[1, 1]),
            "center_x": float(mtx[0, 2]),
            "center_y": float(mtx[1, 2]),
            "calibration_file": output_file,
            "num_images": len(calibration_images)
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500

@calibration_bp.route('/api/calibracao_resetar', methods=['POST'])
def calibracao_resetar():
    """Reseta dados de calibração"""
    calibration_images.clear()
    current_frame_status['pattern_detected'] = False
    current_frame_status['quality'] = 0
    return jsonify({"success": True, "message": "Dados resetados"})

@calibration_bp.route('/api/calibracao_listar')
def calibracao_listar():
    """Lista calibrações salvas"""
    try:
        import glob
        
        calibrations = []
        pattern = '/home/suple/Desktop/suple360v2/calibracao_*.npz'
        
        for filepath in glob.glob(pattern):
            try:
                data = np.load(filepath, allow_pickle=True)
                mtx = data['camera_matrix']
                pattern_type = str(data['pattern_type'])
                num_images = int(data['num_images'])
                timestamp = int(data['timestamp']) if 'timestamp' in data else 0
                
                # Calcula erro de reprojeção (estimado)
                reprojection_error = 0.5  # Placeholder
                
                calibrations.append({
                    'filename': os.path.basename(filepath),
                    'pattern_type': pattern_type,
                    'num_images': num_images,
                    'focal_x': float(mtx[0, 0]),
                    'focal_y': float(mtx[1, 1]),
                    'center_x': float(mtx[0, 2]),
                    'center_y': float(mtx[1, 2]),
                    'reprojection_error': reprojection_error,
                    'timestamp': timestamp
                })
            except Exception as e:
                print(f"Erro ao ler {filepath}: {e}")
                continue
        
        # Ordena por timestamp (mais recente primeiro)
        calibrations.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return jsonify({"success": True, "calibrations": calibrations})
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@calibration_bp.route('/api/calibracao_deletar', methods=['POST'])
def calibracao_deletar():
    """Deleta calibração salva"""
    try:
        data = request.json
        filename = data.get('filename', '')
        
        if not filename or '..' in filename:
            return jsonify({"success": False, "error": "Nome inválido"}), 400
        
        filepath = f'/home/suple/Desktop/suple360v2/{filename}'
        
        if os.path.exists(filepath) and filepath.endswith('.npz'):
            os.remove(filepath)
            return jsonify({"success": True, "message": "Calibração deletada"})
        else:
            return jsonify({"success": False, "error": "Arquivo não encontrado"}), 404
            
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
