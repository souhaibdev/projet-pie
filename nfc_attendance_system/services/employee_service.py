import logging
import os
from typing import List, Optional

from nfc_attendance_system.models.employee import Employee
from nfc_attendance_system.utils.file_utils import load_json, save_json


class EmployeeService:
    def __init__(self, root_dir: str):
        self.root_dir = root_dir
        self._path = os.path.join(root_dir, "data", "employees.json")
        self._employees = self._load_employees()

    def _load_employees(self) -> List[Employee]:
        try:
            data = load_json(self._path)
            return [Employee.from_dict(item) for item in data]
        except Exception as ex:
            logging.exception("Failed to load employees.json")
            return []

    def _save(self):
        try:
            save_json(self._path, [e.to_dict() for e in self._employees])
        except Exception:
            logging.exception("Failed to save employees.json")

    def list_employees(self) -> List[Employee]:
        return list(self._employees)

    def find_by_uid(self, uid: str) -> Optional[Employee]:
        uid = str(uid).strip()
        for e in self._employees:
            if e.uid == uid:
                return e
        return None

    def add_employee(self, employee: Employee) -> bool:
        if self.find_by_uid(employee.uid):
            return False
        self._employees.append(employee)
        self._save()
        return True

    def update_employee(self, uid: str, updated: Employee) -> bool:
        existing = self.find_by_uid(uid)
        if not existing:
            return False
        existing.name = updated.name
        existing.hourly_rate = updated.hourly_rate
        existing.expected_start_time = updated.expected_start_time
        self._save()
        return True

    def delete_employee(self, uid: str) -> bool:
        existing = self.find_by_uid(uid)
        if not existing:
            return False
        self._employees = [e for e in self._employees if e.uid != uid]
        self._save()
        return True
