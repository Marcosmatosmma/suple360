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
    Retorna (lat, lng, num_sats, hdop) quando houver fix.
    """
    last_sats = None
    last_hdop = None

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

                if debug:
                    print("GGA qual:", qual, "lat:", lat, "lng:", lng, "sats:", last_sats, "hdop:", last_hdop)

                try:
                    if int(qual) > 0 and lat and lng:
                        return (lat, lng, last_sats, last_hdop)
                except ValueError:
                    pass

            if msg.sentence_type == "RMC":
                status = getattr(msg, "status", None)
                lat = getattr(msg, "latitude", 0.0)
                lng = getattr(msg, "longitude", 0.0)

                if debug:
                    print("RMC status:", status, "lat:", lat, "lng:", lng)

                if status == "A" and lat and lng:
                    return (lat, lng, last_sats, last_hdop)

    return None


if __name__ == "__main__":
    coords = getCoordsQuality(timeout=30, debug=False)
    if coords:
        lat, lng, sats, hdop = coords
        print(f"{lat},{lng},{sats},{hdop}")
