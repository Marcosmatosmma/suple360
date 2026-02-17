import picamera2
import time
import threading
from ultralytics import YOLO

# Importações locais
from config import *
from database import DatabaseManager
from lidar_manager import LidarManager
from camera import CameraManager
from detector import Detector
from mapper import MapBuilder
from api import create_app
from gps_manager import GPSManager


def main():
    """Função principal de inicialização"""
    camera = None
    try:
        # Inicializa componentes usando config centralizado
        db_manager = DatabaseManager(db_path=DB_PATH)
        print("✓ Banco de dados inicializado")
        
        gps_manager = GPSManager(timeout=GPS_TIMEOUT)
        print("✓ GPS Serial inicializado")
        
        lidar_manager = LidarManager(
            port=LIDAR_PORT,
            baud=LIDAR_BAUD,
            sector_deg=LIDAR_SECTOR_DEG
        )
        lidar_manager.start()
        print("✓ LIDAR inicializado")
        
        mapper = MapBuilder(size_m=MAP_SIZE_M, resolution_px=MAP_RESOLUTION_PX)
        print(f"✓ Mapper 2D inicializado ({MAP_SIZE_M}x{MAP_SIZE_M} metros)")
        
        model = YOLO(MODEL_PATH)
        print("✓ Modelo YOLO carregado")
        
        # Aguarda e tenta inicializar câmera (para autostart)
        camera = None
        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                print(f"[{attempt + 1}/{max_attempts}] Verificando câmera...")
                # Testa se há câmeras disponíveis primeiro
                import subprocess
                result = subprocess.run(['rpicam-hello', '--list-cameras'], 
                                      capture_output=True, text=True, timeout=5)
                
                if 'No cameras available' in result.stdout or 'No cameras available' in result.stderr:
                    print(f"⚠ Nenhuma câmera detectada")
                    break
                
                camera = picamera2.Picamera2()
                cam_config = camera.create_preview_configuration(
                    main={"size": (CAMERA_WIDTH, CAMERA_HEIGHT)}
                )
                camera.configure(cam_config)
                camera.start()
                print(f"✓ Câmera iniciada ({CAMERA_WIDTH}x{CAMERA_HEIGHT})")
                break
            except Exception as e:
                print(f"⏳ Erro ao inicializar câmera: {e}")
                if camera:
                    try:
                        camera.stop()
                        camera.close()
                    except:
                        pass
                    camera = None
                
                if attempt < max_attempts - 1:
                    time.sleep(2)
                else:
                    print(f"⚠ Câmera não disponível. Continuando sem câmera...")
                    camera = None
        
        if not camera:
            print("⚠ MODO SEM CÂMERA - Sistema iniciará com funcionalidades limitadas")
            camera_manager = None
            detector = None
        else:
            camera_manager = CameraManager(camera)
            camera_manager.start()
            print("✓ Gerenciador de câmera iniciado")
            
            detector = Detector(
                model=model,
                db_manager=db_manager,
                lidar_manager=lidar_manager,
                camera_manager=camera_manager,
                screenshot_dir=DETECCOES_DIR,
                mapper=mapper,
                cam_hfov_deg=CAMERA_HFOV_DEG,
                gps_manager=gps_manager
            )
            detector.start()
            print("✓ Detector iniciado (com mapeamento 2D + GPS)")
        
        app = create_app(db_manager, camera_manager, lidar_manager, mapper, gps_manager, detector)
        
        def run_flask():
            app.run(host=FLASK_HOST, port=FLASK_PORT, debug=False, use_reloader=False)
        
        flask_thread = threading.Thread(target=run_flask, daemon=True)
        flask_thread.start()
        print(f"✓ Servidor Flask iniciado em http://{FLASK_HOST}:{FLASK_PORT}")
        
        print("\n" + "="*50)
        print("Sistema iniciado com sucesso!")
        print(f"Acesse: http://localhost:{FLASK_PORT}")
        print(f"Mapa 2D: http://localhost:{FLASK_PORT}/map")
        print("="*50 + "\n")
        
        while True:
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\nEncerrando sistema...")
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if camera:
            camera.stop()
            print("✓ Câmera parada")


if __name__ == "__main__":
    main()
