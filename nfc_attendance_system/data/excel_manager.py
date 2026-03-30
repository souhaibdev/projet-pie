"""Helpers for reading/writing Excel files used by the application."""

import logging

from openpyxl import Workbook


def create_workbook(path: str, headers: list):
    wb = Workbook()
    ws = wb.active
    ws.append(headers)
    try:
        wb.save(path)
    except Exception:
        logging.exception("Failed to create workbook: %s", path)
