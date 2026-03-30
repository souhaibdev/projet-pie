# nfc_attendance_system/ui/main_window.py

import logging
import tkinter as tk
from tkinter import messagebox, ttk

from nfc_attendance_system.services.attendance_service import AttendanceService
from nfc_attendance_system.services.employee_service import EmployeeService
from nfc_attendance_system.services.nfc_reader import NFCReader
from nfc_attendance_system.ui.attendance_page import AttendancePage
from nfc_attendance_system.ui.dashboard_page import DashboardPage
from nfc_attendance_system.ui.employees_page import EmployeesPage

class MainWindow:
    def __init__(self, root_dir, employee_service, attendance_service, nfc_reader):
        self.root_dir = root_dir
        self.employee_service = employee_service
        self.attendance_service = attendance_service
        self.nfc_reader = nfc_reader

        self.root = tk.Tk()
        self.root.title("SCANOVA NFC Attendance System")
        self.root.geometry("1100x700")
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self.style = ttk.Style(self.root)
        self.style.theme_use("clam")

        self._build_layout()
        self._build_footer()
        self._create_pages()
        self.show_page("dashboard")

        # Automatic scan: assign callback function
        self.nfc_reader.on_card_scanned = self.on_card_scanned
        self.nfc_reader.start()

    def _build_layout(self):
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

        header = ttk.Frame(self.root, padding=10)
        header.grid(row=0, column=0, columnspan=2, sticky="nsew")
        ttk.Label(header, text="NFC Attendance System", font=("Segoe UI", 18, "bold")).pack(side="left")

        sidebar = ttk.Frame(self.root, width=220, padding=10)
        sidebar.grid(row=1, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        ttk.Button(sidebar, text="Dashboard", command=lambda: self.show_page("dashboard")).pack(fill="x", pady=4)
        ttk.Button(sidebar, text="Attendance", command=lambda: self.show_page("attendance")).pack(fill="x", pady=4)
        ttk.Button(sidebar, text="Employees", command=lambda: self.show_page("employees")).pack(fill="x", pady=4)

        self.content_frame = ttk.Frame(self.root, padding=10)
        self.content_frame.grid(row=1, column=1, sticky="nsew")
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

    def _build_footer(self):
        footer = ttk.Frame(self.root, padding=8)
        footer.grid(row=2, column=0, columnspan=2, sticky="ew")
        self.status_label = ttk.Label(footer, text="Waiting for NFC Card...", anchor="w")
        self.status_label.pack(side="left", fill="x", expand=True)
        ttk.Label(footer, text="NFC Reader Active").pack(side="right")

    def _create_pages(self):
        self.pages = {
            "dashboard": DashboardPage(self.content_frame, self.attendance_service),
            "attendance": AttendancePage(self.content_frame, self.attendance_service),
            "employees": EmployeesPage(self.content_frame, self.employee_service)
        }

    def show_page(self, name):
        for key, page in self.pages.items():
            page.frame.grid_forget()
        page = self.pages.get(name)
        if page:
            page.frame.grid(row=0, column=0, sticky="nsew")
            page.refresh()

    def _set_status(self, text):
        self.status_label.configure(text=text)

    def on_card_scanned(self, uid):
        """Automatic scan when a card is detected"""
        try:
            record = self.attendance_service.record_scan(uid)
            action = "Entry" if record.exit_time == "" else "Exit"
            self._set_status(f"Scanned {record.employee_name} ({uid}) - {action}")
            self.pages["dashboard"].refresh()
            self.pages["attendance"].refresh()
        except ValueError:
            messagebox.showwarning("Unknown Card", f"No employee registered for UID: {uid}")
            self._set_status(f"Unknown UID: {uid}")
        except Exception:
            logging.exception("Error processing NFC scan")
            self._set_status("Error processing scan")

    def start(self):
        self.root.mainloop()

    def _on_close(self):
        self.nfc_reader.stop()
        self.root.quit()