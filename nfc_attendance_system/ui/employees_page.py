import tkinter as tk
from tkinter import messagebox, ttk

from nfc_attendance_system.models.employee import Employee


class EmployeesPage:
    def __init__(self, parent, employee_service):
        self.employee_service = employee_service
        self.frame = ttk.Frame(parent)
        self._build()

    def _build(self):
        header = ttk.Label(self.frame, text="Employee Management", font=("Segoe UI", 16, "bold"))
        header.pack(anchor="w", pady=(0, 10))

        toolbar = ttk.Frame(self.frame)
        toolbar.pack(fill="x", pady=(0, 8))

        ttk.Button(toolbar, text="Add Employee", command=self._on_add).pack(side="left")
        ttk.Button(toolbar, text="Edit Selected", command=self._on_edit).pack(side="left", padx=6)
        ttk.Button(toolbar, text="Delete Selected", command=self._on_delete).pack(side="left")

        columns = ("UID", "Name", "Hourly_Rate", "Expected_Start_Time")
        self.tree = ttk.Treeview(self.frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("UID", text="UID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Hourly_Rate", text="Hourly Rate")
        self.tree.heading("Expected_Start_Time", text="Expected Start Time")

        for col, width in [("UID", 160), ("Name", 200), ("Hourly_Rate", 120), ("Expected_Start_Time", 140)]:
            self.tree.column(col, width=width, anchor="center")

        self.tree.pack(fill="both", expand=True)

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for emp in self.employee_service.list_employees():
            self.tree.insert(
                "",
                "end",
                values=(emp.uid, emp.name, emp.hourly_rate, emp.expected_start_time),
            )

    def _get_selected_uid(self):
        selection = self.tree.selection()
        if not selection:
            return None
        return self.tree.item(selection[0], "values")[0]

    def _on_add(self):
        dialog = EmployeeDialog(self.frame, "Add Employee")
        self.frame.wait_window(dialog.top)
        if not dialog.saved:
            return
        emp = dialog.to_employee()
        if not emp.uid:
            messagebox.showwarning("Validation", "UID is required")
            return
        if self.employee_service.add_employee(emp):
            self.refresh()
        else:
            messagebox.showwarning("Duplicate UID", "An employee with that UID already exists.")

    def _on_edit(self):
        uid = self._get_selected_uid()
        if not uid:
            messagebox.showinfo("Select Employee", "Please select an employee to edit.")
            return
        existing = self.employee_service.find_by_uid(uid)
        if not existing:
            messagebox.showwarning("Not Found", "Selected employee not found.")
            return
        dialog = EmployeeDialog(self.frame, "Edit Employee", existing)
        self.frame.wait_window(dialog.top)
        if not dialog.saved:
            return
        updated = dialog.to_employee()
        self.employee_service.update_employee(uid, updated)
        self.refresh()

    def _on_delete(self):
        uid = self._get_selected_uid()
        if not uid:
            messagebox.showinfo("Select Employee", "Please select an employee to delete.")
            return
        if messagebox.askyesno("Delete Employee", "Are you sure you want to delete the selected employee?"):
            self.employee_service.delete_employee(uid)
            self.refresh()


class EmployeeDialog:
    def __init__(self, parent, title: str, employee: Employee = None):
        self.saved = False
        self.top = tk.Toplevel(parent)
        self.top.title(title)
        self.top.transient(parent)
        self.top.grab_set()

        self.uid_var = tk.StringVar(value=getattr(employee, "uid", ""))
        self.name_var = tk.StringVar(value=getattr(employee, "name", ""))
        self.rate_var = tk.StringVar(value=str(getattr(employee, "hourly_rate", "")))
        self.start_var = tk.StringVar(value=getattr(employee, "expected_start_time", ""))

        self._build()

    def _build(self):
        frame = ttk.Frame(self.top, padding=12)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="UID:").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.uid_var, width=36).grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(frame, text="Name:").grid(row=1, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.name_var, width=36).grid(row=1, column=1, sticky="ew", pady=4)

        ttk.Label(frame, text="Hourly Rate:").grid(row=2, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.rate_var, width=36).grid(row=2, column=1, sticky="ew", pady=4)

        ttk.Label(frame, text="Expected Start Time (HH:MM):").grid(row=3, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.start_var, width=36).grid(row=3, column=1, sticky="ew", pady=4)

        buttons = ttk.Frame(frame)
        buttons.grid(row=4, column=0, columnspan=2, pady=(10, 0))
        ttk.Button(buttons, text="Save", command=self._on_save).pack(side="left")
        ttk.Button(buttons, text="Cancel", command=self._on_cancel).pack(side="left", padx=8)

        self.top.columnconfigure(1, weight=1)

    def _on_save(self):
        if not self.uid_var.get().strip() or not self.name_var.get().strip():
            messagebox.showwarning("Validation", "UID and Name are required.")
            return
        try:
            float(self.rate_var.get())
        except Exception:
            messagebox.showwarning("Validation", "Hourly rate must be a number.")
            return
        self.saved = True
        self.top.destroy()

    def _on_cancel(self):
        self.top.destroy()

    def to_employee(self) -> Employee:
        return Employee(
            uid=self.uid_var.get().strip(),
            name=self.name_var.get().strip(),
            hourly_rate=float(self.rate_var.get() or 0),
            expected_start_time=self.start_var.get().strip(),
        )
