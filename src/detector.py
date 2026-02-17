import cv2
import time
import threading

from config import DETECTION_WIDTH, DETECTION_HEIGHT
from utils import draw_overlays
from opencv_analyzer import OpenCVAnalyzer
from tracker import BuracoTracker


class Detector:
    """Gerencia detecção YOLO com fusão de dados LIDAR, análise OpenCV e tracking"""
    
    def __init__(self, model, db_manager, lidar_manager, camera_manager, screenshot_dir, mapper=None, cam_hfov_deg=70.0, gps_manager=None):
        self.model = model
        self.db_manager = db_manager
        self.lidar_manager = lidar_manager
        self.camera_manager = camera_manager
        self.screenshot_dir = screenshot_dir
        self.cam_hfov_deg = cam_hfov_deg
        self.detection_counter = 0
        self.gps_manager = gps_manager
        
        # Controle de lotes
        self.lote_ativo = False
        self.current_lote_id = None
        self.last_trajectory_save = 0
        self.trajectory_save_interval = 3  # segundos
        self.last_saved_coords = None  # Última coordenada salva
        
        # Módulos da Fase 1
        self.opencv_analyzer = OpenCVAnalyzer()
        self.tracker = BuracoTracker(iou_threshold=0.3, max_age_seconds=5.0)
        
        # Módulo da Fase 2
        self.mapper = mapper  # MapBuilder (opcional)
    
    def detection_loop(self):
        """Loop de detecção contínua com análise OpenCV e tracking"""
        while True:
            # Salva trajetória continuamente quando lote está ativo
            if self.lote_ativo and self.current_lote_id:
                current_time = time.time()
                if current_time - self.last_trajectory_save >= self.trajectory_save_interval:
                    self._save_trajectory_point()
                    self.last_trajectory_save = current_time
            
            frame = self.camera_manager.get_latest_frame()
            if frame is None:
                time.sleep(0.01)
                continue
            
            # Detecção YOLO em resolução reduzida
            det_input = cv2.resize(frame, (DETECTION_WIDTH, DETECTION_HEIGHT))
            results = self.model(det_input)
            
            # Escala boxes de volta para resolução original
            scale_x = frame.shape[1] / DETECTION_WIDTH
            scale_y = frame.shape[0] / DETECTION_HEIGHT
            detections = []
            frame_w = frame.shape[1]
            
            for result in results:
                for box in result.boxes:
                    x1, y1, x2, y2 = map(float, box.xyxy[0])
                    x1 = int(x1 * scale_x)
                    x2 = int(x2 * scale_x)
                    y1 = int(y1 * scale_y)
                    y2 = int(y2 * scale_y)
                    conf = float(box.conf[0])
                    
                    # Calcula ângulo e distância com LIDAR
                    x_center = (x1 + x2) / 2.0
                    rel = (x_center / frame_w) - 0.5
                    angle_deg = rel * self.cam_hfov_deg
                    dist_m = self.lidar_manager.sector_to_distance(angle_deg)
                    
                    # Calcula largura usando LIDAR
                    width_m = None
                    if dist_m is not None:
                        box_ang = ((x2 - x1) / frame_w) * self.cam_hfov_deg
                        width_m = max(0.0, dist_m * 2 * 3.14159 * (box_ang / 360.0))
                    
                    detections.append((x1, y1, x2, y2, conf, dist_m, width_m))
            
            # Atualiza tracker e identifica novos buracos
            novos_buracos, buracos_atualizados = self.tracker.update(detections)
            
            # Processa apenas NOVOS buracos (evita duplicatas) E somente se lote estiver ativo
            if novos_buracos and self.lote_ativo:
                self.detection_counter += 1
                text = f"✓ NOVO BURACO! (Total: {len(novos_buracos)})"
                color = (0, 0, 255)
                
                # Analisa cada novo buraco com OpenCV
                analysis_data = []
                for buraco_info in novos_buracos:
                    detection = buraco_info['detection']
                    track_id = buraco_info['track_id']
                    
                    bbox = detection[:4]
                    dist_m = detection[5] if len(detection) > 5 else None
                    angle_deg = self._calculate_angle(bbox, frame.shape[1])
                    
                    # Análise OpenCV
                    analysis = self.opencv_analyzer.analisar_buraco(frame, bbox, dist_m)
                    analysis['track_id'] = track_id
                    analysis_data.append(analysis)
                    
                    # Adiciona ao mapa (Fase 2)
                    if self.mapper and dist_m:
                        severidade = analysis['classificacao']['severidade']
                        area_m2 = analysis['dimensoes_reais'].get('area_m2', 0.1)
                        self.mapper.add_buraco(
                            distancia_m=dist_m,
                            angulo_deg=angle_deg,
                            severidade=severidade,
                            area_m2=area_m2,
                            track_id=track_id
                        )
                
                # Salva frame anotado
                all_boxes = [b['detection'] for b in novos_buracos]
                annotated = draw_overlays(frame.copy(), all_boxes, text, color)
                timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                filename = f"buraco_{time.strftime('%Y%m%d_%H%M%S')}_{self.detection_counter}.jpg"
                full_path = f"{self.screenshot_dir}/{filename}"
                cv2.imwrite(full_path, annotated)
                
                # Log detalhado
                print(f"\n{'='*60}")
                print(f"✓ NOVO BURACO DETECTADO! Foto {self.detection_counter}")
                print(f"{'='*60}")
                for idx, analysis in enumerate(analysis_data):
                    print(f"\nBuraco #{idx+1} (Track ID: {analysis['track_id']}):")
                    dims = analysis['dimensoes_reais']
                    if dims['area_m2']:
                        print(f"  Área: {dims['area_m2']:.4f} m²")
                        print(f"  Dimensões: {dims['largura_m']:.2f}m x {dims['altura_m']:.2f}m")
                        print(f"  Circularidade: {analysis['geometria']['circularidade']:.2f}")
                        print(f"  Severidade: {analysis['classificacao']['severidade'].upper()}")
                print(f"{'='*60}\n")
                
                # Captura coordenadas GPS (se disponível)
                gps_coords = None
                if self.gps_manager:
                    gps_coords = self.gps_manager.get_coordinates()
                    if gps_coords:
                        print(f"📍 GPS: Lat {gps_coords['lat']}, Lng {gps_coords['lng']}")
                
                # Salva no banco com dados completos
                self.db_manager.add_detection(
                    photo_path=filename,
                    boxes=all_boxes,
                    timestamp=timestamp,
                    analysis_data=analysis_data,
                    gps_coords=gps_coords,
                    lote_id=self.current_lote_id
                )
            elif buracos_atualizados:
                # Buracos já conhecidos (apenas atualiza display)
                text = f"Rastreando {len(buracos_atualizados)} buraco(s)"
                color = (255, 165, 0)  # Laranja
            else:
                text = "Nenhum buraco detectado"
                color = (0, 255, 0)
            
            # Atualiza display com todas as detecções (novas + rastreadas)
            all_current = novos_buracos + buracos_atualizados
            display_boxes = [b['detection'] for b in all_current]
            self.camera_manager.update_detections(display_boxes, text, color)
            
            # Atualiza LIDAR no mapa (Fase 2)
            if self.mapper:
                lidar_data = self.lidar_manager.get_data()
                self.mapper.add_lidar_scan(lidar_data)
    
    def _calculate_angle(self, bbox, frame_width):
        """
        Calcula ângulo do buraco em relação ao centro da câmera.
        
        Args:
            bbox: Tuple (x1, y1, x2, y2)
            frame_width: Largura do frame em pixels
            
        Returns:
            float: Ângulo em graus
        """
        x1, y1, x2, y2 = bbox
        x_center = (x1 + x2) / 2.0
        rel = (x_center / frame_width) - 0.5  # -0.5 a 0.5
        angle_deg = rel * self.cam_hfov_deg
        return angle_deg
    
    def _save_trajectory_point(self):
        """Salva ponto de trajetória do veículo no banco (somente se houver movimento)"""
        if not self.gps_manager or not self.current_lote_id:
            return
        
        try:
            import sqlite3
            coords = self.gps_manager.get_coordinates()
            if not coords:
                return
            
            lat = coords['lat']
            lng = coords['lng']
            speed = coords.get('speed', 0.0)
            altitude = coords.get('altitude')
            
            # Se velocidade = 0 e já tem coordenadas salvas, não grava (veículo parado)
            if speed == 0 and self.last_saved_coords is not None:
                return
            
            # Verifica se houve movimento significativo (tolerância de ~1 metro)
            if self.last_saved_coords:
                last_lat, last_lng = self.last_saved_coords
                
                # Calcula diferença aproximada em metros (1 grau ≈ 111km)
                lat_diff = abs(lat - last_lat) * 111000  # em metros
                lng_diff = abs(lng - last_lng) * 111000 * 0.9  # ajuste para latitude
                
                # Se movimento < 1 metro, não salva
                if lat_diff < 1 and lng_diff < 1:
                    return
            
            # Salva nova posição
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO trajetoria (lote_id, latitude, longitude, velocidade, altitude)
                VALUES (?, ?, ?, ?, ?)
            ''', (self.current_lote_id, lat, lng, speed, altitude))
            conn.commit()
            conn.close()
            
            # Atualiza última coordenada salva
            self.last_saved_coords = (lat, lng)
            
        except Exception as e:
            print(f"[Detector] Erro ao salvar trajetória: {e}")
    
    def start(self):
        """Inicia thread de detecção"""
        threading.Thread(target=self.detection_loop, daemon=True).start()
        print("✓ Thread de detecção iniciada (com OpenCV Analyzer + Tracker)")

