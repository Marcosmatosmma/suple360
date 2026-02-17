import time
import serial
import pynmea2

SERIAL_PORT = "/dev/serial0"
BAUD_RATE = 9600

def getCoords(timeout=20, debug=False):
    """
    Retorna (lat, lng) quando houver fix.
    Funciona com $GPRMC/$GNRMC e $GPGGA/$GNGGA.
    """
    with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1) as ser:
        start = time.time()

        while time.time() - start < timeout:
            raw = ser.readline()
            if not raw:
                continue

            line = raw.decode("ascii", errors="ignore").strip()
            if not line.startswith("$"):
                continue

            if debug:
                print("RAW:", line)

            try:
                msg = pynmea2.parse(line)
            except pynmea2.ParseError:
                continue

            # ----- RMC (status A = válido) -----
            if msg.sentence_type == "RMC":
                # Pode ser GP ou GN, não importa aqui
                status = getattr(msg, "status", None)
                lat = getattr(msg, "latitude", 0.0)
                lng = getattr(msg, "longitude", 0.0)

                if debug:
                    print("RMC status:", status, "lat:", lat, "lng:", lng)

                if status == "A" and lat and lng:
                    return (lat, lng)

            # ----- GGA (gps_qual > 0 = tem fix) -----
            if msg.sentence_type == "GGA":
                qual = getattr(msg, "gps_qual", "0")
                lat = getattr(msg, "latitude", 0.0)
                lng = getattr(msg, "longitude", 0.0)

                if debug:
                    print("GGA qual:", qual, "lat:", lat, "lng:", lng)

                try:
                    if int(qual) > 0 and lat and lng:
                        return (lat, lng)
                except ValueError:
                    pass

    return None


def getCoordsQuality(timeout=20, debug=False):
    """
    Retorna (lat, lng, num_sats, hdop, speed_kmh, altitude_m) quando houver fix.
    speed_kmh: velocidade em km/h extraída do RMC
    altitude_m: altitude em metros extraída do GGA
    """
    last_sats = None
    last_hdop = None
    last_speed = 0.0
    last_altitude = None
    has_valid_position = False
    last_lat = None
    last_lng = None

    with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1) as ser:
        start = time.time()

        while time.time() - start < timeout:
            raw = ser.readline()
            if not raw:
                continue

            line = raw.decode("ascii", errors="ignore").strip()
            if not line.startswith("$"):
                continue

            if debug:
                print("RAW:", line)

            try:
                msg = pynmea2.parse(line)
            except pynmea2.ParseError:
                continue

            if msg.sentence_type == "GGA":
                qual = getattr(msg, "gps_qual", "0")
                lat = getattr(msg, "latitude", 0.0)
                lng = getattr(msg, "longitude", 0.0)
                last_sats = getattr(msg, "num_sats", None)
                last_hdop = getattr(msg, "hdop", None)
                last_altitude = getattr(msg, "altitude", None)

                if debug:
                    print("GGA qual:", qual, "lat:", lat, "lng:", lng, "sats:", last_sats, "hdop:", last_hdop, "alt:", last_altitude)

                try:
                    if int(qual) > 0 and lat and lng:
                        has_valid_position = True
                        last_lat = lat
                        last_lng = lng
                        # Se já tem velocidade do RMC, retorna
                        if last_speed is not None and last_speed > 0:
                            return (lat, lng, last_sats, last_hdop, last_speed, last_altitude)
                except ValueError:
                    pass

            if msg.sentence_type == "RMC":
                status = getattr(msg, "status", None)
                lat = getattr(msg, "latitude", 0.0)
                lng = getattr(msg, "longitude", 0.0)
                speed_knots = getattr(msg, "spd_over_grnd", None)
                
                # Converter nós para km/h (1 nó = 1.852 km/h)
                if speed_knots is not None:
                    try:
                        last_speed = float(speed_knots) * 1.852
                    except:
                        last_speed = 0.0
                else:
                    last_speed = 0.0

                if debug:
                    print("RMC status:", status, "lat:", lat, "lng:", lng, "speed:", last_speed)

                if status == "A" and lat and lng:
                    last_lat = lat
                    last_lng = lng
                    has_valid_position = True
                    # Se já tem dados de satélites do GGA, retorna
                    if last_sats is not None:
                        return (lat, lng, last_sats, last_hdop, last_speed, last_altitude)
                    # Senão continua buscando GGA
            
            # Se já tem posição válida de qualquer sentence, pode retornar após algum tempo
            if has_valid_position and last_lat and last_lng:
                # Espera um pouco mais para tentar pegar velocidade
                if time.time() - start > 5:
                    return (last_lat, last_lng, last_sats, last_hdop, last_speed, last_altitude)

    return None


if __name__ == "__main__":
    coords = getCoordsQuality(timeout=30, debug=False)
    if coords:
        lat, lng, sats, hdop, speed, altitude = coords
        print(f"{lat},{lng},{sats},{hdop},{speed},{altitude}")
