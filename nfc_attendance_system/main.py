import logging
import os
import sys

from services.attendance_service import AttendanceService
from services.employee_service import EmployeeService
from services.nfc_reader import NFCReader
from ui.main_window import MainWindow
from utils.file_utils import ensure_app_directories, setup_logging


def main():

    # Root directory of the project
    root_dir = os.path.dirname(os.path.abspath(__file__))

    # Ensure folders exist (data, logs ...)
    ensure_app_directories(root_dir)

    # Setup logging
    setup_logging(root_dir)
    logging.info("Starting SCANOVA NFC Attendance System")

    # Initialize services
    employee_service = EmployeeService(root_dir)
    attendance_service = AttendanceService(root_dir, employee_service)

    # Initialize NFC Reader (غير COM حسب جهازك)
    nfc_reader = NFCReader(
        port="COM4",      
        baudrate=9600
    )

    # Initialize UI
    ui = MainWindow(
        root_dir,
        employee_service,
        attendance_service,
        nfc_reader
    )

    # Connect NFC scan event to UI
    nfc_reader.on_card_scanned = ui.on_card_scanned

    # Start application
    ui.start()


if __name__ == "__main__":
    main()