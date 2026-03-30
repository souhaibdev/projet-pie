import tkinter as tk
from tkinter import ttk


class DashboardPage:
    def __init__(self, parent, attendance_service):
        self.attendance_service = attendance_service
        self.frame = ttk.Frame(parent)
        self._build()

    def _build(self):
        header = ttk.Label(self.frame, text="Dashboard", font=("Segoe UI", 16, "bold"))
        header.pack(anchor="w", pady=(0, 10))

        stats_frame = ttk.Frame(self.frame)
        stats_frame.pack(fill="x", pady=(0, 10))

        self.total_employees_var = tk.StringVar()
        self.employees_present_var = tk.StringVar()
        self.late_employees_var = tk.StringVar()
        self.worked_hours_var = tk.StringVar()
        self.total_salary_var = tk.StringVar()

        widgets = [
            ("Total Employees", self.total_employees_var),
            ("Present Today", self.employees_present_var),
            ("Late Today", self.late_employees_var),
            ("Total Worked Hours", self.worked_hours_var),
            ("Total Salary", self.total_salary_var),
        ]

        for label_text, var in widgets:
            frame = ttk.Frame(stats_frame, padding=8, relief="ridge")
            frame.pack(side="left", expand=True, fill="x", padx=4)
            ttk.Label(frame, text=label_text, font=("Segoe UI", 10, "bold")).pack(anchor="w")
            ttk.Label(frame, textvariable=var, font=("Segoe UI", 14)).pack(anchor="w")

        # Late employees table
        section = ttk.Frame(self.frame)
        section.pack(fill="both", expand=True)

        ttk.Label(section, text="Late Employees", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(10, 4))

        columns = ("Employee_Name", "Entry_Time", "Late_Minutes")
        self.tree = ttk.Treeview(section, columns=columns, show="headings", height=8)
        self.tree.heading("Employee_Name", text="Employee Name")
        self.tree.heading("Entry_Time", text="Entry Time")
        self.tree.heading("Late_Minutes", text="Delay (minutes)")
        self.tree.column("Employee_Name", width=220)
        self.tree.column("Entry_Time", width=120)
        self.tree.column("Late_Minutes", width=120)
        self.tree.pack(fill="both", expand=True)

    def refresh(self):
        summary = self.attendance_service.dashboard_summary()
        self.total_employees_var.set(summary["total_employees"])
        self.employees_present_var.set(summary["present_today"])
        self.late_employees_var.set(summary["late_today"])
        self.worked_hours_var.set(summary["total_worked_hours"])
        self.total_salary_var.set(f"{summary['total_salary']:.2f}")

        for row in self.tree.get_children():
            self.tree.delete(row)

        for item in summary["late_list"]:
            self.tree.insert(
                "",
                "end",
                values=(item["Employee_Name"], item["Entry_Time"], item["Late_Minutes"]),
            )
