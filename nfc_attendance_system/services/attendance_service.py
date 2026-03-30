import logging
import os

import pandas as pd

from nfc_attendance_system.models.attendance_record import AttendanceRecord
from nfc_attendance_system.models.employee import Employee
from nfc_attendance_system.services.salary_service import SalaryService
from nfc_attendance_system.utils.time_utils import (
    compute_delay_minutes,
    compute_worked_hours,
    now_time_str,
    today_date_str,
)


class AttendanceService:
    DEFAULT_COLUMNS = [
        "UID",
        "Employee_Name",
        "Date",
        "Entry_Time",
        "Exit_Time",
        "Worked_Hours",
        "Hourly_Rate",
        "Total_Salary",
        "Late",
        "Late_Minutes",
    ]

    def __init__(self, root_dir: str, employee_service):
        self.root_dir = root_dir
        self.employee_service = employee_service
        self.attendance_path = os.path.join(root_dir, "data", "attendance.xlsx")
        self._ensure_workbook()

    def _ensure_workbook(self):
        """Create workbook if not exists and force object dtype for columns."""
        if not os.path.exists(self.attendance_path):
            logging.info("Creating new attendance workbook: %s", self.attendance_path)
            df = pd.DataFrame(columns=self.DEFAULT_COLUMNS)
            # تحويل الأعمدة المهمة لـ object
            for col in ["Entry_Time", "Exit_Time", "Worked_Hours", "Total_Salary", "Late", "Late_Minutes"]:
                df[col] = df[col].astype(object)
            df.to_excel(self.attendance_path, index=False, engine="openpyxl")

    def _read_df(self) -> pd.DataFrame:
        self._ensure_workbook()
        try:
            df = pd.read_excel(self.attendance_path, engine="openpyxl")
            # تحويل الأعمدة المهمة لـ object بعد القراءة
            for col in ["Entry_Time", "Exit_Time", "Worked_Hours", "Total_Salary", "Late", "Late_Minutes"]:
                if col in df.columns:
                    df[col] = df[col].astype(object)
            return df
        except Exception as ex:
            logging.exception("Failed to read attendance workbook")
            return pd.DataFrame(columns=self.DEFAULT_COLUMNS)

    def _write_df(self, df: pd.DataFrame):
        try:
            df.to_excel(self.attendance_path, index=False, engine="openpyxl")
        except Exception:
            logging.exception("Failed to write attendance workbook")

    def list_records(self) -> pd.DataFrame:
        return self._read_df()

    def record_scan(self, uid: str) -> AttendanceRecord:
        """Record a scan event. Returns the updated record (entry or exit)."""
        uid = str(uid).strip()
        employee: Employee = self.employee_service.find_by_uid(uid)
        if not employee:
            raise ValueError("Employee not found")

        df = self._read_df()
        today = today_date_str()
        now_ts = now_time_str()

        # find existing open record for today
        mask = (df["UID"].astype(str) == uid) & (df["Date"] == today)
        today_records = df.loc[mask]
        open_record = None
        if not today_records.empty:
            # check last record without exit time
            open_records = today_records[today_records["Exit_Time"].isna() | (today_records["Exit_Time"] == "")]
            if not open_records.empty:
                open_record = open_records.iloc[-1]

        if open_record is None:
            # create entry record
            record = AttendanceRecord(
                uid=uid,
                employee_name=employee.name,
                date=today,
                entry_time=now_ts,
                exit_time="",
                worked_hours=0,
                hourly_rate=employee.hourly_rate,
                total_salary=0.0,
                late=False,
                late_minutes=0,
            )
            df = pd.concat([df, pd.DataFrame([record.to_dict()])], ignore_index=True)
            self._write_df(df)
            return record

        # close existing record
        entry_time = str(open_record.get("Entry_Time", ""))
        worked_hours = compute_worked_hours(entry_time, now_ts)
        total_salary = SalaryService.calculate_salary(worked_hours, employee.hourly_rate)
        late_minutes = compute_delay_minutes(employee.expected_start_time, entry_time)
        late = late_minutes > 0

        # تحويل الأعمدة المهمة لـ object قبل الكتابة
        for col in ["Exit_Time", "Worked_Hours", "Total_Salary", "Late", "Late_Minutes"]:
            if col in df.columns:
                df[col] = df[col].astype(object)

        df.loc[open_record.name, "Exit_Time"] = now_ts
        df.loc[open_record.name, "Worked_Hours"] = worked_hours
        df.loc[open_record.name, "Total_Salary"] = total_salary
        df.loc[open_record.name, "Late"] = late
        df.loc[open_record.name, "Late_Minutes"] = late_minutes

        self._write_df(df)

        return AttendanceRecord(
            uid=uid,
            employee_name=employee.name,
            date=today,
            entry_time=entry_time,
            exit_time=now_ts,
            worked_hours=worked_hours,
            hourly_rate=employee.hourly_rate,
            total_salary=total_salary,
            late=late,
            late_minutes=late_minutes,
        )

    def filter_records(
        self,
        date: str = None,
        employee_name: str = None,
        late_only: bool = False,
    ) -> pd.DataFrame:
        df = self._read_df()
        if date:
            df = df[df["Date"] == date]
        if employee_name:
            df = df[df["Employee_Name"].str.contains(employee_name, case=False, na=False)]
        if late_only:
            df = df[df["Late"] == True]
        return df

    def export_records(self, output_path: str, df: pd.DataFrame = None):
        if df is None:
            df = self._read_df()
        df.to_excel(output_path, index=False, engine="openpyxl")

    def dashboard_summary(self) -> dict:
        df = self._read_df()
        today = today_date_str()
        today_df = df[df["Date"] == today]
        total_employees = len(self.employee_service.list_employees())
        present_uids = set(today_df["UID"].astype(str).tolist())
        late_df = today_df[today_df["Late"] == True]

        total_worked_hours = today_df["Worked_Hours"].fillna(0).sum()
        total_salary = today_df["Total_Salary"].fillna(0).sum()

        late_list = []
        for _, row in late_df.iterrows():
            late_list.append(
                {
                    "Employee_Name": row.get("Employee_Name", ""),
                    "Entry_Time": row.get("Entry_Time", ""),
                    "Late_Minutes": int(row.get("Late_Minutes", 0) or 0),
                }
            )

        return {
            "total_employees": total_employees,
            "present_today": len(present_uids),
            "late_today": len(late_df),
            "total_worked_hours": int(total_worked_hours),
            "total_salary": float(total_salary),
            "late_list": late_list,
        }