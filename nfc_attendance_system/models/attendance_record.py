from dataclasses import dataclass


@dataclass
class AttendanceRecord:
    uid: str
    employee_name: str
    date: str
    entry_time: str
    exit_time: str
    worked_hours: int
    hourly_rate: float
    total_salary: float
    late: bool
    late_minutes: int

    def to_dict(self) -> dict:
        return {
            "UID": self.uid,
            "Employee_Name": self.employee_name,
            "Date": self.date,
            "Entry_Time": self.entry_time,
            "Exit_Time": self.exit_time,
            "Worked_Hours": self.worked_hours,
            "Hourly_Rate": self.hourly_rate,
            "Total_Salary": self.total_salary,
            "Late": self.late,
            "Late_Minutes": self.late_minutes,
        }
