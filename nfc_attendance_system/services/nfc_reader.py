import logging
import threading
import time

try:
    import serial
except ImportError:
    serial = None

class NFCReader:
    """Reads NFC UIDs from a serial-attached reader or simulates scans automatically."""

    def __init__(self, port: str = None, baudrate: int = 9600, on_card_scanned=None):
        self.port = port
        self.baudrate = baudrate
        self.on_card_scanned = on_card_scanned
        self._stop_event = threading.Event()
        self._thread = None
        self._serial = None
        self.simulation_mode = False

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=1)

    def _run(self):
        if self.simulation_mode:
            logging.info("NFCReader running in simulation mode")
            return

        if serial is None or not self.port:
            logging.warning("pyserial missing or port not set; switching to simulation mode")
            self.simulation_mode = True
            return

        try:
            self._serial = serial.Serial(self.port, self.baudrate, timeout=0.2)
            logging.info("Opened NFC serial port %s", self.port)
        except Exception:
            logging.exception("Failed to open serial port; simulation mode enabled")
            self.simulation_mode = True
            return

        while not self._stop_event.is_set():
            try:
                line = self._serial.readline().decode(errors="ignore").strip()
                if line:
                    uid = line.replace(" ", "").replace("\n", "").replace("\r", "")
                    if uid and self.on_card_scanned:
                        self.on_card_scanned(uid)
                else:
                    time.sleep(0.1)
            except Exception:
                logging.exception("Error reading from NFC serial port")
                time.sleep(0.5)

    def simulate_scan(self, uid: str):
        """Trigger a scan event automatically in simulation mode."""
        if self.on_card_scanned:
            logging.info("Simulated scan UID: %s", uid)
            self.on_card_scanned(str(uid).strip())

    def set_simulation_mode(self, enabled: bool):
        self.simulation_mode = enabled
        if enabled and self._serial:
            try:
                self._serial.close()
            except Exception:
                pass
        if enabled and not self._thread:
            self.start()