import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from nfc_attendance_system.services.employee_service import EmployeeService
from nfc_attendance_system.services.attendance_service import AttendanceService
from nfc_attendance_system.services.nfc_reader import NFCReader
from nfc_attendance_system.ui.main_window import MainWindow


def main():
    root_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nfc_attendance_system")

    employee_service = EmployeeService(root_dir)
    attendance_service = AttendanceService(root_dir, employee_service)
    nfc_reader = NFCReader(on_card_scanned=None)

    main_window = MainWindow(root_dir, employee_service, attendance_service, nfc_reader)
    nfc_reader.on_card_scanned = main_window.on_card_scanned

    main_window.start()


if __name__ == "__main__":
    main()