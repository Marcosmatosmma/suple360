"""
Gerenciador de GPS usando módulo serial NEO-6M
"""
import time
from gps_reader import getCoordsQuality


class GPSManager:
    """Gerencia leitura de coordenadas GPS"""
    
    def __init__(self, timeout=20):
        self.timeout = timeout
        self.last_coords = None
        self.last_update = None
    
    def get_coordinates(self, force_refresh=False):
        """
        Retorna coordenadas GPS atuais
        
        Args:
            force_refresh: Se True, força nova leitura. Se False, retorna cache recente.
            
        Returns:
            dict: {"lat": float, "lng": float, "sats": int, "hdop": float} ou None
        """
        # Usa cache se tiver menos de 5 segundos
        if not force_refresh and self.last_coords and self.last_update:
            if time.time() - self.last_update < 5:
                return self.last_coords
        
        try:
            result = getCoordsQuality(timeout=self.timeout, debug=False)
            if result:
                lat, lng, sats, hdop, speed, altitude = result
                self.last_coords = {
                    "lat": lat,
                    "lng": lng,
                    "sats": sats if sats else 0,
                    "hdop": hdop if hdop else None,
                    "speed": speed if speed else 0.0,
                    "altitude": altitude if altitude else None
                }
                self.last_update = time.time()
                return self.last_coords
        except Exception as e:
            print(f"[GPS] Erro ao ler coordenadas: {e}")
        
        return None
    
    def get_quality(self):
        """Retorna qualidade do fix GPS"""
        coords = self.get_coordinates()
        if not coords:
            return {"status": "no_fix", "quality": "none"}
        
        sats = coords.get("sats", 0)
        hdop = coords.get("hdop")
        
        if sats < 4:
            quality = "poor"
        elif sats < 6:
            quality = "fair"
        elif sats < 8:
            quality = "good"
        else:
            quality = "excellent"
        
        return {
            "status": "fix" if sats > 0 else "no_fix",
            "quality": quality,
            "satellites": sats,
            "hdop": hdop
        }
