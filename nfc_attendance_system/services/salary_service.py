# nfc_attendance_system/services/salary_service.py

from nfc_attendance_system.models.employee import Employee
from nfc_attendance_system.utils.time_utils import compute_worked_hours

class SalaryService:
    @staticmethod
    def calculate_salary(worked_hours: int, hourly_rate: float) -> float:
        """
        Calculate the total salary based on worked hours and hourly rate.
        """
        return round(worked_hours * hourly_rate, 2)

    @staticmethod
    def calculate_worked_hours(entry_time_str: str, exit_time_str: str) -> int:
        """
        Use time_utils.compute_worked_hours to calculate actual worked hours.
        """
        # Use absolute import inside the function
        from nfc_attendance_system.utils.time_utils import compute_worked_hours
        return compute_worked_hours(entry_time_str, exit_time_str)