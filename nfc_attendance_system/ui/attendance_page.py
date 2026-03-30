import tkinter as tk
from tkinter import filedialog, ttk


class AttendancePage:
    def __init__(self, parent, attendance_service):
        self.attendance_service = attendance_service
        self.frame = ttk.Frame(parent)
        self._build()

    def _build(self):
        header = ttk.Label(self.frame, text="Attendance Records", font=("Segoe UI", 16, "bold"))
        header.pack(anchor="w", pady=(0, 10))

        filter_frame = ttk.Frame(self.frame)
        filter_frame.pack(fill="x", pady=(0, 12))

        self.filter_date = tk.StringVar()
        self.filter_name = tk.StringVar()
        self.filter_late = tk.BooleanVar(value=False)

        ttk.Label(filter_frame, text="Date (YYYY-MM-DD):").pack(side="left")
        ttk.Entry(filter_frame, textvariable=self.filter_date, width=12).pack(side="left", padx=4)
        ttk.Label(filter_frame, text="Employee Name:").pack(side="left", padx=(10, 0))
        ttk.Entry(filter_frame, textvariable=self.filter_name, width=18).pack(side="left", padx=4)
        ttk.Checkbutton(filter_frame, text="Late only", variable=self.filter_late).pack(side="left", padx=10)

        ttk.Button(filter_frame, text="Apply", command=self.refresh).pack(side="left", padx=4)
        ttk.Button(filter_frame, text="Export", command=self._export).pack(side="left", padx=4)

        self.tree = ttk.Treeview(
            self.frame,
            columns=(
                "UID",
                "Employee_Name",
                "Date",
                "Entry_Time",
                "Exit_Time",
                "Worked_Hours",
                "Hourly_Rate",
                "Total_Salary",
                "Late",
            ),
            show="headings",
        )

        for col, title, width in [
            ("UID", "UID", 130),
            ("Employee_Name", "Employee Name", 160),
            ("Date", "Date", 100),
            ("Entry_Time", "Entry Time", 100),
            ("Exit_Time", "Exit Time", 100),
            ("Worked_Hours", "Worked Hours", 100),
            ("Hourly_Rate", "Hourly Rate", 100),
            ("Total_Salary", "Total Salary", 100),
            ("Late", "Late", 80),
        ]:
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="center")

        self.tree.pack(fill="both", expand=True)

    def refresh(self):
        date_filter = self.filter_date.get().strip() or None
        name_filter = self.filter_name.get().strip() or None
        late_only = self.filter_late.get()

        df = self.attendance_service.filter_records(date=date_filter, employee_name=name_filter, late_only=late_only)

        for row in self.tree.get_children():
            self.tree.delete(row)

        for _, row in df.iterrows():
            self.tree.insert(
                "",
                "end",
                values=(
                    row.get("UID", ""),
                    row.get("Employee_Name", ""),
                    row.get("Date", ""),
                    row.get("Entry_Time", ""),
                    row.get("Exit_Time", ""),
                    int(row.get("Worked_Hours", 0) or 0),
                    float(row.get("Hourly_Rate", 0) or 0),
                    float(row.get("Total_Salary", 0) or 0),
                    bool(row.get("Late", False)),
                ),
            )

    def _export(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel Workbook", "*.xlsx")],
            title="Export attendance report",
        )
        if not file_path:
            return

        date_filter = self.filter_date.get().strip() or None
        name_filter = self.filter_name.get().strip() or None
        late_only = self.filter_late.get()

        df = self.attendance_service.filter_records(date=date_filter, employee_name=name_filter, late_only=late_only)
        self.attendance_service.export_records(file_path, df)
